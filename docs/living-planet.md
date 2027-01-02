# Living Planet 0.2: what was accepted and how

January 2, 2027, by edition 1.1 of the specification with the checks A01 to A16 and the principles H1 to H8 of the engine. Measured on a Ryzen 9 9950X with an RTX 4080 SUPER, Windows 11, Vulkan and Blood 0.0.30. The base to compare with is commit 2c271a7. The world is seed 20270101 with the sea at 1,200 m over the radius.

![Down to one bay: 6,000 km, 1,200 km, 250 km, 50 km, 10 km and 2 km](pictures/descent.jpg)

## See it yourself

```sh
make explore                         # starts 124 m over the sea. G goes to the next place
make explore ARGS="--place bay"      # or orbit, shore, wet-side, dry-side, peak, lowland, ...
make survey                          # checks A01, A02 and A04 to A08, and all pictures in out/survey
make demo                            # the mine with water and a crate, A10
make exchange                        # water, crate, rock and sea, checks A06, A09 and A14 to A16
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

This is what 0.2 showed at commit f98ee8a. A05, A06, A08, A12, A13, A15 and A16 have newer results [below](#unreleased-021), and for water in a closed basin A15 and A16 did not hold in 0.2.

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

`make survey` and `make exchange` print the numbers, here from one run of 0.2: [survey](measurements/survey.txt), [exchange](https://github.com/esshka/bvoxel/blob/f98ee8a0ed09f8e293a23b5487d4486d706d8cce/docs/measurements/exchange.txt). A10 to A13 were done by hand with the programs of this repository.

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

## Unreleased: 0.2.1

A review of 0.2 at commit f98ee8a found that the camera could take water out of a closed basin, that `survey --look` showed a saved world on the wrong planet, and that two checks left gaps. This is what changed since, measured on the same computer with the changes of 0.2.1 on top of f98ee8a.

| | Status | What was seen |
|---|---|---|
| A05 Borders in motion | passed | The game flies level over 966 km from rain forest to savanna, over the north pole and over the date line, 1,302 frames in all. In the 262 pictures that were measured the horizon is where the heights of the planet put it, to 0.12 degrees of roll and 4.3 of 720 rows. The view never turns by itself and no picture jumps. |
| A06 Closed basin | passed | Water in the basin 25.9 m under the sea level never becomes sea, wherever the eye is. See below. |
| A08 Cut through two regions | passed | The cut in the rain forest now crosses the border of two regions of the store, at y = 247,808 m. Both sides show soil, earth and rock, and all 1,042 samples of the wall are of the planet. After a visit to the peak the picture is the same, and saved and opened again the wall is, too. |
| A12 Native and browser | passed in headless Chrome on one computer | The page is built again. Without moving water at most 0.86 % of the pixels differ from the native program, and water goes to the same places. See below for the limits. |
| A13 Speed | measured on one computer, 60 frames per second on a usual PC is open | The same as 0.2 but at a channel to the sea: the water knows the sea after 18 ms and not 61, and the picture is complete after 101 ms and not 83. See below. |
| A15 Who looks, and how | passed | The runs of 0.2 end as before. New are the basin, an open shore and a canal, each with an eye that stays and one that goes away. The drops that are left, in the sea and over the edge are the same numbers for both. |
| A16 Where water goes | passed | Each drop is now counted as here, in the sea or over the edge of the pool. A beach with sea beside it takes water, and a canal of 315 m takes all of it. See below. |

The evidence: [flights and cut](measurements/survey-crossings.txt), [water](measurements/exchange.txt), [browser](measurements/web.txt), [speed](measurements/frames-0.2.1.txt). `make survey` and `make exchange` print the first two again.

![Above from rain forest to savanna, in the middle over the pole, below over the date line: start, middle and end](pictures/crossings.jpg)

![The cut through two regions. The red post stands on their border. On the right the same place after the return](pictures/cut-region-border.jpg)

### Only a way to the sea takes water (A06, A15, A16)

In 0.2 the pool asked the same charts as the picture. When the eye went away, the fine chart of the basin went, too, and the coarse one takes that place for sea. Now the pool has charts of its own ground that stay, and a dig lets the sea in at once wherever the eye is.

Drops in the closed basin, counted on the GPU. No time passes between the three places of the eye:

| | Near | Far, over the pole | Near again |
|---|---:|---:|---:|
| f98ee8a, just poured | 103,376 | 0 | 0 |
| 0.2.1, just poured | 103,376 | 103,376 | 103,376 |
| 0.2.1, after 2 s | 60,550 | 60,550 | 60,550 |

The row of f98ee8a is from a run of that commit for this report and is not in the evidence above. After 2 s none of the other 42,826 drops is in the sea: they ran over the edge of the pool, which is 19 m wide. It is the same for an eye that flies away and back in these 2 s, and for a picture of 1,440 lines.

Where there is a way, the sea takes the water:

| | Poured | Here | In the sea | Over the edge |
|---|---:|---:|---:|---:|
| Beach 0.11 m over the sea, after 8 s | 103,485 | 0 | 12,952 | 90,533 |
| The same beach, after 4 s, for both eyes | 103,485 | 92 | 12,895 | 90,498 |
| Pit near the shore, before the canal | 102,626 | 102,626 | 0 | 0 |
| The same pit in the first picture after the canal, for all three eyes | 102,626 | 0 | 102,626 | 0 |

The three eyes stay, leave right after the dig, or are far away before it. The sea fills 547 m³ each time.

**The beach of 0.2 was a weak check.** It was 0.52 m over the sea, and no drop was ever counted in the sea there. So [that run](https://github.com/esshka/bvoxel/blob/f98ee8a0ed09f8e293a23b5487d4486d706d8cce/docs/measurements/exchange.txt) showed that the water left the beach, but not that the sea took it. The new place has sea beside it, at least on a quarter of the ground of the pool. In the 8 counts of the longer run there, one each second, at most 268 drops were in the sea and not yet taken.

Who uses the packages without `Game` has to chart and hold the ground of a pool: [Water and the sea](integration.md#water-and-the-sea), [Where the water went](integration.md#where-the-water-went).

### `survey --look` shows the world that was saved

In 0.2 it put the digs of a save on the usual planet. Now seed, sea, warmth, rock and digs come from the save, and a world from before the sea is shown without one.

```sh
build/survey --look out/look 1.591 -4.014 900 0 -20 SAVE_DIR
```

For a save with seed 7 and the sea at 1,500 m the ground there is 1,595.09 m under the sea. 0.2 answered with the usual planet, where it is 3.45 m over the sea. [Tests](../apps/survey/look_tests.blood) compare heights, climate and materials in and beside the digs with the world that `explore` opens, for the usual planet, for seed 7, for seed 7 with a higher sea and more warmth, and for a dry world. A directory that is missing or has no world, a damaged save and one of another version are refused in words. No file of a save changes.

### Native and browser (A12)

The live page is built again from the sources of 0.2.1. It ran in headless Chrome 159 with WebGPU on the RTX 4080 SUPER, against the native program with Vulkan, its default here. The same tour at all twelve places (the start and the eleven of the route) gives ten pictures of 1600 × 900 each. The table has the part of the pixels that differ by more than 2 of 255, as the range over the pictures. [All numbers](measurements/web.txt) are in one file.

| Pictures | Pixels that differ |
|---|---:|
| Flight, and the first moment after water is poured, 72 pictures | 0.00 to 0.86 % |
| While the tour digs, ten places where the water moves, 30 pictures | 8.6 to 37.6 % |
| The same moments in orbit, where nothing was poured, and at the shore, where the sea came in, 6 pictures | 0.03 to 0.08 % |
| At the end of each tour, 12 pictures | 0.03 to 0.57 % |

**Water that moves has no exact picture to compare with.** The native program differs from itself as much when the camera looks 0.00003 radians higher: at the bay 10 to 35 %, and 11 to 35 % between browser and native. So for these pictures the check is where the water goes. At the shore, 135 frames after the water was poured, 38,980 of 103,394 drops were sea in the browser and 38,954 in the native program. None was left in the pool. At the end of 11 of 12 tours the same number of drops is left, and at the twelfth one drop more or less. Where drops were counted, none was in the rock.

Flying, turning, pouring, digging, a photo, the next place and a new start also work with keys and mouse. These pictures were compared by eye only. There was no error in the tours or in this run.

What this does not show:

- **The lock of the mouse.** Headless Chrome has none, so the test answered that call in place of the browser.
- **Other browsers and computers.** A window on a screen, touch, Edge, Firefox, Safari and other graphics cards were not tested.
- **New water stops the page for about 0.8 s,** and the native program for about 0.07 s. The page of 0.2 does the same, so this is an old limit and not fixed. These times are not a measurement for A13.
- **Direct3D 12 is not supported by the native program.** With `WGPU_BACKEND=dx12` the shader of the sky does not compile, and 0.2.1 did not change that shader. Only the check of the browser reported this. It is not in its file, and nobody repeated it. All native results here are from Vulkan.

### Whole frames (A13)

Commit f98ee8a and 0.2.1 played the same route in a window of 1600 × 900, 8 runs of each in turns. [What was measured and how](benchmarks.md#whole-frames-in-021), [all numbers](measurements/frames-0.2.1.txt).

| | f98ee8a | 0.2.1 |
|---|---:|---:|
| Water of a pit knows all of the sea in a new channel, p50 | 61 ms | 18 ms |
| That channel is complete in the picture, p50 / p95 | 83 / 87 ms | 101 / 107 ms |
| Longest frame of the channel, all runs | 22 ms | 31 ms |
| New water is in the picture, p50 / p95 | 57 / 62 ms | 58 / 60 ms |
| Slowest part of the route without loading, whole frame, p99 | 7.3 ms | 7.4 ms |
| While a place loads, whole frame, p50 / p95 | 8.9 / 16.4 ms | 9.0 / 16.5 ms |
| Peak RAM, working set | 893 MB | 900 MB |
| Peak dedicated VRAM | 1,031 MB | 1,031 MB |

**The price of a sea that does not depend on the eye** is at the channel. The sea is there in the frame of the dig and not over the next 12 frames. So the water knows it 43 ms earlier, and the picture is complete 18 ms later. Two frames over 16.7 ms became one that is longer. All else is the same within the spread of the runs.

What this does not show:

- **60 frames per second on a usual PC.** This is one fast computer. Even here new water takes a frame of 50 to 64 ms in both versions, and the channel in 0.2.1 one of 28 to 31 ms.
- **An idle computer.** No other test ran, but the desktop, Chrome and other programs used some of the GPU. One frame of f98ee8a and four of 0.2.1 waited for the screen for 18 to 36 ms, where no water was poured. That is too few to tell the versions apart.
- **Exact GPU times of a frame.** They are upper bounds or means.
- **Other places to run.** macOS, the browser, other sizes of the window, hours of play and saves with thousands of digs were not measured.

An earlier comparison of 14 pairs is contested, because browser tests used the same GPU. It had some long stops of the physics that the 8 pairs did not have in either version. It is kept apart in the file, and no number here is from it.

### All native checks together

One run of everything on the sources of 0.2.1, with Vulkan on the same computer. It is not in a file of its own.

| | Result |
|---|---|
| `blood check` and `blood lint pkg apps` | No error. Lint gives advice only. |
| `blood test pkg apps --release` | 106 of 106 passed, 7 of them on the GPU, none skipped |
| `make survey`, twice | 34 of 34 checks passed each time, and all 43 files are the same |
| `make demo` with a new save | 7 of 7 checks passed, also after the mine was opened again |

Other work used the GPU at that time, so no times were taken from it.

## The principles of the engine

In 0.2 the closed basin broke H4 and H5, because the camera could take its water. Since 0.2.1 they hold there, too.

| Principle | What shows it in this release | Checks |
|---|---|---|
| H1 One rock | A dig changes the bodies, the water and the picture within one step of the game, in this order. | A03, A08, A09, A10 |
| H2 What a thing is | Cover is never a material. A cut shows the rock that is there. | A04, A08, A10 |
| H3 Both ways | Crate and water move each other. Rock only acts on them, because nothing wears it down yet. The sea takes water and gives none back. | A09, A14, A16 |
| H4 Nothing from nowhere | The sea has a fixed height and is the only source and the only sink beside the edge of the pool. Digging removes rock for good. | A06, A08, A14, A16 |
| H5 Detail | No camera and no picture changes the water, the crate or the rock. | A03, A05, A06, A12, A15 |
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
