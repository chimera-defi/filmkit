# clay_dax: "Pick His Brain" (34 s, 1080x1350, 4:5)
A clay gag from @thdxr's post (dinner, pick his brain, first principles, "crack his skull open against the corner of a") quoting @trq212's spec / mockup workflow. Spine and rejected spines: `STORY.md`; request: `IDEAS.md`.
Every pixel and every sound is code ($0): `clay.py` (lit clay blobs with thumbprint bump, per-frame boil, numpy deep-dream feedback pass), `scenes.py` (dinner, brain world, end card), `sound.py` (music, hit on the crack, dream warble), `make.py` (render + mux).

    python3 examples/clay_dax/sound.py a.wav
    nice -n 10 python3 examples/clay_dax/make.py --scale 0.4444 --audio a.wav --out draft.mp4     # 480p draft, 15 unique fps shown on twos
    python3 examples/clay_dax/make.py --scale 1.0 --range 0,255 --out p1.mp4   # and 255,510 for two workers; concat, then mux with a.wav
    python3 examples/clay_dax/make.py --scale 0.4 --sheet s.jpg --times 0,5,11.7,16   # stills
