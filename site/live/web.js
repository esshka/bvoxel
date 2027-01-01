// The other half of `web.blood`: canvases for `bgpu_window`. Give `windows(host)` to `run` of `bgpu.js`, with the functions of your own.
// Local addition of bvoxel: `bgpu_window_hold`, see vendor/README.md.

const KEYS = ['Escape', 'Enter', ' ', 'Tab', 'Backspace', 'ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Shift', 'Control', 'Alt']

/** `parent` is where the canvases go. The number of a canvas is what `bgpu.js` finds it by. */
export function windows(host, parent = document.body) {
  const open = new Map()
  let last = 0
  const key = e => {
    const i = KEYS.indexOf(e.key)
    if (i >= 0) return i
    // Other alphabets, and digits with Shift, go by the place of the key.
    const sign = /^[a-z0-9]$/i.test(e.key) ? e.key : /^(?:Key|Digit)(.)$/.exec(e.code)?.[1]
    return sign ? 256 + sign.toUpperCase().charCodeAt(0) : 1024 + e.keyCode
  }
  return {
    bgpu_window_open: (title, length, width, height) => {
      const id = ++last, canvas = document.createElement('canvas'), events = [], stop = new AbortController()
      canvas.dataset.rawHandle = id
      canvas.width = width
      canvas.height = height
      canvas.tabIndex = 0
      canvas.setAttribute('aria-label', host.text(title, length))
      const on = (name, f) => canvas.addEventListener(name, f, { signal: stop.signal, passive: false })
      // Where in the picture it is, whatever size the page shows it at.
      const at = e => [e.offsetX * canvas.width / canvas.clientWidth, e.offsetY * canvas.height / canvas.clientHeight]

      // A held mouse is a locked pointer. A device with only fingers needs no lock.
      const w = { canvas, events, stop, wanted: false, touch: !matchMedia('(any-pointer: fine)').matches }
      w.locked = () => document.pointerLockElement === canvas
      // Browsers refuse it now and then, for example right after Escape. The next click asks again.
      w.lock = () => { Promise.resolve(canvas.requestPointerLock()).catch(() => {}) }
      let escaped = false, finger
      document.addEventListener('pointerlockchange', () => {
        // Escape unlocks the pointer, and then most browsers keep the key to themselves.
        if (!w.locked() && w.wanted && !escaped && document.hasFocus()) events.push([3, 0, 1], [3, 0, 0])
        escaped = false
      }, { signal: stop.signal })

      on('keydown', e => {
        if (e.key === 'Escape' && w.locked()) escaped = true
        if (!e.repeat) events.push([3, key(e), 1])
        if (key(e) < 1024 && !e.ctrlKey && !e.metaKey && e.key !== 'Tab') e.preventDefault()
      })
      on('keyup', e => events.push([3, key(e), 0]))
      on('pointermove', e => {
        if (w.wanted && e.pointerType === 'touch') {
          if (finger?.id !== e.pointerId) return
          events.push([7, e.clientX - finger.x, e.clientY - finger.y])
          finger = { id: e.pointerId, x: e.clientX, y: e.clientY }
        } else events.push(w.locked() ? [7, e.movementX, e.movementY] : [4, ...at(e)])
      })
      on('pointerdown', e => {
        if (w.wanted && e.pointerType === 'touch') {
          w.touch = true
          finger ??= { id: e.pointerId, x: e.clientX, y: e.clientY }
          return
        }
        if (w.wanted && !w.touch && !w.locked()) return w.lock()
        // A pointer that the page made up cannot be captured.
        if (e.isTrusted && !w.locked()) canvas.setPointerCapture(e.pointerId)
        events.push([4, ...at(e)], [5, e.button, 1])
      })
      const lift = e => {
        if (finger?.id === e.pointerId) finger = undefined
        else if (!(w.wanted && e.pointerType === 'touch')) events.push([5, e.button, 0])
      }
      on('pointerup', lift)
      on('pointercancel', lift)
      on('wheel', e => { events.push([6, -e.deltaY / (e.deltaMode ? 1 : 40), 0]); e.preventDefault() })
      on('contextmenu', e => e.preventDefault())
      parent.append(canvas)
      canvas.focus()
      open.set(id, w)
      return id
    },
    bgpu_window_close: id => {
      const w = open.get(id)
      w.stop.abort()
      if (w.locked()) document.exitPointerLock()
      w.canvas.remove()
      open.delete(id)
    },
    bgpu_window_resize: (id, width, height) => { open.get(id).events.push([2, width, height]) },
    // A program asks in every frame. Only its first request can follow a click, so the others just tell who has the mouse.
    bgpu_window_hold: (id, on) => {
      const w = open.get(id), isNew = on && !w.wanted
      w.wanted = !!on
      if (isNew && !w.touch && navigator.userActivation?.isActive) w.lock()
      if (!on && w.locked()) document.exitPointerLock()
      return on && (w.touch || w.locked()) ? 1 : 0
    },
    bgpu_window_next: (id, at) => {
      const e = open.get(id).events.shift()
      if (!e) return 0
      new Float64Array(host.program.memory.buffer, at >>> 0, 3).set(e)
      return 1
    },
  }
}
