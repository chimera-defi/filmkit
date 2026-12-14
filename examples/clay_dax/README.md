# clay_dax: "Pick His Brain" (34 s, 1080x1350, 4:5)
A clay gag from @thdxr's post (dinner, pick his brain, first principles, "crack his skull open against the corner of a") quoting @trq212's spec / mockup workflow. Spine and rejected spines: `STORY.md`; request: `IDEAS.md`.
Every pixel and every sound is code ($0): `clay.py` (lit clay blobs with thumbprint bump, per-frame boil, numpy deep-dream feedback pass), `scenes.py` (dinner, brain world, end card), `sound.py` (music, hit on the crack, dream warble), `make.py` (render + mux).

Install Inter Black and Bold with `sudo apt install fonts-inter`, or set `FILMKIT_FONT_DIR` to the directory containing `Inter-Black.otf` and `Inter-Bold.otf`.

From the repository root, generate the soundtrack once for both builds.

    nice -n 10 python3 examples/clay_dax/sound.py a.wav music_stem.wav

For a 480x600 draft (15 unique fps shown on twos) or a contact sheet, run

    nice -n 10 python3 examples/clay_dax/make.py --scale 0.4445 --audio a.wav --out draft.mp4
    nice -n 10 python3 examples/clay_dax/make.py --scale 0.4 --sheet s.jpg --times 0,5,11.7,16

For the 1080x1350 film, render both frame ranges, concatenate them in order and mux the soundtrack.

    nice -n 10 python3 examples/clay_dax/make.py --scale 1.0 --range 0,255 --out p1.mp4
    nice -n 10 python3 examples/clay_dax/make.py --scale 1.0 --range 255,510 --out p2.mp4
    printf "file 'p1.mp4'\nfile 'p2.mp4'\n" > parts.txt
    nice -n 10 ffmpeg -f concat -i parts.txt -c:v copy joined.mp4
    nice -n 10 python3 examples/clay_dax/make.py --mux joined.mp4 --audio a.wav --out film.mp4

Both builds use the same measured gain and sample-peak limiter at 48 kHz stereo.
Check the decoded hit against the dinner music and verify that the music stem goes silent during the hit.

    python3 examples/clay_dax/check_audio.py film.mp4 music_stem.wav
