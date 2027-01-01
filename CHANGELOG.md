# Changelog

The format is [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the
versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

All packages of this workspace have one version. The public API is every `pub`
item in `pkg/` and the format of a save. While the version is 0.x, a change that
breaks one of them raises the minor number, and all others raise the patch
number. A new `GENERATOR_VERSION` or `EDIT_VERSION` breaks saves. Apps and
`vendor/` are not part of the API.

## [Unreleased]

### Added

- A landing page for GitHub Pages, and guides for integration, design and
  measurements in `docs/`.
- `make mac-app` and `make bundle`: `explore` as an application for macOS.

- A live page: `explore` compiled to WebAssembly and drawn with WebGPU. `make web`
  builds it.
- `bvoxel_world`: `View.update_by` takes the meshes from a function of the caller,
  `build` makes one, and `is_edited` tells whether it needs the digs.

- `bvoxel`: `Grid`, `surface` and `seam_faces` make a mesh from samples of which
  only the ones near the surface are known. `bplanet`: `Terrain.cube` finds those,
  `Terrain.read` gives all samples of a box, and `Terrain.judge_near` keeps what
  neighbours share. `bvoxel_world`: `build_all`.

### Changed

- The view is 5 to 19 times faster with many threads, and its first load 10 to 14
  times. On one thread it is 7 to 18 times. Meshes, saves and the generator are
  the same to the last bit. See [the measurements](docs/benchmarks.md).
- `View.finish` settles the detail before it builds, so it returns fewer meshes.
- `bvoxel.mesh` takes at most 63 cells per side and 31 with seams, not 64.
- bphysics 0.1.0 is a Git submodule in `vendor/bphysics`, with bcompute 0.1.0
  inside. An existing clone needs `git submodule update --init --recursive`. The
  namespaces `bcompute.gpu`, `mpm.gpu` and `bphysics.gpu` are now `bcompute_gpu`,
  `mpm_gpu` and `bphysics_gpu`, also in the API of `bvoxel_gpu`.
- `make` puts programs into `build/`. `out/` only has what they write.

## [0.1.0] - 2027-01-01

### Added

- `bvoxel`: bricks of rock on an integer lattice, digs as capsules, Transvoxel
  meshes whose seams close exactly, and a tree of cubes that follows the eye.
- `bplanet`: a planet from a seed, with caves and ore, and proven limits for
  the rock in any box.
- `bvoxel_store`: a journal and checkpoints that survive a power cut at every
  write.
- `bvoxel_physics`: colliders for bbox3d that bodies slide over without a bump,
  and a contact field for the MPM water.
- `bvoxel_world`: one revision of the rock for the view, the bodies and the
  water. A dig is on disk before it is visible.
- `bvoxel_pool`: water and a crate on 19 m of ground. Both react to digs, and
  water that reaches the edge leaves.
- `bvoxel_render`: terrain that stays on the GPU, water and boxes, for a window
  or a picture.
- `bvoxel_gpu`: classification of surface cells on the GPU.
- `explore`: a window to fly from orbit to the ground, dig, and pour water.
- `mine` and `flight`: a check of a whole mine, and a benchmark of the view.
