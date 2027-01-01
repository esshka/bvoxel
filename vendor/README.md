# Dependencies

[bphysics](https://github.com/esshka/bphysics) is a Git submodule at v0.2.0. It brings bbox3d, and inside of it
[bcompute](https://github.com/esshka/bcompute) at v0.2.0 with [bgpu and bnaga](https://github.com/esshka/bcompute/blob/v0.2.0/vendor/README.md).
Nothing here is changed for bvoxel. After a clone without `--recurse-submodules`, run
`git submodule update --init --recursive`.

[site/live/web.js](../site/live/web.js) is `bgpu-window/web.js` of that bcompute, and
[site/live/bgpu.js](../site/live/bgpu.js) is `bgpu-hal/web/bgpu.js` of the same bgpu revision, both unchanged.

## Update

Change bcompute and bphysics in their own repositories and release them first. Then move the submodule, here to
v0.2.1. Stage it before the second command, which goes back to the staged commit.

```sh
git -C vendor/bphysics fetch --tags && git -C vendor/bphysics checkout v0.2.1 && git add vendor/bphysics
git submodule update --init --recursive
```

Copy `web.js` again, because a module only starts with the one that it was built with. Then run `make check`,
`make test` and `make web`.
