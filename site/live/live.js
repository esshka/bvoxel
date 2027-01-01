// Starts the window built from apps/explore-web. bgpu.js lends it WebGPU,
// web.js a canvas with its input, farm.js more cores, and this file time and text.
import { Host } from './bgpu.js'
import { windows } from './web.js'
import { Farm } from './farm.js'

const get = id => document.getElementById(id)
const card = get('card'), start = get('start'), status = get('status'), stage = get('stage'), touch = get('touch'), hint = get('hint')
const query = new URLSearchParams(location.search)
const supported = navigator.gpu && 'Suspending' in WebAssembly
const fingers = !matchMedia('(any-pointer: fine)').matches
// Four samples per pixel in half floats: more pixels than this cost more than they show.
const MOST_PIXELS = 2560 * 1440
let module, farm, canvas

// Firefox looks for finished GPU work every 100 ms, or whenever something is
// submitted. The next tick needs the forces on the crate much earlier.
const firefox = navigator.userAgent.includes('Firefox')
const nudged = (host, f) => async (...a) => {
  const timer = setInterval(() => host.things.find(x => x instanceof GPUDevice)?.queue.submit([]), 1)
  try { return await f(...a) } finally { clearInterval(timer) }
}

function tell(text, failed = false) {
  status.textContent = text
  status.classList.toggle('failed', failed)
}

function showHint() {
  hint.hidden = card.hidden === false || fingers || document.pointerLockElement === canvas
}

// The program runs until Escape or an error and gives its exit code.
async function play(tour, place) {
  const host = new Host(), sleeps = f => new WebAssembly.Suspending(f)
  let failure = '', meshes
  const env = {
    ...host.imports(f => sleeps(firefox ? nudged(host, f) : f)), ...windows(host, stage),
    explore_page_time: () => performance.now(),
    explore_page_rest: sleeps(ms => new Promise(r => setTimeout(r, ms))),
    explore_page_say: (at, length, isError) => {
      const text = host.text(at, length).trimEnd()
      if (isError) failure = text
      console[isError ? 'error' : 'log'](text)
    },
    explore_page_build: sleeps(async (at, length) => {
      meshes = await farm.build(new BigInt64Array(host.program.memory.buffer, at >>> 0, length >>> 0).slice())
      return meshes?.length ?? 0
    }),
    explore_page_take: at => {
      new Uint32Array(host.program.memory.buffer, at >>> 0, meshes.length).set(meshes)
      meshes = undefined
    },
    explore_page_save: (at, length) => {
      const a = document.createElement('a')
      a.href = URL.createObjectURL(new Blob([new Uint8Array(host.program.memory.buffer, at >>> 0, length >>> 0).slice()], { type: 'image/png' }))
      a.download = `bvoxel-${new Date().toLocaleString('sv').replace(' ', '_').replaceAll(':', '-')}.png`
      a.click()
      setTimeout(() => URL.revokeObjectURL(a.href), 60000)
    },
    explore_page_order: () => {},
    explore_page_answer: () => {},
  }
  const size = new ResizeObserver(() => {
    const { clientWidth: w, clientHeight: h } = canvas
    const scale = Math.min(devicePixelRatio, 2, Math.sqrt(MOST_PIXELS / (w * h || 1)))
    env.bgpu_window_resize(+canvas.dataset.rawHandle, Math.round(w * scale), Math.round(h * scale))
  })
  const open = env.bgpu_window_open
  env.bgpu_window_open = (...a) => {
    const id = open(...a)
    canvas = stage.lastElementChild
    size.observe(canvas)
    return id
  }
  // The first frame is ready once the program asks for the second.
  const next = () => new Promise(r => requestAnimationFrame(() => r()))
  env.bgpu_web_next_frame = sleeps(() => {
    if (!card.hidden) {
      document.body.classList.add('running')
      card.hidden = true
      touch.hidden = !fingers
      showHint()
      canvas.focus()
    }
    return next()
  })

  try {
    if (!await navigator.gpu.requestAdapter()) throw Error('WebGPU found no graphics card here. Check that hardware acceleration is on in the browser settings.')
    module ??= await WebAssembly.compileStreaming(fetch('explore.wasm'))
    farm ??= new Farm(module)
    const { exports } = await WebAssembly.instantiate(module, { env })
    host.program = exports
    tell('Preparing the GPU and the planet…')
    await next()
    const code = await WebAssembly.promising(exports.explore_run)(tour ? 1 : 0, place)
    if (code) throw Error(failure || `The program stopped with code ${code}.`)
  } finally {
    size.disconnect()
    if (document.pointerLockElement) document.exitPointerLock()
    canvas?.remove()
    canvas = undefined
  }
}

card.addEventListener('submit', async event => {
  event.preventDefault()
  start.disabled = true
  tell('Loading…')
  try {
    await play(query.has('tour'), Math.max(0, parseInt(query.get('place')) || 0))
    tell('Stopped. Start again on a planet without holes.')
  } catch (error) {
    console.error(error)
    tell(error.message, true)
  }
  document.body.classList.remove('running')
  card.hidden = false
  touch.hidden = true
  start.disabled = false
  showHint()
  start.focus()
})

document.addEventListener('pointerlockchange', showHint)

// A button holds its key, or the left mouse button, as long as a finger is on it.
function press(button, down) {
  const { key, dig, exit } = button.dataset
  if (dig !== undefined) canvas?.dispatchEvent(new PointerEvent(down ? 'pointerdown' : 'pointerup', { button: 0, pointerType: 'mouse' }))
  else if (exit === undefined) canvas?.dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', { key }))
  // The first Escape only frees the mouse.
  else if (down) for (const type of ['keydown', 'keyup', 'keydown', 'keyup']) canvas?.dispatchEvent(new KeyboardEvent(type, { key: 'Escape' }))
}
for (const button of touch.querySelectorAll('button')) {
  button.addEventListener('pointerdown', e => { e.preventDefault(); button.setPointerCapture(e.pointerId); press(button, true) })
  for (const end of ['pointerup', 'pointercancel']) button.addEventListener(end, () => press(button, false))
  button.addEventListener('contextmenu', e => e.preventDefault())
}

document.body.classList.toggle('fingers', fingers)
if (!supported) {
  start.disabled = true
  tell('This browser cannot run the planet. It needs WebGPU and WebAssembly promise integration: Chrome or Edge 137, Firefox 153, Safari 27 or newer. The pictures on the main page work everywhere.', true)
}
