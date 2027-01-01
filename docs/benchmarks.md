# Measurements

January 1, 2027. Apple M1 Max, Metal, Blood 0.0.30, release mode. Other programs were running. The numbers describe this machine and these paths and are no promise for other devices.

## View update

`make flight` follows four fixed camera paths at 60 FPS over an Earth-sized planet and times `View.update` on the CPU. It needs no GPU. The view is 1080 pixels high and each frame builds at most 96 meshes. Each path has 240 frames.

| Path | p50 | p99 | Worst of 3 runs | Meshes still late at the end |
|---|---:|---:|---:|---:|
| Stand on the ground | 0.0 ms | 0.0 ms | 0.0 ms | 0 |
| Walk, 5 m/s | 1.1 ms | 2.7 ms | 7.2 ms | 0 |
| Fly, 300 m/s at 250 m | 3.3 ms | 5.1 ms | 12.3 ms | 3,646 |
| Fall from 4,000 km in 4 s | 3.9 ms | 5.8 ms | 15.1 ms | 42,598 |

The first load on the ground builds 67,687 meshes in 2.5 s. Late meshes are far detail that waits for the budget. Drawing and physics are not in these times.

## The window

The tour of `explore` flies without hands for 20 s at 1600 × 900, then pours water and digs under it. CPU time per frame, 1,201 frames, best of three complete runs:

| Part | p50 | p99 |
|---|---:|---:|
| Flight and return, no water | 5.2 ms | 24.9 ms |
| Water and digs, the eye stands still | 2.1 ms | 26.7 ms |

Other programs put a load of 50 to 107 on the computer, so read these as upper limits. To pour water stops the picture for about 0.2 s. The fluid shaders add most of a second to the loading.

## The mine

`make demo` digs a mine, floods it, saves, and opens it again. It checks each step and stops at the first wrong one. The numbers are from a [single run](measurements/mine.txt) with a load of about 50 from other programs. An earlier run took 5 and 10 ms for the dig.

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
