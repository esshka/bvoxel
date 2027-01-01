# Adding a diggable planet to a game

The library has nine packages and no window. The [window](../apps/explore) and the [mine](../apps/mine) are two complete programs that use it.

## Packages in order

1. Open a `bvoxel.world.World` with a save directory and a `bvoxel.world.Profile`. `saved_profile` tells which one the directory already has. An empty directory gives a new world. Otherwise you get the last state that reached the disk.
2. Create a `bvoxel.world.View` for the eye. Call `View.update` once per frame with a limit on new meshes. On a loading screen, call `View.finish`. To build meshes outside of the threads of Blood, such as in the workers of a web page, use `View.update_by`.
3. Open a `bvoxel.render.Renderer` on a device with the features from `bvoxel.render.required()`. Your own renderer can read the same meshes through `View.mesh`.
4. For water, open a `bvoxel.pool.Pool` on a device with the features from `mpm_gpu.required(mode)`. For your own bodies and your own water, use `bvoxel.world.Ground` directly, as [Pool](../pkg/bvoxel-pool/pool.blood) does.

```blood
let new = bvoxel.world.living(bplanet.Planet { seed: 20270101 }, bvoxel.world.Living { sea_m: 1200.0 })
let profile = bvoxel.world.saved_profile("saves/living")? ?? new
let world = bvoxel.world.World.open("saves/living", profile)?
defer bvoxel.world.World.close(move world)
let view_ = bvoxel.world.View.new(world.terrain(), lens)

// Each frame
let progress = view_.update(world.terrain(), lens, 96)
for n in view_.take_changes() {
    if view_.mesh(n) is .Some(m) { renderer.put(n, m)? } else { renderer.drop(n) }
}
let _ = renderer.show(target, camera, scene)?
```

`progress.waiting` counts the cubes that still need a change. The surface is complete and closed before that number is zero. See [explore](../apps/explore/main.blood) for the frame loop with a surface and a resize.

## Sea and climate

```blood
let g = bvoxel.world.Geography.new(planet, l) { tasks => bvoxel.world.measure_all(planet, tasks) }
let globe = bvoxel.render.Globe { radius_m: planet.radius_m, sea_m: l.sea_m, warmer_c: l.warmer_c, faces: g.faces() }
let renderer = bvoxel.render.Renderer.open(device, width, height, format, .Some(globe))?

// Each frame
let tasks = g.wants(eye, 12)
if !tasks.is_empty() { g.learn(tasks, bvoxel.world.measure_all(planet, tasks)) }
else if g.advance(12) is .Some(s) { renderer.put_window(s.window, s.pixels) }
```

`Geography.climate`, `biome` and `is_sea` answer for any direction and need no GPU. `is_sea` is exact to 50 m in the region that the eye has reached, and to 26 km elsewhere. Call `finish` before you ask about another place. `Scene.in_sea` comes from `Geography.in_sea`, and `Scene.time_s` moves the waves. For the sea in tunnels and pits keep a `Flood`:

```blood
let flood = bvoxel.world.Flood.new(world.terrain(), l)

// After each dig
flood.publish(world.terrain(), l, change)

// Each frame, before View.take_changes
if flood.advance(world.terrain(), g, 48) is .Some(box) { view_.touch(box) }

// For each changed cube
renderer.put(n, mesh, flood.shore(g, n, mesh))?
```

`Flood.holds` tells whether a point is in this water, for `Scene.in_sea` and `Props.in_sea`.

A profile without `living` has no geography, and a renderer without a globe draws as in version 0.1.

## One dig in a running game

```blood
let change = world.dig(dig)?              // on disk before it is visible
pool.publish(world, change)?              // colliders, then the contact field of the water
view_.invalidate(world.terrain(), change) // the next View.update builds the new surface
```

Call these in this order, between two ticks. An open pool needs every change of the world, also one that is far away. The exception is a pool that gets a new place with `Pool.move_to` before its next tick, because that reads the rock again.

## Water

```blood
let pool = bvoxel.pool.Pool.open(device, mode, world, bvoxel.pool.dry(place))?
defer bvoxel.pool.Pool.close(move pool)

// On a key. None means that not even the crate fits
if bvoxel.pool.pour(world.terrain(), place, eye) is .Some(start) { pool.move_to(world, start)? }

// Each 1/60 s, then draw
pool.run(1)?
let props = pool.props()?
let _ = renderer.show(target, camera, scene, .Some(props))?
```

`Pool.open` compiles the fluid shaders and takes most of a second, so open a dry pool while the world loads. `Pool.move_to` keeps the shaders and puts new water in another place. `Pool.count` reads the water back and waits for the GPU. Use it for checks and not in a frame. See [the pool of the window](../apps/explore/water.blood) for the clock.

A pool is 19.2 m wide and reaches from 13.5 m under its place to 5.7 m over it. It holds at most 110,592 drops. Water that reaches a side or the bottom leaves for good.

On a planet with a sea the pool must know where the sea is, or its water and the sea are in one place. Call `Pool.meet_sea` after `open` with water, after each `move_to`, and when `Geography.advance` returned a sheet. Call `Pool.meet_flood` when `Flood.advance` returned a box near the pool:

```blood
if flood.advance(world.terrain(), g, 48) is .Some(box) {
    view_.touch(box)
    if pool.is_near(box) { pool.meet_flood(flood)? }
}
```

Water that reaches the sea is then a part of it.

## Saving

`World.dig` waits for the disk, about 5 ms. If it fails, the rock is unchanged. Close the world and open it again. `World.checkpoint` folds the journal into region files, so the next open is fast. Call it at quiet moments and before you close.

## Coordinates

| Type | Unit | Use |
|---|---|---|
| `bvoxel.Point` | Lattice points of 0.25 m, or quanta of 1/1024 m in a dig. `i64` | Addresses and edits |
| `[f64; 3]` | Metres from the centre of the planet | Eye, camera, directions |
| `bvoxel.Frame` | Local `f32` metres with +Y up | Bodies and water |

`Frame.quanta` turns local metres into the points of a dig. `Frame.to_planet` and `Frame.to_local` convert positions, `Frame.direction` converts directions. A dig is a capsule with a radius of up to 32 m.

## Rules that are easy to break

- Positions on the GPU are relative to a lattice point near the eye. There they are exact in f32, and neighbours cannot part.
- Lattice points are `i64`. Only `Frame` makes `f32` metres, relative to a place on the ground.
- A missing brick means the generator. Air is stored.
- All levels of detail read the same L0 points. That is why seams close exactly. Do not add a smoothed coarse field.
- The cover of the ground is not a material. Never write snow or grass into the rock.
- `GENERATOR_VERSION`, `EDIT_VERSION` and, with a sea, `bclimate.VERSION` are in the save header. Change the arithmetic and you must change them. Old saves then refuse to open.
- bbox3d takes the rim of a mesh for a cliff. Each collider learns its edges from one more ring of cells, or bodies trip at the border.
- One process may open a save directory at a time. There is no lock.
