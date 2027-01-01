# Playing and debugging from a program

`apps/agent` is the game without a window, for an assistant such as Claude Code. It speaks the [Model Context Protocol](https://modelcontextprotocol.io) and keeps one world open between the calls.

```sh
make agent        # or: blood build --release agent.main -o build/agent    (agent.exe on Windows)
```

[.mcp.json](../.mcp.json) tells Claude Code about it. Start Claude Code in the repository and allow the server `bvoxel`. It needs Node for `tools/agent.mjs` and a GPU.

| Tool | |
|---|---|
| `look` | Moves the camera and draws. To a place, a coordinate, a pixel of the last picture, or the camera of a photo. With a lens, a cut through the rock or a lamp |
| `play` | Lets seconds pass with keys held, as a person plays. Ends with a picture or a strip of them, and the time of the steps |
| `dig` · `pour` | A ball, a shaft or a tunnel at once · water with a crate |
| `probe` | All numbers of a point: rock, sea, flood, climate, the cube that draws it |
| `slice` | A section through the ground as text, or a level map |
| `rewind` | Takes digs back, or gives a state a name |
| `world` | A fresh copy of a save, a new planet, or saves this world for the person |
| `verify` | Whether the files, the meshes, the flood and the water agree |

- **It is the same game.** `explore` and `agent` run the same [`Game`](../apps/explore/game.blood), with the same steps of 1/60 s.
- **Time stands still** between the calls, so nothing changes while somebody thinks.
- **Your saves are safe.** It plays in copies in `out/agent`, and never writes over a directory that exists. It tells when the save that it copied has changed.
- **New code, same place.** After a build the next call runs the new program, in the same world with the same camera. `look {"keep": "before"}`, change a shader, build, `look {"compare": "before"}` shows what changed.
- **A crash costs one call.** The answer has the trace, and the next call starts the program again with all digs.

## From a photo to a bug

Press P in the game where something looks wrong, and say so. `world {"save": "saves/living"}` copies the world as it is now, and `look {"photo": "last"}` stands where you stood. Then `slice` and `probe` show what is there.

One program can use `out/agent` at a time.
