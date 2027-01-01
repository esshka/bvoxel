# bvoxel

A planet of rock that you can dig anywhere, for [bphysics](https://github.com/esshka/bphysics) and [bcompute](https://github.com/esshka/bcompute). Blood 0.0.30.

The state of the rock is a fixed generator plus confirmed edits. Three things are made from that one state: the meshes you see, the colliders of rigid bodies, and the contact field of the MPM water.

```sh
make test    # all tests. The GPU ones need an adapter
make check   # types and lint
make explore # a window: fly from orbit to the ground and dig. Saved in saves/earth
make flight  # times the view along four camera paths, without a GPU
make demo    # digs a mine, floods it, saves, opens it again. Pictures in out/pictures
```

## The window

| Key | Action |
|---|---|
| W A S D or arrows | Fly. Space and C go up and down, Shift is four times faster |
| Mouse | Look |
| Left button | Dig where the ring is, up to 60 m away. Hold it for a tunnel |
| 1 to 5 | Radius of the hole: 0.5, 1, 1.5, 3, 6 m |
| Wheel | Speed. It also grows with the height |
| Escape | Free the mouse. Again: quit |

`./out/explore --tour DIR SAVE_DIR` flies without hands for 15 s and writes six pictures and its timing.

## Packages

| Package | Owns | Main calls |
|---|---|---|
| `bvoxel` | Addresses, bricks, digs, Transvoxel meshes, balanced detail. No capabilities | `Dig.carve`, `mesh`, `Tree.follow` |
| `bplanet` | The generator, its proven limits, rock with edits | `Planet.sample`, `Planet.survey`, `Terrain.dig` |
| `bvoxel_store` | Journal, checkpoints, recovery after a crash | `open`, `Store.append`, `Store.checkpoint` |
| `bvoxel_physics` | A local frame with +Y up, colliders, the MPM field | `Site`, `Colliders` |
| `bvoxel_world` | The order of it all, one revision for every view | `World.dig`, `Ground.publish`, `View.update` |
| `bvoxel_gpu` | Classification of surface cells on the GPU | `prepare` |
| `bvoxel_render` | Cubes on the GPU, pictures for a window or a file | `Renderer.put`, `Renderer.show`, `Renderer.draw` |

`vendor` is the vendor directory of bphysics plus its two packages. Three files have local additions, see [vendor/README.md](vendor/README.md). Move them to bcompute and bphysics when they are stable.

## One dig in a running game

```blood
let change = world.dig(dig)?                            // on disk before it is visible
let bricks = ground.publish(world, mut bodies, change)? // colliders and contact field
system.patch_terrain(ground.field(), bricks)?           // before the next System.advance
view.invalidate(world.terrain(), change)                // the next View.update builds the new surface
// After View.update, give View.take_changes to Renderer.put and Renderer.drop.
```

Call these between two ticks. [apps/mine](apps/mine) is the complete example.

## Rules that are easy to break

- Positions on the GPU are relative to a lattice point near the eye. There they are exact in f32, and neighbours cannot part.
- Lattice points are `i64`. Only `Frame` makes `f32` metres, relative to a place on the ground.
- A missing brick means the generator. Air is stored.
- All levels of detail read the same L0 points. That is why seams close exactly. Do not add a smoothed coarse field.
- `GENERATOR_VERSION` and `EDIT_VERSION` are in the save header. Change the arithmetic and you must change them. Old saves then refuse to open.
- bbox3d takes the rim of a mesh for a cliff. Each collider learns its edges from one more ring of cells, or bodies trip at the border.
- One process may open a save directory at a time. There is no lock.

## Limits

- After a fast move far detail comes late. `View.update` builds only `budget` meshes in a call, the most visible first. The surface is closed all the time.
- The sun has no shadows, so a deep shaft is lit from one side.
- Meshes are built on the CPU. The GPU only classifies cells so far.
- `World.dig` waits for the disk, about 5 ms.
- Rock that is cut free stays in the air. Water is not saved. The physics site does not move.

Measured on an M1 Max with `make demo`, single runs: a dig that changes the rock under 107,229 water particles takes 5 ms to save and cut and 11 ms for colliders and water field together with the upload.

`make flight` on the same machine: Earth, 1080p, 96 meshes per frame at most, 240 frames, CPU time of `View.update` only.

| Path | p50 | p99 | Worst of 3 runs | Meshes still late at the end |
|---|---:|---:|---:|---:|
| Stand on the ground | 0.0 ms | 0.0 ms | 0.0 ms | 0 |
| Walk, 5 m/s | 1.1 ms | 2.7 ms | 7.2 ms | 0 |
| Fly, 300 m/s at 250 m | 3.3 ms | 5.1 ms | 12.3 ms | 3,646 |
| Fall from 4,000 km in 4 s | 3.9 ms | 5.8 ms | 15.1 ms | 42,598 |

The first load on the ground builds 67,687 meshes in 2.5 s.

The window tour at 1600 x 900 takes 4.2 to 4.6 ms of CPU for the middle frame and 17 to 25 ms at p99, with 16 to 20 of 901 frames late. Two runs, on a computer with a load of 36 from other programs.
