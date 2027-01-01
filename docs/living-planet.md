# Living Planet 0.2: what was accepted and how

January 2, 2027, by edition 1.1 of the specification with the checks A01 to A16 and the principles H1 to H8 of the engine. Measured on a Ryzen 9 9950X with an RTX 4080 SUPER, Windows 11, Vulkan and Blood 0.0.30. The base to compare with is commit 2c271a7. The world is seed 20270101 with the sea at 1,200 m over the radius.

![Down to one bay: 6,000 km, 1,200 km, 250 km, 50 km, 10 km and 2 km](pictures/descent.jpg)

## See it yourself

```sh
make explore                         # starts 124 m over the sea. G goes to the next place
make explore ARGS="--place bay"      # or orbit, shore, wet-side, dry-side, peak, lowland, ...
make survey                          # checks A01, A02 and A04 to A08, and all pictures in out/survey
make demo                            # the mine with water and a crate, A10
make exchange                        # water, crate, rock and sea, checks A09 and A14 to A16
```

On the [live page](https://esshka.github.io/bvoxel/live/) add `?place=2` for the bay. The numbers are the places of [the route](../apps/explore/route.blood) from 1. Without Make, run `blood build --release survey.main -o build/survey`.

1. **Orbit.** Press G. An island continent is green where the wind comes from the sea and dry behind its mountains.
2. **Bay.** Press G again, or fly there from space. The bay keeps its shape all the way.
3. **Shore.** Go down to the water and under it.
4. **Dig** on dry land. Under the grass come soil, earth and rock. Dig below the sea level beside the beach: the shaft stays dry. Then dig from it to the sea, and it fills up.
   Press P for a photo.
5. **Water.** Press F on land and dig under it. Poured water that gets to the sea becomes a part of it. In the sea itself nothing is poured.
6. **Return.** Fly to the peak or the pole, come back, quit and start again. The hole is there.

## Checks

| | Status | What was seen |
|---|---|---|
| A01 Same world twice | passed | Height, moisture and sea are the same bits at 41 places, visited in both orders by two planets. |
| A02 Another seed | passed | Seed 7 has 75 % sea and other land. Its usual start is 828 m under the sea, so it begins in a rain forest 214 km away. Coasts are wetter than inner land (163 to 103). |
| A03 Down to a bay and back | passed, by eye and by test | Six pictures above, the tour flies up and down. Tests show that the surface is closed in every frame of a flight. The coast comes from the real ground height at each level of detail. |
| A04 Three pairs of places | passed | See below. |
| A05 Borders, pole, date line | passed | Within 1 m over the date line, an edge of the cube and a pole, moisture changes by less than 0.002 of 254. The camera at the pole stands still and level. |
| A06 Bay, basin, shaft | passed | A basin 26 m under the sea level near the bay is dry. So is a shaft at the beach, 11 m under the sea. No water shows through rock. A tunnel to the sea then fills that shaft up to the level of the sea. |
| A07 Higher sea | passed | 1,200, 1,415 and 1,500 m give 64.8, 69.0 and 70.3 % sea. At 1,500 m the usual start is 176 m under water, and you begin 7 km away and are told why. |
| A08 Cuts in two kinds of land | passed | In rain forest and on ice. Both go through more than 200 bricks and show soil, earth and rock. No green and no snow on walls or under ground. |
| A09 Dam and support | passed | No drop passes the closed dam. Through the hole 56,887 of 74,617 pass it in 7 s, and none is in the rock. Without the rock under it the crate falls 5.2 m, and the floor that is left stops it. In the mine all 107,229 drops run down the new shaft, as in the base. |
| A10 Return and open again | passed | The process was killed after 6 confirmed digs and before any checkpoint. The world opened twice, and once from a copy, with the same digest of 51,200 samples. Colliders of a saved mine are checked by `make demo`. |
| A11 Old save, damaged save | passed | A mine saved by the base opens without a sea. All 141,312 samples have the digest that the base computes, and nine of ten pictures of a tour on an old world are the same files. The tenth has flying drops and differs in one pixel by 1 of 255, as it does between two runs of the base. With its only manifest damaged, a world is refused in words and no file changes. |
| A12 Native and browser | passed in Chrome | Same cameras: forest, peak and pole differ in less than 0.01 % of the pixels. At the bay 0.2 % differ and right over the water of the shore 5 %, where waves moved. Firefox, Safari and other GPUs were not tested. |
| A13 Speed | passed on one computer | [Measurements](benchmarks.md#sea-and-climate). No new stops. A picture takes about twice the GPU time, 1.3 ms at most at 1080p. Slower computers and macOS were not measured, so 60 frames per second on a usual PC is still open. |
| A14 Water and crate | passed | See below. |
| A15 Who looks, and how | passed | The same pit, water and dig for 8 s: with an eye that stands still, one that flies 936 km away, a picture of 1,440 lines in place of 450, and 30 pictures per second in place of 60. All 103,120 drops, the crate and the rock end the same. |
| A16 Where water goes | passed | A closed bowl keeps its 74,617 drops for 20 s. Through an open bottom all leave, none comes back and no rock changes. Water that runs down a beach or meets the sea in a pit becomes sea, and no drop was in the sea at any count. The sea stays as it is. |

`make survey` and `make exchange` print the numbers, here from one run: [survey](measurements/survey.txt), [exchange](measurements/exchange.txt). A10 to A13 were done by hand with the programs of this repository.

### Water moves the crate, and the crate holds the water (A14)

![Above, calm water and the stream 3 s after the dam opened. Below, the same stream with a free way and with the crate in it](pictures/exchange.jpg)

Each pair begins with the same drops and the same rock, and one thing is different.

| | One thing changes | Result after 7 s |
|---|---|---|
| Water on the crate | The dam opens or stays closed | The crate goes 3.69 m in the stream and 0.16 m in calm water |
| Is it the hole itself? | The same hole without any water | The crate goes 0.00 m |
| Crate on the water | The crate is in the channel or in another room | 13,771 drops get past a narrow place with the crate in front of it, 38,709 without |

In the lower pictures the crate that is not in the channel stands in a room nearer to the camera.

### The three pairs of places (A04)

![The pairs: rain forest, ice and coast above, and savanna, steppe and inner land below](pictures/pairs.jpg)

| Pair | Height | Warmth | Moisture | Land |
|---|---:|---:|---:|---|
| Peak · low land, both at 33.6° north | 6,980 · 105 m | −30 · 11 °C | 31 · 71 | Ice · steppe |
| Side to the wind · side behind the ridge, at 2.2° north | 648 · 606 m | 24 · 24 °C | 214 · 98 | Rain forest · savanna |
| Coast · 1,500 km inland, at 15.4° south | 150 · 209 m | 23 · 23 °C | 179 · 86 | Rain forest · savanna |

![Kinds of land. Pink is dry ground below the sea](pictures/map-biomes.jpg)

## The principles of the engine

| Principle | What shows it in this release | Checks |
|---|---|---|
| H1 One rock | A dig changes the bodies, the water and the picture within one step of the game, in this order. | A03, A08, A09, A10 |
| H2 What a thing is | Cover is never a material. A cut shows the rock that is there. | A04, A08, A10 |
| H3 Both ways | Crate and water move each other. Rock only acts on them, because nothing wears it down yet. The sea takes water and gives none back. | A09, A14, A16 |
| H4 Nothing from nowhere | The sea has a fixed height and is the only source and the only sink beside the edge of the pool. Digging removes rock for good. | A06, A08, A14, A16 |
| H5 Detail | No camera and no picture changes the water, the crate or the rock. | A03, A05, A12, A15 |
| H6 What stays | Digs and the profile of the world are saved. Water and crate are not, and after a start nothing says that they were. | A01, A02, A07, A10, A11 |
| H7 Any solver | The checks ask what water and bodies do and not how. See below. | A09, A10, A14 |
| H8 The whole scene | Times are of whole frames on a whole tour. | A12, A13, A15 |

**With another solver these must still hold:** a closed dam holds all water, and a hole lets it through. No water is in the rock beyond one cell of the fluid. A crate without support falls and does not go through the rock that is left. A stream moves the crate by metres and calm water does not. A crate in a narrow place holds back at least half of the water. A closed bowl loses nothing. No water of the pool is in the sea. The camera changes none of this. `make exchange` has these limits, and not the exact numbers above.

## Old worlds

A save made before the sea has another identity and opens as it was. It gets no sea and no climate, and there is no way to add them to it. New directories get the new world, and `explore` now uses `saves/living`, so `saves/earth` is not touched unless you name it.

If the newest files of a save are damaged, the store goes back one generation and replays the journal, as before. If nothing whole is left, or another version made the save, `explore` says so, changes nothing and makes no new world in its place.

## What is only a picture, and what comes later

- **The sea only takes.** Poured water that gets there is gone, and the sea does not rise. It does not push or lift anything, so the crate and the camera pass through it. It fills what you dig, but at once and without a stream, and from a dig only 16 to 32 m into natural caves. Flowing water is for later releases.
- **A natural cave under the sea** with no dig near it is dry from inside and looks full from above. You can pour water in it if you are inside.
- **Poured water runs slower than the clock below 20 pictures per second,** because a slow computer would fall behind more and more.
- **Basins under the sea level are dry,** also the large one in the north of the largest continent. Lakes and rivers come with 0.4.
- **Forest is a color.** There are no trees and no grass blades. Seasons and weather do not change.
- No shadows and no day and night yet, those are for 0.3.
- Near the border of two kinds of land the picture mixes them with some noise, so `Geography.biome` can name the neighbour of what you see.
- In the browser the holes last until you leave the page.
