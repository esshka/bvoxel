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
./build/explore --tour out/tour out/tour-save
```

The tour needs a display and a new save directory. It writes ten pictures and prints its timing.
