# Baku

Baku is an agent-first way to drive headless Blender 5.3: one warm Blender daemon per
named session, edited with Psychoscript, which is bpy-style JavaScript (`D` is
`bpy.data`, `C` is `bpy.context`, no Python). The CLI is `ba`; the command is not
called `baku`.

Install (zstd and Blender must be present first):

```sh
sudo apt-get update && sudo apt-get install -y zstd blender
curl -fsSL https://anoma.ly/release/baku/cli/stable/install | sh
```

The binary lands in `~/.local/bin/ba`. A session is addressed with `--session NAME`;
`ba guide` prints the full reference and `ba describe <command>` one command.

## Run the demo

From the repo root:

```sh
bash examples/baku_city/run.sh
```

`run.sh` installs zstd, Blender, ffmpeg and Baku if they are missing, renders the
150-frame 854x480 PNG sequence with `ba script city.js --root .`, and encodes
`out/city.mp4` with ffmpeg (libx264, yuv420p, 24 fps).

The demo is built for sandbox execution and works with `where: sandbox`: the
filmkit sandbox lane queues its brief with `where: sandbox`, and this demo needs
only that kind of sandbox (Blender, a writable runtime dir, no GPU). It renders on
the CPU with Cycles at a few samples, so it does not depend on host hardware.

To run it by hand, give Baku a writable runtime dir and the example as its root:

```sh
export BAKU_RUNTIME_DIR=/tmp/baku
ba --session baku-city script examples/baku_city/city.js \
  --root examples/baku_city --params '{"out_dir":"examples/baku_city/frames"}'
```

No host paths are baked into the demo; `run.sh` uses the checkout it lives in.
