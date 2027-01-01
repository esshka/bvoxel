# bvoxel

A planet of rock that you can dig anywhere, for [bphysics](https://github.com/esshka/bphysics) and [bcompute](https://github.com/esshka/bcompute). Blood 0.0.30.

The state of the rock is a fixed generator plus confirmed edits. Three things are made from that one state: the meshes you see, the colliders of rigid bodies, and the contact field of the MPM water.

```sh
make test    # all tests. The GPU ones need an adapter
make check   # types and lint
make demo    # digs a mine, floods it, saves, opens it again. Pictures in out/pictures
```

## Packages

| Package | Owns | Main calls |
|---|---|---|
| `bvoxel` | Addresses, bricks, digs, Transvoxel meshes, balanced detail. No capabilities | `Dig.carve`, `mesh`, `cut` |
| `bplanet` | The generator, its proven limits, rock with edits | `Planet.sample`, `Planet.bounds`, `Terrain.dig` |
| `bvoxel_store` | Journal, checkpoints, recovery after a crash | `open`, `Store.append`, `Store.checkpoint` |
| `bvoxel_physics` | A local frame with +Y up, colliders, the MPM field | `Site`, `Colliders` |
| `bvoxel_world` | The order of it all, one revision for every view | `World.dig`, `Ground.publish`, `View.update` |
| `bvoxel_gpu` | Classification of surface cells on the GPU | `prepare` |
| `bvoxel_render` | Offscreen pictures for checks | `Renderer.draw`, `png` |

`vendor` is the vendor directory of bphysics plus its two packages. Three files have local additions, see [vendor/README.md](vendor/README.md). Move them to bcompute and bphysics when they are stable.

## One dig in a running game

```blood
let change = world.dig(dig)?                            // on disk before it is visible
let bricks = ground.publish(world, mut bodies, change)? // colliders and contact field
system.patch_terrain(ground.field(), bricks)?           // before the next System.advance
view.invalidate(change)                                 // the next View.update builds the rest
```

Call these between two ticks. [apps/mine](apps/mine) is the complete example.

## Rules that are easy to break

- Lattice points are `i64`. Only `Frame` makes `f32` metres, relative to a place on the ground.
- A missing brick means the generator. Air is stored.
- All levels of detail read the same L0 points. That is why seams close exactly. Do not add a smoothed coarse field.
- `GENERATOR_VERSION` and `EDIT_VERSION` are in the save header. Change the arithmetic and you must change them. Old saves then refuse to open.
- bbox3d takes the rim of a mesh for a cliff. Each collider learns its edges from one more ring of cells, or bodies trip at the border.
- One process may open a save directory at a time. There is no lock.

## Limits

- `View.update` chooses detail for all directions, on the calling thread. With the camera on the ground of an Earth it takes about 55 ms even if nothing changed. Run it beside the frame, or add a view cone and a cache of limits first.
- Meshes are built on the CPU. The GPU only classifies cells so far.
- `World.dig` waits for the disk, about 5 ms.
- Rock that is cut free stays in the air. Water is not saved. The physics site does not move.

Measured on an M1 Max with `make demo`, single runs: a dig that changes the rock under 107,229 water particles takes 5 ms to save and cut and 11 ms for colliders and water field together with the upload.
