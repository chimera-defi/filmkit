# Whale film v3 re-render

Scene: `examples/whale_cloud` at film-kit main `c6eb430` (unchanged through `686a722`).
The film is the same scene as the live page: `index.html` + `scene.js` (`?film=1` switches to the
film clock and installs `window.drawAt(t, 'jpeg'|'png')` and `window.report()`), `clouds.js`
(volumetric cloud sea + bank + silver lining), `whale.js` (procedural humpback), `render.js`
(serves the scene, drives headless Chromium via Playwright, writes frames with `drawAt`, encodes
with ffmpeg). `render.js` film mode is hard-wired to 14 s at 24 fps (336 frames); `audio.py` writes
the 18 s soundtrack (14 s film + 4 s end card). `render.js` defaults to 1920x1080, 24 fps, spp 8,
2 workers, nice 10, 90-min timeout; `--dir` caches validated frames by sha256 so a stopped render
resumes.

How `whale-above-the-clouds.mp4` (v2, PR #38) was built: 14 s body rendered from the scene with
`render.js`, a 4 s ffmpeg `drawtext` end card, `audio.py` soundtrack, then concat + AAC mux at
1920x1080 24 fps (480p draft from the same flow).

Every render below is run ONE at a time with `nice -n 10`. `PW` points at the installed Playwright
(SwiftShader software WebGL is slow; no GPU on this host).

```bash
cd /home/agents/.sessions/launcher-ledger/swarm/work/whale-film-v3-rerender
export PW=/home/agents/workspace/Etc-mono-repo/node_modules/playwright
OUT=/home/agents/.sessions/launcher-ledger/whale_v3_1214/film_v3
mkdir -p "$OUT"

# 1. Fast look loop: 3 stills at 960x540, spp 4 (breach, apex/turn, night aurora). View them first.
nice -n 10 node examples/whale_cloud/render.js --stills 3.5,7.2,12 \
  --dir "$OUT/stills_960" --w 960 --h 540 --spp 4

# 2. Full 14 s body (336 frames), one render job at a time, nice 10, resumable frame cache.
#    Executed at 960x540 --spp 2 with 8 workers to fit the 30-min run cap on loaded SwiftShader
#    (1080p option on an unloaded host: --w 1920 --h 1080 --spp 4 --workers 1 --dir "$OUT/frames_1080";
#     720p spp 4 was too slow for the 30-min window here).
nice -n 10 node examples/whale_cloud/render.js "$OUT/final_body_540.mp4" \
  --w 960 --h 540 --spp 2 --workers 8 --nice 10 --timeout-min 16 --dir "$OUT/frames_540"

# 3. Sound in code: 18 s (film 14 s + endcard 4 s).
python3 examples/whale_cloud/audio.py "$OUT/audio.wav" \
  --breach 0.65 --apex 5.35 --hit 10.07 --dur 18

# 4. 4 s end card at 960x540 24 fps (same drawtext card as v2, scaled 1/2).
F=/usr/share/fonts/opentype/inter
ffmpeg -y -loglevel error -f lavfi -i color=c=0x08080a:s=960x540:d=4:r=24 \
  -vf "drawtext=fontfile=$F/Inter-Bold.otf:text='Whale Cloud':fontcolor=0xff5a1f:fontsize=55:x=80:y=115,drawtext=fontfile=$F/Inter-Regular.otf:text='Directed by Iris\: Claude Sonnet 5.5':fontcolor=0xf4f1ea:fontsize=25:x=80:y=200,drawtext=fontfile=$F/Inter-Regular.otf:text='Scene and sound code\: Claude Sonnet 5.5':fontcolor=0xf4f1ea:fontsize=25:x=80:y=235,drawtext=fontfile=$F/Inter-Regular.otf:text='Film review\: GPT-6.3 Astra':fontcolor=0xf4f1ea:fontsize=25:x=80:y=270,drawtext=fontfile=$F/Inter-Bold.otf:text='Chimeric Labs':fontcolor=0xff5a1f:fontsize=24:x=80:y=350,drawtext=fontfile=$F/Inter-Bold.otf:text='chimericlabs.xyz':fontcolor=0xf4f1ea:fontsize=45:x=80:y=385,drawtext=fontfile=$F/Inter-Bold.otf:text='github.com/chimera-defi/filmkit':fontcolor=0xf4f1ea:fontsize=30:x=80:y=445,fade=t=in:st=0:d=0.5" \
  -c:v libx264 -pix_fmt yuv420p "$OUT/endcard_540.mp4"

# 5. Concat body + end card and mux audio (960x540, 24 fps, 18 s, AAC 48k stereo 192k).
printf "file %s/final_body_540.mp4\nfile %s/endcard_540.mp4\n" "$OUT" "$OUT" > "$OUT/l.txt"
ffmpeg -y -loglevel error -f concat -safe 0 -i "$OUT/l.txt" -i "$OUT/audio.wav" \
  -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -ar 48000 -b:a 192k \
  -shortest -movflags +faststart "$OUT/whale_film_v3.mp4"

# 6. Verify: ffprobe + checks + 3-frame contact sheet.
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate,sample_rate,channels \
  -of default=nw=1 "$OUT/whale_film_v3.mp4"
PYTHONPATH=. python3 -m filmkit.check "$OUT/whale_film_v3.mp4"
PYTHONPATH=. python3 -m filmkit scan "$OUT/whale_film_v3.mp4"
ffmpeg -y -loglevel error -i "$OUT/whale_film_v3.mp4" \
  -vf "select='eq(n,84)+eq(n,173)+eq(n,288)',scale=640:-1,tile=3x1" -frames:v 1 "$OUT/contact_sheet.jpg"
```

Notes:
- Do not edit `examples/whale_cloud` sources; this task only re-renders the v3 scene as merged.
- 480p draft (v2 used this to check cut/light before the long render):
  `nice -n 10 node examples/whale_cloud/render.js "$OUT/draft_480.mp4" --w 854 --h 480 --spp 4 --workers 1 --dir "$OUT/frames_480"`.
- Outputs go under `/home/agents/.sessions/launcher-ledger/whale_v3_1214/film_v3/` only (no mp4/frames in git).
- `render.js` spawns its own Chromium per run and closes it; kill only your own render/Chrome PIDs if interrupted.
