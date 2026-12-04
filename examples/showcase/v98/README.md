# Lantern Thief v98: the lantern floats away (68.5 s, 4:5, 17 MB)

v97 with one beat redone: the last live-action shot (53.96-56.96 s). The lantern was a small, hard-to-read object on the
water; the new take is a large paper lantern, ribs and candle visible, that the girl lets go of and watches drift off while
the fox sits beside her. Everything else, and all audio, is unchanged from `../v97/`.

- Keyframe: gpt-image-2 (about $0.01), from the film's live-action look reference and an earlier frame of the same shore.
- Motion: one 5 s kling-v3 take from that keyframe (about $0.34); 3 s of it is used.
- `shots/W/gen_W.py` makes both; `code/splice_v98.sh` swaps the take into the v97 file.
