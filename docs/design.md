# How the rock works

The state of the rock is a fixed generator plus confirmed digs. The picture, the colliders and the contact field of the water are derived from that state and can be thrown away.

## Lattice and edits

A sample is the signed distance to the surface at a point of a 0.25 m lattice, in quanta of 1/1024 m, with a material number. Negative is rock. The lattice is fixed to the planet and has `i64` coordinates, so a place has one address at any distance from the origin.

[The generator](../pkg/bplanet/planet.blood) adds 17 octaves of noise over the direction from the centre. Tunnels follow the lines where two other noises are zero and fade out 220 m below the ground.

[A dig](../pkg/bvoxel/edit.blood) is a capsule. It sets each distance to the larger of the old one and the depth inside the capsule. Changed samples are kept in bricks of 8³, inside regions of 1,024 samples or 256 m per side. A missing brick means that the generator is still right, and a brick of pure air takes one word.

## Detail

[The tree](../pkg/bvoxel/tree.blood) covers the planet with cubes of 8³ cells on 23 levels for the Earth. A cube splits when its error passes 2 pixels and merges below 1. Faces of neighbours differ by one level at most, and [Transvoxel](../pkg/bvoxel/mesh.blood) cells close the seam.

- **Every level reads the same L0 samples.** Vertex positions are integers in 1/1024 of a cell, so both sides of a seam compute the same vertex.
- **Empty cubes are proven empty.** [Planet.survey](../pkg/bplanet/planet.blood) limits the distance over a whole box with exact noise ranges. The corners alone would miss a cave between them.
- **Each cube knows how far the eye must travel before its choice can change.** A frame only looks at the cubes that are due. Standing still costs nothing.
- **A frame has a budget.** The most visible changes go first and the rest wait. The set of cubes is complete and balanced after every call.

A test checks that the whole surface is closed in every frame of a flight with digs.

## Speed

Nearly all the time of a view goes into the generator. A mesh of 8³ cells with a ring for the slopes has 1,331 samples, each with 17 octaves. What a sample is must never change, or saved worlds and seams would break. So [a cube](../pkg/bplanet/cube.blood) gets the same bits with less work.

- **Most samples only need a side.** A polynomial through 64 points guesses the distance, with a proven limit for its error. Where the guess is farther from zero than that, the sample is rock or air and nothing more is asked. The same goes for [tunnels](../pkg/bplanet/bores.blood). About 300 samples near the surface remain, the ends of crossed edges and their neighbours.
- **[64 samples at a time](../pkg/bplanet/patch.blood), four in a register.** Each lane does the operations of the plain generator in its order. Near samples share the corners of the noise.
- **Smooth octaves come from a polynomial too.** It is wrong by some micrometres at most, and a distance is rounded to a millimetre. Only a sample within that error of the next quantum, less than one in a hundred, needs all octaves.
- **The choice of detail asks for less.** [Eight parts of a cube](../pkg/bplanet/family.blood) share the limits of each octave, and a part only computes the ones that can still change its answer. Cubes that are not due [wait in buckets](../pkg/bvoxel/agenda.blood) by the way the eye must go, without any order.

Tests compare cubes of all levels, with seams and digs, to the ones from single samples, bit by bit. The plain generator stays as the definition.

## Picture

[The renderer](../pkg/bvoxel-render) keeps the cubes on the GPU and draws them with one indirect call. Vertices are relative to a lattice point near the eye, where f32 is exact. Water particles become a smoothed depth image with refraction, as in bphysics.

## Saving

[The store](../pkg/bvoxel-store/store.blood) appends each dig to a journal of checksummed records and flushes it to the drive before the rock changes. A checkpoint writes the changed regions, then a new manifest. The old generation stays until the new one is complete. If the newest manifest or region is damaged, the store goes back one generation and replays the journal. Damage in the middle of the history is an error and not an empty world.

Tests cut the power at every step of an append, a checkpoint and the first open. Each cut must leave one whole state.

## Bodies and water

[Site](../pkg/bvoxel-physics/site.blood) copies the L0 samples around one fluid domain. Colliders and water read that copy, so they cannot disagree about the rock. Colliders are triangle meshes of 8 m. The water reads a signed distance field in which every brick owns a fixed slot, so a dig rewrites samples while the solver runs. The [live fields](https://github.com/esshka/bcompute/blob/v0.2.1/docs/integration.md#layout-and-invariants) of bcompute are made for this.

[A pool](../pkg/bvoxel-pool/pool.blood) is one such domain with water and a crate. The number of drops is part of the fluid shaders, so it is always the same and unused drops wait outside the water. Drops that reach a side or the bottom go there too.

## In a browser

The [live page](https://esshka.github.io/bvoxel/live/) runs `explore` itself. Blood compiles it to WebAssembly, bnaga writes the shaders as WGSL, and bgpu calls WebGPU. [explore-web](../apps/explore-web/main.blood) is the entry point, and [page.blood](../apps/explore/page.blood) gets time, text output and meshes from the page. The program waits for the GPU and the next frame as it does natively, so the browser must be able to suspend WebAssembly (JSPI).

A WebAssembly program has one thread here. Most of the work of the view is the generator, and the mesh of rock that nobody has dug depends on nothing but the planet and the cube. So [workers](../site/live/worker.js) run more instances of the same module and build those meshes, up to 12 at a time. They share no memory, and the page needs no special HTTP headers. Cubes that a dig can change are built by the program, which alone knows the digs. If a worker fails, the program builds everything.

The journal is the same too, but on a file system in memory. Holes last until you leave. Add `?tour` to the address to fly without hands and print the times to the console.

## Limits

- After a fast move far detail comes late. `View.update` builds only `budget` meshes in a call.
- The sun has no shadows, so a deep shaft is lit from one side.
- Meshes are built on the CPU. The [GPU kernel](../pkg/bvoxel-gpu/mask.blood) only classifies cells so far.
- Rock that is cut free stays in the air. Water is not saved.
- There is one pool at a time and its place is fixed until new water comes. The camera does not feel water.
