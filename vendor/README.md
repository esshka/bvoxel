# Dependencies

[bphysics](https://github.com/esshka/bphysics) is a Git submodule at v0.1.0. It brings bbox3d, and inside of it
[bcompute](https://github.com/esshka/bcompute) at v0.1.0 with [bgpu and bnaga](https://github.com/esshka/bcompute/blob/v0.1.0/vendor/README.md).
After a clone without `--recurse-submodules`, run `git submodule update --init --recursive`.

[workspace.blood](../workspace.blood) names each package that it takes from there. Four come from this
directory instead. They are copies of v0.1.0 with local additions for rock that changes under running water.

| Package | Copy of | Additions |
|---|---|---|
| mpm | `bphysics/vendor/bcompute/pkg/mpm` | `live.blood`: `Field.live` and `Field.update`, a contact field with a fixed slot for every brick. The kernels and the page format are unchanged |
| mpm-gpu | `bphysics/vendor/bcompute/pkg/mpm-gpu` | `solver.blood` keeps the sample buffer and adds `Solver.patch_field`. `live_tests.blood` and its `test_caps` |
| bphysics-gpu | `bphysics/pkg/bphysics-gpu` | `system.blood`: `System.patch_terrain`, `System.restart` and the option `drain` of `Options`, with its kernel in `drain.blood` |
| bgpu-window | `bphysics/vendor/bcompute/vendor/bgpu-window` | `web.blood` and `mouse.blood` hold the mouse in a browser, which is pointer lock there |

`diff -r vendor/mpm vendor/bphysics/vendor/bcompute/pkg/mpm` shows the additions of a package. Once a release of
bcompute or bphysics has them, delete the copy and name the original in `workspace.blood`.

[site/live/web.js](../site/live/web.js) is `bgpu-window/web.js` plus pointer lock, fingers, and keys of other
alphabets. [site/live/bgpu.js](../site/live/bgpu.js) is `bgpu-hal/web/bgpu.js`, unchanged.

## Update

Here to v0.1.1. Stage the submodule before the second command, which goes back to the staged commit.

```sh
git -C vendor/bphysics fetch --tags && git -C vendor/bphysics checkout v0.1.1 && git add vendor/bphysics
git submodule update --init --recursive
```

Then bring the four copies to the same version, and run `make check`, `make test` and `make web`.
