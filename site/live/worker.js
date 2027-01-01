// One of the workers that build meshes. It runs its own instance of explore.wasm
// and only ever calls explore_worker, so it has no use for the other imports.
import { Host } from './bgpu.js'

const host = new Host()
let program, order, answer

const own = {
  explore_page_order: at => { new BigInt64Array(host.program.memory.buffer, at >>> 0, order.length).set(order) },
  explore_page_answer: (at, length) => { answer = new Uint32Array(host.program.memory.buffer, at >>> 0, length >>> 0).slice() },
}
const env = new Proxy(own, { get: (_, name) => own[name] ?? (() => { throw Error(`${name} is not for workers`) }) })

onmessage = async ({ data }) => {
  if (data.module) program = WebAssembly.instantiate(data.module, { env }).then(instance => { host.program = instance.exports })
  else {
    try {
      await program
      order = data.pieces
      host.program.explore_worker(order.length / 5)
      postMessage({ answer }, [answer.buffer])
    } catch (error) { postMessage({ error: String(error) }) }
  }
}
