// Shares the meshes of a frame among workers. A piece is five numbers, and the
// answers keep the order of the pieces.
const WORDS = 5

export class Farm {
  workers = []

  constructor(module) {
    const count = Math.max(1, Math.min(navigator.hardwareConcurrency - 1, 12))
    for (let i = 0; i < count; i++) {
      const worker = new Worker(new URL('./worker.js', import.meta.url), { type: 'module' })
      worker.postMessage({ module })
      this.workers.push(worker)
    }
  }

  /** Gives the words of all meshes, or nothing if a worker failed. Then the program builds alone. */
  async build(pieces) {
    if (!this.workers.length) return
    const count = pieces.length / WORDS
    // Some pieces take longer, so each worker gets a few small parts.
    const size = Math.min(32, Math.max(2, Math.ceil(count / this.workers.length / 3)))
    const answers = []
    let next = 0
    try {
      await Promise.all(this.workers.map(async worker => {
        while (next < count) {
          const first = next
          next += size
          answers[first / size] = await ask(worker, pieces.slice(first * WORDS, (first + size) * WORDS))
        }
      }))
    } catch (error) {
      console.error(error)
      this.close()
      return
    }
    const all = new Uint32Array(answers.reduce((n, a) => n + a.length, 0))
    let at = 0
    for (const a of answers) { all.set(a, at); at += a.length }
    return all
  }

  close() {
    for (const worker of this.workers) worker.terminate()
    this.workers = []
  }
}

const ask = (worker, pieces) => new Promise((resolve, reject) => {
  worker.onmessage = ({ data }) => (data.answer ? resolve(data.answer) : reject(Error(data.error)))
  worker.onerror = event => reject(Error(event.message || 'A worker did not start.'))
  worker.postMessage({ pieces }, [pieces.buffer])
})
