# Measurements

The numbers describe these machines and these paths and are no promise for other devices.

## View update

January 1, 2027. Ryzen 9 9950X, 16 cores with 32 threads, Windows 11, Blood 0.0.30, release mode. `make flight` follows four fixed camera paths at 60 FPS over an Earth-sized planet and times `View.update` on the CPU, then twelve digs. It needs no GPU. The view is 1080 pixels high and each frame builds at most 96 meshes. Each path has 240 frames. "Before" is commit a034dd8 on the same computer. Both versions make the same meshes, to the last bit.

| 32 threads, median of 3 runs | Before | Now | |
|---|---:|---:|---:|
| First load on the ground | 1,092 ms | 78 ms | 14 × |
| First load at 250 m | 873 ms | 68 ms | 13 × |
| First load at 4,000 km | 52 ms | 5 ms | 10 × |
| Walk, 5 m/s, p50 | 0.77 ms | 0.04 ms | 19 × |
| Walk, p99 | 1.19 ms | 0.16 ms | 7 × |
| Fly, 300 m/s at 250 m, p50 | 1.71 ms | 0.23 ms | 7 × |
| Fly, p99 | 2.14 ms | 0.38 ms | 6 × |
| Fall from 4,000 km in 4 s, p50 | 1.91 ms | 0.29 ms | 7 × |
| Fall, p99 | 3.64 ms | 0.71 ms | 5 × |
| Cut the rock of a dig, p50 | 0.48 ms | 0.10 ms | 5 × |
| View after a dig, p50 | 1.19 ms | 0.18 ms | 7 × |

A short frame gains less, because handing the work to 32 threads and the tree of cubes, which has one thread, do not shrink as much. With `BLOOD_THREADS=1` the work itself shows, in a single run:

| One thread | Before | Now | |
|---|---:|---:|---:|
| First load on the ground | 15.8 s | 0.87 s | 18 × |
| First load at 250 m | 12.9 s | 0.80 s | 16 × |
| First load at 4,000 km | 0.85 s | 0.07 s | 12 × |
| Walk, p50 | 1.38 ms | 0.09 ms | 16 × |
| Fly, p50 | 14.1 ms | 1.44 ms | 10 × |
| Fall, p50 | 18.1 ms | 2.49 ms | 7 × |
| Cut the rock of a dig, p50 | 2.99 ms | 0.38 ms | 8 × |
| View after a dig, p50 | 9.37 ms | 0.96 ms | 10 × |

Far cubes gain least. Their noise changes from sample to sample, so neighbours share nothing. At the end of the flight and of the fall 3,234 and 33,608 meshes are still late, far detail that waits for the budget. Drawing and physics are not in these times.

On an Apple M1 Max the version before took 2.5 s for the first load and 1.1, 3.3 and 3.9 ms for the median frame of the three paths, with other programs running. The new one has not been measured there.

## Sea and climate

January 1, 2027. Ryzen 9 9950X and RTX 4080 SUPER, Windows 11, Vulkan, Blood 0.0.30, release mode. "Before" is commit 2c271a7 on the same computer.

| | Before | Now |
|---|---:|---:|
| Sea and climate of a new planet, 32 threads | – | 54 to 60 ms |
| First load on the ground, `make flight`, median of 3 | 92 ms | 93 ms |
| Walk, p50 / p99 | 0.056 / 0.173 ms | 0.043 / 0.157 ms |
| Fly, p50 / p99 | 0.276 / 0.419 ms | 0.237 / 0.395 ms |
| Fall, p50 / p99 | 0.329 / 0.674 ms | 0.291 / 0.658 ms |
| View after a dig, p50 | 0.242 ms | 0.263 ms |
| Tour without water, CPU p50 / p99 / max | 0.5 / 2.1 / 2.8 ms | 1.7 / 2.5 / 2.8 ms |
| Tour with water and digs, CPU p50 / p99 / max | 2.0 / 4.7 / 55 ms | 2.0 / 4.8 / 54 ms |
| Frames later than 20 ms in both parts | 0 and 2 | 0 and 2 |
| Following the sea in a frame, p50 / p99 | – | 0.001 / 0.49 ms |
| Peak memory of the tour | 597 MB | 626 MB |

The median of the dry tour grew because the program now waits for the GPU inside of its own time. The screen shows about 480 pictures per second here, and a picture takes longer. `survey --bench` draws 200 pictures at 1920 × 1080 without a pause and takes the best of five:

| Place | Without sea and climate | With them |
|---|---:|---:|
| Orbit | 0.25 ms | 0.48 ms |
| Bay, 2.6 km high | 0.53 ms | 1.12 ms |
| Shore, 5 m high | 0.59 ms | 1.27 ms |
| Rain forest | 0.53 ms | 1.10 ms |
| Peak | 0.50 ms | 1.03 ms |

A tunnel of 615 m from the sea to a dry shaft is full after 13 ms on all threads, with the caves around it, 33,600 m³. In the game that is spread over frames, 48 bricks in each. A tour that digs at the shore has the same late frames as one on dry land, and the sea takes 0.5 ms of a frame at p99.

At the sea, poured water costs about 0.1 ms more in a tick, 0.33 and 0.43 ms with 102,626 drops. That is the kernel that takes drops into the sea. To tell it where the sea is takes 0.3 ms after a dig and 0.7 to 0.9 ms after new water. Elsewhere it does not run.

So a picture costs about twice as much GPU time as before, the same on every planet. On this card that is far from the 16.7 ms of 60 frames per second. A GPU with a tenth of its speed would need 13 ms at this size, without the poured water. No slower computer has been measured, and neither has an Apple one.

`explore --rounds 6` goes to eleven places all over the planet, 66 visits. All detail of a place is there after 0.26 to 0.29 s in the median of each round and 0.38 s at most, in the last round as in the first. The memory holds 560 tiles of the sea and about 15,000 cubes at the end of one round and of six.

In headless Chrome 159 at 1584 × 749, two runs of each: the first picture comes 2.5 s after the click and not 1.9 s, of which sea and climate are 0.35 s. The tour had no frame later than 20 ms without water and 13 with water, as before.

## Whole frames in 0.2.1

January 2, 2027. Ryzen 9 9950X, 64 GB, RTX 4080 SUPER, Windows 11, Vulkan, Blood 0.0.30, release mode. The window is 1600 × 900 on a 165 Hz screen, with the only quality that the game has. "Before" is commit f98ee8a, "now" the working tree of 0.2.1, both with the same code for measuring. 8 runs of each took turns. All numbers are in [this file](measurements/frames-0.2.1.txt).

No other test or compiler ran, but the computer was not idle. Other programs took 4 to 7 % of the CPU in each run. Of the GPU the desktop took 9 % in the mean, which includes showing this window, a browser and another app 5 % each, and a third one 1 %.

`explore NEW_DIR --bench FILE` plays a fixed route of 40 legs in the real window loop: rest, walk, climb, a descent from 4,000 km to the beach of the bay, the shore, 24 single digs and a burst, a pool with 12 digs under water and a burst, a pit on the beach, a channel from it to the sea, then all eleven places of the planet twice, and back to the channel. Each frame moves the game by 1/60 s, so it has the work of a game at 60 pictures per second, whatever the screen does.

| Whole frame, ms: p50 / p95 / p99 / worst of all runs | Before | Now |
|---|---:|---:|
| Walk | 1.9 / 2.6 / 3.0 / 5 | 1.9 / 2.6 / 3.1 / 27 |
| Descent from 4,000 km | 2.0 / 2.8 / 3.2 / 4 | 2.0 / 2.7 / 3.0 / 4 |
| Shore | 2.0 / 2.5 / 2.9 / 5 | 2.0 / 2.5 / 3.0 / 29 |
| Single digs, dry | 1.6 / 2.4 / 2.7 / 16 | 1.6 / 2.4 / 2.6 / 4 |
| Single digs under water | 2.0 / 5.6 / 6.5 / 14 | 2.0 / 5.5 / 6.3 / 10 |
| Digs without a pause under water | 2.0 / 7.0 / 7.3 / 10 | 2.0 / 7.1 / 7.4 / 9 |
| Channel to the sea | 2.0 / 2.6 / 4.7 / 22 | 2.0 / 3.5 / 5.1 / 31 |
| Eleven places, first visit | 1.9 / 3.3 / 3.7 / 5 | 1.9 / 3.3 / 3.8 / 6 |
| Eleven places, second visit | 1.9 / 3.4 / 3.9 / 5 | 1.9 / 3.2 / 3.8 / 6 |
| At the channel, before the eleven places | 2.0 / 2.5 / 2.8 / 5 | 2.0 / 2.5 / 2.7 / 5 |
| At the channel, after them | 2.0 / 2.6 / 3.0 / 12 | 2.0 / 2.5 / 3.0 / 4 |

The median only says that this screen takes a picture every 2 ms. The work is smaller: in the median the main thread needs 0.3 to 1.6 ms, and the GPU runs for 0.9 to 2.2 ms in a frame.

| From an order until | Before | Now |
|---|---:|---:|
| a single dig is saved, and the contacts know it, p50 / p95 | 0.8 / 5.1 ms | 0.8 / 1.4 ms |
| its picture is given to the screen | 1.8 / 20 ms | 1.7 / 19 ms |
| a dig under water is saved, and the contacts know it | 4.7 / 6.9 ms | 4.6 / 6.8 ms |
| its picture is given to the screen | 5.8 / 8.1 ms | 5.6 / 8.1 ms |
| new water is there and in the picture | 57 / 62 ms | 58 / 60 ms |
| the channel is saved, and the contacts know it | 17 / 17 ms | 18 / 19 ms |
| the sea has filled the channel, and the water of the pit knows, p50 | 61 ms | 18 ms |
| the channel is complete in the picture, p50 / p95 | 83 / 87 ms | 101 / 107 ms |

| Start and memory, median | Before | Now |
|---|---:|---:|
| First picture of a new world, which already flies | 705 ms | 714 ms |
| Whole picture of a new world, from then on one can dig | 971 ms | 987 ms |
| The same for the saved world with 69 digs | 1,019 ms | 1,029 ms |
| The same when the driver has no compiled shaders | 1,837 ms | 1,844 ms |
| All detail of a place, first and second visit, p50 | 329 and 328 ms | 330 and 330 ms |
| All detail back at the channel, p50 | 463 ms | 466 ms |
| Peak RAM of the route, working set | 893 MB | 900 MB |
| Peak RAM of the route, commit | 2,088 MB | 2,095 MB |
| Peak dedicated VRAM of the route | 1,031 MB | 1,031 MB |
| RAM at the channel, before and after the eleven places | 805 and 850 MB | 811 and 845 MB |

What changed, and why:

- **The channel.** The sea now comes to the water of the pit in the frame of the dig and no longer over the next 12 frames. So that frame got longer, 21 to 29 ms in the median, and a second stop of 18 ms some frames later is gone. All new surface then has the sea at once, which adds about 2 to 3.5 ms to each of the next nine frames. That is the price of a sea that does not depend on the eye. It was the same in every run.
- **Everything else** is the same within the spread of the runs.

**Slow frames.** With water, but without digs or new water, no step of the physics took more than 8 ms, in 11,760 frames of each version. Apart from new water and the channel, one frame of the old version and four of the new one took more than 16.7 ms, 18 and 27 to 36 ms. All five waited for the screen, and the game took at most 1.6 ms of each. They came at rest, on the walk and at the shore, where no water is and the game does the same as before. Five frames are too few to tell the versions apart.

**An earlier, contested comparison.** 14 pairs of the same programs ran shortly before, while WebGPU tests used the same GPU. In the first 7 pairs seven frames of the new version stood still for 20 to 59 ms in the physics, and none of the old one for more than 13 ms. The next 7 pairs had none in the new version, and the 8 pairs above have none in either. Both versions wait at that point for an answer of the GPU, so other work on the GPU fits as the reason, but nobody showed it directly. The medians and the change at the channel were much the same as above. Those numbers are in the second part of the file and in no table here.

**60 frames per second.** On this computer 99 of 100 frames of each leg take less than half of the 16.7 ms. Frames above it that come in every run: each new water, 50 to 64 ms in both versions, and the channel. In a place that still loads, a frame takes 9 ms in the median and 16 ms at p95, because the game then builds as much as it can. One fast computer says nothing about a usual one, so that part of A13 stays open.

What the numbers are:

- **Whole frame** is the real time from one turn of the loop to the next, with the wait for the screen. Nobody measured when light leaves the screen.
- **CPU** is the main thread without the time to get and to present a picture. Before this, the tour counted the wait in `present` as CPU time, so do not compare with the tables above.
- **GPU** is known in two ways, and neither is exact for one frame. Windows counts how long the GPU ran for the program, which gives the mean of a leg. Times written by the GPU give a distribution, but from the end of the physics to the end of the picture, with the gap until the CPU hands the picture over. That is an upper bound.
- **The picture without a pause** is a proxy, 200 pictures of one view in a row: 1.0 ms at the shore, 0.96 ms at the pool and 0.84 to 0.88 ms at the channel in both versions.
- **Contacts know it** means that the colliders are changed and the field of the water is on its way to the GPU, before the next tick. **Given to the screen** is the return of `present`. When the GPU was done is seen at the next frame, in the median 2 ms later, and 6 to 7 ms after new water.
- **Cold** is a copy of the program with a new name, because the driver keeps its shaders by name. The files of Windows were in memory. A start after a restart of the computer was not measured.
- **Measuring** costs about 0.15 ms of CPU time and 0.1 to 0.3 ms of GPU time in a frame, from two runs with and without the times of the GPU. Both versions have it.

Both versions did the same: 69 digs, 35,055 samples with sea, and the same number of cubes at the end of the route. The digs and the sea were the same after opening the save again. Not measured: other computers, macOS, the browser, other sizes of the window, hours of play, and saves with thousands of digs.

## The window

Apple M1 Max, Metal, before the faster view. The tour of `explore` flies without hands for 20 s at 1600 × 900, then pours water and digs under it. CPU time per frame, 1,201 frames, best of three complete runs:

| Part | p50 | p99 |
|---|---:|---:|
| Flight and return, no water | 5.2 ms | 24.9 ms |
| Water and digs, the eye stands still | 2.1 ms | 26.7 ms |

Other programs put a load of 50 to 107 on the computer, so read these as upper limits. To pour water stops the picture for about 0.2 s. The fluid shaders add most of a second to the loading.

## In a browser

The [live page](design.md#in-a-browser) in headless Chrome 159 on a Ryzen 9 9950X and an RTX 4080 SUPER, Windows 11, 1584 × 749. The same tour as above, median of three runs. The native column is one run on this computer with Vulkan at 1600 × 900. Before and now as above.

| Tour | Chrome, before | Chrome, now | Native, before | Native, now |
|---|---:|---:|---:|---:|
| View in a frame, no water, p50 | 3.2 ms | 0.3 ms | 1.0 ms | 0.1 ms |
| View in a frame, no water, p99 | 5.8 ms | 2.8 ms | 4.5 ms | 0.9 ms |
| Frames later than 20 ms, no water | 0 of 770 | 0 of 770 | 0 of 770 | 0 of 770 |
| Frames later than 20 ms, water and digs | 17 of 431 | 13 of 431 | 2 of 431 | 2 of 431 |
| Longest stop, when water is poured | 1.2 s | 0.7 s | 0.07 s | 0.05 s |
| Drops in the water at the end | 49,123 | 49,123 | 49,123 | 49,123 |

The five pictures of the native tour without water are the same files as before, in every run. With bcompute 0.2.1, which rounds float operations on Vulkan differently, at most 2,039 of the 1,440,000 pixels of each differ, by one step of 255. The five with water can differ by some bytes between two runs of one program. The whole surface around the start was there 2.1 s after the click, with 12 workers and the module from a local server. The first meshes came after 1.6 s, when the GPU was ready. Before it was 3.2 s. To pour water still makes the contact field in one thread, so the picture stops for most of a second, and a dig under water for about 40 ms. Firefox, Safari and other GPUs have not been tested.

## The mine

Apple M1 Max, before the faster view. `make demo` digs a mine, floods it, saves, and opens it again. It checks each step and stops at the first wrong one. The numbers are from a [single run](measurements/mine.txt) with a load of about 50 from other programs. An earlier run took 5 and 10 ms for the dig.

| Step | Time |
|---|---:|
| Save a dig and cut the rock | 6 ms |
| Colliders and water field of that dig, with the upload | 14 ms |
| Open the saved world | 10 ms |
| Open bodies and water on the ground | 425 ms |

All 107,229 water particles went from the basin to the gallery and none was in the rock. The check counts a particle as in the rock from one fluid cell, 15 cm, below the surface.

## Reproduce

```sh
make flight
make demo
./build/survey --bench
./build/explore out/tour-save --tour out/tour
./build/explore out/rounds-save --rounds 6
```

The comparison of whole frames needs Windows and Python, and two programs that were built with the same `apps/explore/main.blood` and `bench.blood`. A window opens for about 25 s in each run. Do not touch it, and let nothing else work. Each run makes its own save in `OUT`.

```sh
python tools/bench.py run out/frames before=OLD/explore.exe after=build/explore.exe --runs 8
python tools/bench.py report out/frames
```

The tour needs a display and a new save directory. It writes ten pictures and prints its timing.
