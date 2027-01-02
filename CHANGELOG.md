# Changelog

The format is [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the
versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

All packages of this workspace have one version. The public API is every `pub`
item in `pkg/` and the format of a save. While the version is 0.x, a change that
breaks one of them raises the minor number, and all others raise the patch
number. A new `GENERATOR_VERSION` or `EDIT_VERSION` breaks saves. Apps and
`vendor/` are not part of the API.

## [Unreleased]

## [0.2.1] - 2027-01-02

The first tagged release. There was no release of 0.2.0, so this section has all
changes since 0.1.0. What the documents call 0.2 is `main` at commit f98ee8a.

### Added

- `bvoxel_pool`: `Pool.tally` counts the drops that are here, in the sea and over
  the edge, as a `Tally`. `Pool.points`, `Pool.bricks` and `ground_of` tell which
  ground a pool has or would get. See [the guide](docs/integration.md#water-and-the-sea).
- `bvoxel_world`: `Geography.has_sea` is the answer for whatever changes the
  world, and `is_sea` the one for pictures. `tiles_of`, `Geography.lacks`, `chart`
  and `hold` make and keep charts wherever the eye is. `Flood.watch`, `ahead` and
  `connect` let the sea into every dig that leads to a pool at once. `bclimate`:
  `Sea.known_at`.
- `survey`: flights over a border of moisture, the pole and the date line that
  measure the horizon, and a cut through the border of two regions.
- `exchange`: the part `basin`, with a closed basin, an open shore and a canal for
  an eye that stays and one that goes away.
- `explore --bench FILE` plays a fixed route and writes the times of whole frames.
  `tools/bench.py` compares two builds with it, on Windows.

- A sea and a climate for new worlds. `bclimate`: where the sea can come to, down
  to places of 50 m, and wind, rain, warmth and nine kinds of land.
- `bvoxel_world`: `Profile` and `Living` say what a world is made of, and
  `saved_profile` reads it from a save. `Geography` has the sea and the climate
  of a planet and follows the eye. `Spot` is a camera that anybody can find again.
- `bvoxel_render`: a `Globe` for `Renderer.open` and `Renderer.put_window`. The
  sea has shallows, waves and a view from below. What covers the ground is worked
  out for each pixel and never part of the rock.
- `explore`: a route of eleven places with the key **G**, `--place`, `--seed`,
  `--sea`, `--warmer`, `--no-sea` and `--rounds`. If the usual start is under the
  sea you begin at the next good land. A save that does not open is explained in
  words and never changed.
- `survey`: checks the sea and the climate, and takes the pictures of the route.
  `--look` can show the digs of a saved world.
- The sea fills what somebody dug below its height, if there is a way for it.
  `bvoxel_world`: `Flood`, `View.touch` and `Geography.spot`. `bvoxel_render`: a
  fourth argument for `Renderer.put`, and `Scene.flash`.
- `agent`: the game as a server of the Model Context Protocol, with one world that
  stays open. Look, play, dig, pour, probe, slice, rewind and verify. It shares
  `Game` with `explore`. `tools/agent.mjs` starts it, and again after each build.
  It needs the packages `mcp` and `mcp.stdio` of Blood, see `package.lock`.
- Poured water that reaches the sea becomes a part of it. `bvoxel_pool`:
  `Pool.meet_sea`, `meet_flood`, `is_near` and `drops`. `bvoxel_world`:
  `Flood.pack`. In the sea and through it `explore` pours no water.
- `exchange`: checks what water, crate, rock and sea do to each other.
- `explore`: a photo with the key **P** or F12. The file has the world and the
  camera as a comment. `bvoxel_render.png` takes such a comment.
- `bplanet`: `Planet.heights` for many points at once, `Planet.height_near`, and
  `Planet.snowy`. `bvoxel_store`: `identity`.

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

- `Pool.meet_sea` only trusts the finest charts. Chart and hold the ones for
  `Pool.points` before, or the sea takes no drop over the natural ground. Do not
  call it any more when `Geography.advance` returns a sheet. `Outlet.forget` needs
  the GPU.
- `survey --look` with a save shows the planet, sea, warmth and digs of that save,
  also of a dry world from before the sea. It reads the files and changes none. A
  save that is missing, damaged or of another version is refused in words.
- The live page is built again, with the water of this version. In headless Chrome
  it shows what the native program does. See [the comparison and its
  limits](docs/living-planet.md#native-and-browser-a12).
- A channel to the sea reaches poured water in the frame of its dig, after 18 ms and
  not 61. That frame is longer, and the picture is complete after 101 ms and not 83.
  Measured on one fast computer, see [whole frames](docs/benchmarks.md#whole-frames-in-021).

- `World.open` takes a `Profile` and not a `Planet`. Worlds of version 0.1 open as
  before, without a sea, and every sample and picture of them is the same.
- New worlds have soil and not snow on high ground. Snow now comes from the climate.
- `explore` keeps its holes in `saves/living`, the app for macOS in `living`.
- `bvoxel.surface` asks for a `Rock` at both ends of an edge, and a `Vertex` knows
  the height of the first ground there. `Cube.material` is now `Cube.rock`.

- The view is 5 to 19 times faster with many threads, and its first load 10 to 14
  times. On one thread it is 7 to 18 times. Meshes, saves and the generator are
  the same to the last bit. See [the measurements](docs/benchmarks.md).
- `View.finish` settles the detail before it builds, so it returns fewer meshes.
- `bvoxel.mesh` takes at most 63 cells per side and 31 with seams, not 64.
- bphysics 0.2.1 is a Git submodule in `vendor/bphysics`, with bcompute 0.2.1
  inside. An existing clone needs `git submodule update --init --recursive`. The
  namespaces `bcompute.gpu`, `mpm.gpu` and `bphysics.gpu` are now `bcompute_gpu`,
  `mpm_gpu` and `bphysics_gpu`, also in the API of `bvoxel_gpu`.
- `make` puts programs into `build/`. `out/` only has what they write.

### Fixed

- The camera took poured water away. In a closed basin under the sea level all
  drops became sea when the eye went far away, also without any time. Now only a
  way to the sea takes them. See [the counts](docs/living-planet.md#release-021).
- `survey --look` put the digs of a saved world on the usual planet, with the
  wrong heights, sea and climate.

- On a slope the drops that `bvoxel_pool` does not use came out of the rock as
  extra water.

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
