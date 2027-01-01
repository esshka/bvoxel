// Starts apps/agent for a program that speaks the Model Context Protocol, and
// starts it again with the new code after each build. The world goes on,
// because the program keeps notes in out/agent. Run from the repository root.
import { spawn } from 'node:child_process'
import { copyFileSync, existsSync, mkdirSync, readdirSync, rmSync, statSync } from 'node:fs'
import { createInterface } from 'node:readline'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const built = ['build/agent.exe', 'build/agent'].map(f => join(root, f))
const bin = join(root, 'out/agent/bin')
const send = m => process.stdout.write(JSON.stringify(m) + '\n')
const failed = text => ({ content: [{ type: 'text', text }], isError: true })

let child, stamp = 0, hello, ready, errors = '', queue = Promise.resolve()
// Requests without an answer yet. Ours have names, so that they never meet those of the client.
const open = new Map()

const program = () => built.find(existsSync)

// A running program cannot be written over on Windows, so a copy runs.
async function start() {
  const file = program()
  if (!file) throw Error('There is no build/agent. Build it: blood build --release agent.main -o build/agent' + (process.platform === 'win32' ? '.exe' : ''))
  stamp = statSync(file).mtimeMs
  mkdirSync(bin, { recursive: true })
  for (const old of readdirSync(bin)) try { rmSync(join(bin, old)) } catch { /* still runs */ }
  const copy = join(bin, `agent-${process.pid}-${Math.round(stamp)}${file.endsWith('.exe') ? '.exe' : ''}`)
  copyFileSync(file, copy)
  errors = ''
  const mine = spawn(copy, [], { cwd: root, stdio: ['pipe', 'pipe', 'pipe'] })
  child = mine
  mine.stderr.on('data', d => { errors = (errors + d).slice(-4000) })
  mine.stdin.on('error', () => {})
  createInterface({ input: mine.stdout }).on('line', line => {
    const m = JSON.parse(line)
    const waits = m.method ? undefined : open.get(m.id)
    if (waits) { open.delete(m.id); waits(m) } else send(m)
  })
  // Output can come after the exit, so wait until all of it is read.
  mine.on('close', code => {
    if (child === mine) child = undefined
    for (const [id, done] of open) { open.delete(id); done({ jsonrpc: '2.0', id, result: failed(`The program stopped with code ${code}. The next call starts it again in the same world.\n${errors.trim()}`) }) }
  })
  mine.on('error', () => {})
  if (hello && ready) {
    await ask({ ...hello, id: 'agent.mjs hello' })
    mine.stdin.write(JSON.stringify({ jsonrpc: '2.0', method: 'notifications/initialized' }) + '\n')
  }
}

const ask = m => new Promise(done => { open.set(m.id, done); child.stdin.write(JSON.stringify(m) + '\n') })

async function stop() {
  const old = child
  if (!old) return
  child = undefined
  await new Promise(done => { old.once('close', done); old.stdin.end(); setTimeout(() => old.kill(), 5000).unref() })
}

async function handle(m) {
  if (m.method === 'initialize') hello = m
  if (m.method === 'notifications/initialized') ready = true
  let note = ''
  const file = program()
  if (child && ready && file && statSync(file).mtimeMs !== stamp) {
    await stop()
    note = 'This is the new build.'
  }
  const isNew = !child
  if (isNew) await start()
  if (note) send({ jsonrpc: '2.0', method: 'notifications/tools/list_changed' })
  // start has said this one already.
  if (isNew && m.method === 'notifications/initialized') return
  if (m.id === undefined) return void child.stdin.write(JSON.stringify(m) + '\n')
  const answer = await ask(m)
  if (m.method === 'initialize' && answer.result) answer.result.capabilities.tools = { listChanged: true }
  if (note && answer.result?.content) answer.result.content.unshift({ type: 'text', text: note })
  send(answer)
}

// One after the other, because there is one world.
createInterface({ input: process.stdin }).on('line', line => {
  if (!line.trim()) return
  const m = JSON.parse(line)
  queue = queue.then(() => handle(m)).catch(e => {
    if (m.id !== undefined) send(m.method === 'tools/call' ? { jsonrpc: '2.0', id: m.id, result: failed(e.message) } : { jsonrpc: '2.0', id: m.id, error: { code: -32603, message: e.message } })
  })
}).on('close', () => { queue.then(stop).then(() => process.exit(0)) })
