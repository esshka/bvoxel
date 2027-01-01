# bgpu sources

This workspace carries the runtime packages and one shared bnaga from
[Joseluk/bgpu at 8e119a6](https://github.com/Joseluk/bgpu/tree/8e119a6d297e3e5075228fcfee26cb394f091a5d/pkg).
See [LICENSE](LICENSE) and [third-party notices](THIRD-PARTY-NOTICES.md).

The snapshot contains the `*.blood` and `*.md` files of bgpu, bgpu-core, bgpu-types,
bgpu-hal, bgpu-vk, bgpu-metal, bgpu-gl, bgpu-d3d12, bgpu-window and bnaga, excluding
`*_tests.blood`. The original archive also had copies of both notices in bnaga.
Keep the packages on one revision. The bnaga IR passed into bgpu must match
the one produced by bcompute. No build-time download or system-wide package
installation is necessary.

Local compatibility change for Blood 0.0.30 in `bgpu-vk/loader.blood` —
Lookup owns the first missing symbol's text instead of storing a borrowed
C string. No change to the native API, successful lookup path or generated
function tables. The plain table builder otherwise fails with view_escapes.

# bphysics workspace

- bcompute, bcompute-gpu, mpm and mpm-gpu are the runtime from the sibling
  bcompute workspace at 9bc54d0bc3ddffdcb44fdd4ab0123dc08900c31a.
  The bgpu snapshot above is shared with those packages.
- bbox3d is the runtime of [Joseluk/bbox3d](https://github.com/Joseluk/bbox3d/tree/16ed1bce7accd2f0bc38b3532af1faf3930b14ff/pkg/bbox3d)
  0.2.4, excluding *_tests.blood. See [license](bbox3d/LICENSE) and
  [third-party notices](bbox3d/THIRD-PARTY-NOTICES.md).

Local transfer extension for bphysics

- `mpm/mls/step.blood` adds a builder callback, `Plan.g2p2g_with`, after
  advection and before the particle write and deposit. Both sides of the
  solver invariant see exactly the same transferred sample. The ordinary
  `g2p2g` supplies the identity transform. The callback receives the stable
  particle ID, which packed plans read from the record because they sort the
  records in memory.
- `mpm-gpu/{solver,program,package}.blood` accepts the generated module
  and extra bindings for a single material through `Solver.open_configured`.
  `Solver.open` remains source-compatible. There are no return-pipe
  parameters or demo geometry in these packages.

# bvoxel workspace

Everything above is the vendor directory of bphysics at
4512e70ac3bb8306adc2ad79dbce6c25560242c8, plus its two packages bphysics and
bphysics-gpu. Local extension for rock that changes under running water

- `mpm/live.blood` adds `Field.live` and `Field.update`, a contact field with
  a fixed slot for every brick. The kernels and the page format are unchanged.
- `mpm-gpu/solver.blood` keeps the sample buffer and adds `Solver.patch_field`.
- `bgpu-window/{web,mouse}.blood` hold the mouse in a browser, which is pointer
  lock there. [site/live/web.js](../site/live/web.js) is `bgpu-window/web.js` of
  the same bgpu revision plus this, fingers, and keys of other alphabets.
  [site/live/bgpu.js](../site/live/bgpu.js) is `bgpu-hal/web/bgpu.js`, unchanged.
- `bgpu-hal/web/{instance,pipeline}.blood` and `mpm-gpu/device.blood` are the ones
  of bphysics at 121d30a, which pass on WebGPU subgroups and pick the transfer
  mode of a browser.
- `bphysics-gpu/system.blood` adds `System.patch_terrain` and the option `drain`
  of `Options`, with its kernel in `bphysics-gpu/drain.blood`. `System.restart`
  starts again with other water on other rock.
