"""Synthetic tests for review/pops, continuity, cues (ffmpeg + numpy, temp dir)."""
import contextlib, io, json, os, subprocess, tempfile, unittest, pathlib, warnings, wave
from unittest import mock
import numpy as np
from filmkit.gen import gen
from filmkit.review import blind, camcheck, continuity, cues, pops

def write_video(path, frames, fps=30):
    h, w = frames[0].shape[:2]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r",
        str(fps), "-i", "-",
                    "-c:v", "libx264", "-crf", "5", "-pix_fmt", "yuv444p", str(path)],
                   input=np.stack(frames).tobytes(), check=True)

def moving(n, color, jump=None, w=192, h=108):
    out = []
    for i in range(n):
        f = np.zeros((h, w, 3), np.uint8); f[:] = color
        x = 2 * i + (60 if jump == i else 0); f[40:70, x:x + 20] = 255
        out.append(f)
    return out

def solid(n, color, w=192, h=108):
    f = np.empty((h, w, 3), np.uint8); f[:] = color
    return [f.copy() for _ in range(n)]

class Tools(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp())

    def tl(self, shots, **kw):
        p = self.d / "t.json"; p.write_text(json.dumps(dict(fps=30, w=1920, h=1080, shots=shots, **kw))); return str(p)

    def test_pop_flagged(self):
        write_video(self.d / "a.mp4", moving(60, (40, 40, 40), jump=30))
        t = self.tl([dict(id="s", start=0, end=2, **{"in": {"type": "cut"}})])
        r = pops.analyse(str(self.d / "a.mp4"), t)
        self.assertTrue(any(abs(f["frame"] - 30) <= 1 for f in r["flags"]), r["flags"])
        write_video(self.d / "b.mp4", moving(60, (40, 40, 40)))
        self.assertEqual(pops.analyse(str(self.d / "b.mp4"), t)["flags"], [])

    def test_continuity_allow(self):
        write_video(self.d / "c.mp4", moving(30, (40, 40, 40)) + moving(30, (200, 120, 40)))
        t = self.tl([dict(id="one", start=0, end=1, **{"in": {"type": "cut"}}), dict(id="two", start=1, end=2,
            **{"in": {"type": "cut"}})])
        j = self.d / "o.json"
        continuity.main([str(self.d / "c.mp4"), "--timeline", t, "--json", str(j)])
        self.assertTrue(json.loads(j.read_text())[1]["flags"])
        continuity.main([str(self.d / "c.mp4"), "--timeline", t, "--allow", "two", "--json", str(j)])
        self.assertEqual(json.loads(j.read_text())[1]["flags"], [])

    def test_continuity_calibrated_thresholds(self):
        # Moderate same-lighting cut (cool sky -> sunlit warm meadow: dluma/dblack/dwhite ~0.11, db ~21-22, which
        # previously tripped the old 0.10/20 limits) must NOT trip, while genuine luma/black/color-cast jumps still flag.
        v = self.d / "cal.mp4"
        frames = (
            solid(30, (115, 148, 162))    # s1: cool noon cyan
            + solid(30, (158, 174, 150))  # s2: warm sunlit path (same-lighting shift within calibrated LIM)
            + solid(30, (25, 28, 32))     # s3: crushed dark black/luma jump (must flag luma, black, white)
            + solid(30, (210, 80, 130))   # s4: harsh magenta cast jump (must flag a, luma, sat, black, white)
        )
        write_video(v, frames)
        t = self.tl([
            dict(id="s1", start=0, end=1, **{"in": {"type": "cut"}}),
            dict(id="s2", start=1, end=2, **{"in": {"type": "cut"}}),
            dict(id="s3", start=2, end=3, **{"in": {"type": "cut"}}),
            dict(id="s4", start=3, end=4, **{"in": {"type": "cut"}}),
        ])
        j = self.d / "cal.json"
        continuity.main([str(v), "--timeline", t, "--json", str(j)])
        rows = json.loads(j.read_text())
        self.assertEqual(rows[1]["flags"], [], rows[1])
        self.assertTrue({"luma", "black", "white"}.issubset(set(rows[2]["flags"])), rows[2])
        self.assertTrue({"luma", "a", "black", "white"}.issubset(set(rows[3]["flags"])), rows[3])

    def test_continuity_crops_validated(self):
        v = self.d / "cv.mp4"
        write_video(v, solid(30, (100, 110, 120)))
        t = self.tl([dict(id="a", start=0, end=1, **{"in": {"type": "cut"}})])
        sh = self.d / "sheet.jpg"
        for bad in ({"c": [[0.2, 0, 0, 100, 0]]}, {"c": [[0.2, 0, 0, 4000, 400]]}, {"c": []}, []):
            p = self.d / "crops.json"; p.write_text(json.dumps(bad))
            err = io.StringIO()
            with self.subTest(bad=bad), contextlib.redirect_stderr(err):
                self.assertEqual(continuity.main([str(v), "--timeline", t, "--crops", str(p), "--sheet", str(sh)]), 2)
            self.assertNotIn("Traceback", err.getvalue())
            self.assertFalse(sh.exists())

    def test_frames_at_matches_sample(self):
        # batched frame sampling must match sample() exactly, including a negative seek (first frame)
        v = self.d / "fa.mp4"
        write_video(v, moving(30, (40, 80, 120)))
        times = [-0.2, 0.0, 0.2, 0.5, 0.95]
        got = continuity.frames_at(str(v), times)
        for t, g in zip(times, got):
            ref = continuity.sample(str(v), t)
            self.assertIsNotNone(ref)
            self.assertTrue(np.array_equal(ref, g), t)
        many = continuity.seg_stats_many(str(v), [(0.0, 1.0), (0.0, 1.0, 6, 0.25, 0.1, 0.1)])
        self.assertEqual(many[0], many[1])

    def test_continuity_skips_fade_dissolve_and_end_fade_tails(self):
        # Painted watercolour-like bright palette: 0.6s fade-in, 0.6s dissolve-in from dark, 0.8s end_fade
        h, w, fps = 108, 192, 30
        base = np.zeros((h, w, 3), np.float32)
        base[:h // 2] = [175, 212, 232]
        base[h // 2:] = [140, 178, 128]
        dark = np.clip(base * 0.25, 0, 255)
        frames = []
        for i in range(120):   # s1 (0-4s): 0.6s fade-in from black
            a = min(1.0, (i / fps) / 0.6)
            frames.append(np.clip(base * a, 0, 255).astype(np.uint8))
        for i in range(120):   # s2 (4-8s): steady bright frame after hard cut
            frames.append(base.astype(np.uint8))
        for i in range(120):   # s3 (8-12s): 0.6s dissolve-in from dark into bright, then 0.8s end_fade
            t = i / fps
            m = min(1.0, t / 0.6)
            fr = dark * (1.0 - m) + base * m
            ef = max(0.0, (t - 3.2) / 0.8)
            frames.append(np.clip(fr * (1.0 - ef), 0, 255).astype(np.uint8))
        v = self.d / "fade_dissolve.mp4"
        write_video(v, frames, fps=fps)
        # Fixed 0.25s margin falsely flags black-point jump on s1 -> s2
        s1_raw = continuity.seg_stats(str(v), 0.0, 4.0)
        s2_raw = continuity.seg_stats(str(v), 4.0, 8.0)
        self.assertGreater(abs(s2_raw["black"] - s1_raw["black"]), continuity.LIM["black"])
        # With timeline transition/end_fade margins, no false flags are raised
        t = self.tl(
            [
                {"id": "s1", "start": 0.0, "end": 4.0, "in": {"type": "fade", "dur": 0.6}},
                {"id": "s2", "start": 4.0, "end": 8.0, "in": {"type": "cut"}},
                {"id": "s3", "start": 8.0, "end": 12.0, "in": {"type": "dissolve", "dur": 0.6}},
            ],
            duration=12.0,
            end_fade={"start": 11.2, "dur": 0.8},
        )
        j = self.d / "fade_out.json"
        continuity.main([str(v), "--timeline", t, "--json", str(j)])
        rows = json.loads(j.read_text())
        self.assertEqual([r["flags"] for r in rows], [[], [], []])

    def test_short_shot_with_fade_margin_is_not_sampled_in_the_fade(self):
        h, w, fps = 108, 192, 30
        base = np.empty((h, w, 3), np.float32); base[:] = [175, 212, 232]
        frames = []
        for i in range(24):   # 0.8 s shot: 0.6 s fade in from black
            frames.append(np.clip(base * min(1.0, (i / fps) / 0.6), 0, 255).astype(np.uint8))
        frames += [base.astype(np.uint8)] * 30
        v = self.d / "short_fade.mp4"; write_video(v, frames, fps=fps)
        t = self.tl([{"id": "s1", "start": 0, "end": 0.8, "in": {"type": "fade", "dur": 0.6}},
                     {"id": "s2", "start": 0.8, "end": 1.8, "in": {"type": "cut"}}], duration=1.8)
        j = self.d / "short_fade.json"
        self.assertEqual(continuity.main([str(v), "--timeline", t, "--json", str(j)]), 0)
        self.assertEqual([r["flags"] for r in json.loads(j.read_text())], [[], []])

    def test_short_shot_with_fade_margin_does_not_sample_next_shot(self):
        h, w, fps = 108, 192, 30
        blue = np.empty((h, w, 3), np.float32); blue[:] = [20, 40, 220]
        red = np.empty((h, w, 3), np.uint8); red[:] = [220, 30, 30]
        frames = [np.clip(blue * min(1.0, (i / fps) / 0.6), 0, 255).astype(np.uint8) for i in range(24)]
        frames += [red.copy() for _ in range(30)]
        v = self.d / "boundary.mp4"; write_video(v, frames, fps=fps)
        s1 = continuity.seg_stats(str(v), 0.0, 0.8, 6, 0.25, 0.65, 0.0)
        ref = continuity.stats(np.stack([continuity.sample(str(v), 0.7)] * 6))
        self.assertAlmostEqual(s1["white"], ref["white"], delta=0.02)
        self.assertAlmostEqual(s1["luma"], ref["luma"], delta=0.02)

    def test_end_fade_without_duration_does_not_trim_earlier_shots(self):
        v = self.d / "ef_nodur.mp4"
        frames = solid(45, (40, 40, 40)) + solid(15, (220, 220, 220)) + solid(60, (220, 220, 220))
        write_video(v, frames)
        shots = [{"id": "s1", "start": 0, "end": 2, "in": {"type": "cut"}},
                 {"id": "s2", "start": 2, "end": 4, "in": {"type": "cut"}}]
        out = []
        for name, kw in (("nodur", {}), ("dur", {"duration": 4})):
            t = self.tl(shots, end_fade={"dur": 0.5}, **kw)
            j = self.d / f"ef_{name}.json"
            self.assertEqual(continuity.main([str(v), "--timeline", t, "--json", str(j)]), 0)
            out.append(json.loads(j.read_text()))
        self.assertEqual(out[0], out[1])

    def test_no_resource_warnings_in_gen_continuity_blind(self):
        # Verify unclosed-file ResourceWarnings are gone in gen.total_cost, continuity.main, and blind.main.
        log = self.d / "cost.log"
        log.write_text("k1\tgpt-image-2\t0.0085\tdone\nk2\tveo3.1-fast\t0.60\tdone\n")
        v = self.d / "rw.mp4"
        write_video(v, solid(30, (100, 110, 120)) + solid(30, (100, 110, 120)))
        t = self.tl([dict(id="a", start=0, end=1, **{"in": {"type": "cut"}}), dict(id="b", start=1, end=2, **{"in": {"type": "cut"}})])
        crops = self.d / "crops.json"; crops.write_text(json.dumps({"c": [[0.2, 0, 0, 400, 400], [1.2, 0, 0, 400, 400]]}))
        spec = self.d / "spec.json"
        spec.write_text(json.dumps({
            "cuts": {"c1": {"video": str(v), "beats": {"b1": [0, 1]}, "cuts": [1.0]}, "c2": {"video": str(v), "beats": {"b1": [0, 1]}, "cuts": [1.0]}},
            "tiles": {"b1": {"fps": 2, "cols": 2, "w": 80}},
        }))
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", ResourceWarning)
            self.assertAlmostEqual(gen.total_cost(str(log)), 0.6085, places=4)
            continuity.main([str(v), "--timeline", t, "--json", str(self.d / "rw.json"), "--crops", str(crops), "--sheet", str(self.d / "sh.jpg")])
            self.assertEqual(blind.main([str(spec), "--out", str(self.d / "blind"), "--reviewers", "r1,r2"]), 0)
        rw = [w for w in caught if issubclass(w.category, ResourceWarning)]
        self.assertEqual(rw, [], [f"{w.filename}:{w.lineno}: {w.message}" for w in rw])
        self.assertTrue(os.path.exists(self.d / "blind" / "KEY.json"))

    def test_apimart_submit_video_seedance_payload(self):
        # seedance-2.5 and seedance-2.5@720p must send image_with_roles (first_frame) + resolution: '720p' (never image_urls);
        # non-seedance models (e.g. veo3.1-fast) keep image_urls unchanged.
        img = self.d / "frame.jpg"; img.write_bytes(b"\xff\xd8\xff")
        calls = []

        def fake_post(url, **kw):
            calls.append((url, kw))
            resp = mock.Mock(status_code=200)
            if url.endswith("/v1/uploads/images"):
                resp.json.return_value = {"url": "https://cdn.example/frame.jpg"}
            else:
                resp.json.return_value = {"data": [{"task_id": "task_123"}]}
            return resp

        with mock.patch.dict(os.environ, {"GEN_API_KEY": "test-key"}), mock.patch.object(gen.requests, "post", side_effect=fake_post), warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", ResourceWarning)
            api = gen.ApiMart()
            self.assertEqual(api.submit_video("seedance-2.5", "boy blinks", str(img), 8), "task_123")
            self.assertEqual(api.submit_video("seedance-2.5@720p", "boy blinks", str(img), 8), "task_123")
            self.assertEqual(api.submit_video("seedance-2.5@480p", "boy blinks", str(img), 5), "task_123")
            self.assertEqual(api.submit_video("veo3.1-fast", "boy blinks", str(img), 8), "task_123")
        rw = [w for w in caught if issubclass(w.category, ResourceWarning)]
        self.assertEqual(rw, [], rw)
        bodies = [kw["json"] for url, kw in calls if url.endswith("/v1/videos/generations")]
        self.assertEqual(bodies[0], {
            "model": "seedance-2.5", "prompt": "boy blinks", "duration": 8,
            "image_with_roles": [{"url": "https://cdn.example/frame.jpg", "role": "first_frame"}],
            "resolution": "720p",
        })
        self.assertEqual(bodies[1], bodies[0])
        self.assertEqual(bodies[2]["resolution"], "480p")
        self.assertNotIn("image_urls", bodies[0])
        self.assertEqual(bodies[3], {
            "model": "veo3.1-fast", "prompt": "boy blinks", "duration": 8,
            "image_urls": ["https://cdn.example/frame.jpg"],
        })

    def test_cues_offsets(self):
        sr = 16000; x = np.zeros(sr * 3, np.float32); x += np.random.default_rng(0).normal(0, 1e-4,
            x.size).astype(np.float32)
        for t in (0.5, 1.5, 2.2): x[int(t * sr):int(t * sr) + 400] += 0.5 * np.sin(np.arange(400) * 0.3)
        with wave.open(str(self.d / "c.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype("<i2").tobytes())
        r = cues.check(str(self.d / "c.wav"), {"a": 0.5, "b": 1.5, "c": 2.2, "none": 2.8}, window=0.2)
        self.assertEqual([c["status"] for c in r], ["PASS", "PASS", "PASS", "no onset"])
        self.assertTrue(all(abs(c["frames"]) <= 1 for c in r[:3]))


class CamcheckPopsCli(unittest.TestCase):
    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp())

    def test_camcheck_sheet_dur_and_no_resource_warnings(self):
        v = self.d / "move.mp4"
        write_video(v, moving(90, (40, 40, 40)))
        tl = self.d / "tl.json"
        tl.write_text(json.dumps({"shots": [
            {"id": "a", "start": 0, "end": 1},
            {"id": "b", "start": 1, "end": 2},
            {"id": "c", "start": 2, "dur": 1},
        ]}))
        out = self.d / "cam.jpg"
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", ResourceWarning)
            camcheck.camcheck(str(v), str(tl), str(out))
        self.assertEqual([w for w in caught if issubclass(w.category, ResourceWarning)], [])
        from PIL import Image
        with Image.open(out) as im:
            self.assertEqual(im.size, (2 * (2 * camcheck.W + camcheck.PAD) + camcheck.PAD, camcheck.H * 2))
            self.assertEqual(im.mode, "RGB")
        frame = camcheck._frame(str(v), 0.5, str(self.d / "f.jpg"))
        self.assertEqual(frame.size, (camcheck.W, camcheck.H))

    def test_camcheck_last_frame_sampling_handles_low_fps_end(self):
        v = self.d / "lowfps.mp4"
        write_video(v, [np.full((108, 192, 3), i * 20, np.uint8) for i in range(10)], fps=10)
        tl = self.d / "lowfps.json"
        tl.write_text(json.dumps({"shots": [{"id": "a", "start": 0, "end": 1}]}))
        out = self.d / "lowfps.jpg"
        camcheck.camcheck(str(v), str(tl), str(out))
        from PIL import Image
        with Image.open(out) as im:
            r, g, b = im.getpixel((camcheck.W + camcheck.PAD + 5, 5))
        self.assertGreater(max(r, g, b), 100)

    def test_camcheck_skips_fade_in_and_end_fade(self):
        base = np.empty((108, 192, 3), np.float32); base[:] = [175, 212, 232]
        frames = [np.clip(base * min(1.0, (i / 30) / 0.6), 0, 255).astype(np.uint8) for i in range(18)]
        frames += [base.astype(np.uint8)] * 54
        frames += [np.clip(base * max(0.0, 1.0 - ((i / 30) - 2.4) / 0.6), 0, 255).astype(np.uint8) for i in range(18)]
        v = self.d / "fade.mp4"; write_video(v, frames)
        tl = self.d / "fade.json"
        tl.write_text(json.dumps({"duration": 3.0, "end_fade": {"start": 2.4, "dur": 0.6},
                                  "shots": [{"id": "a", "start": 0, "end": 3, "in": {"type": "fade", "dur": 0.6}}]}))
        out = self.d / "fade.jpg"
        camcheck.camcheck(str(v), str(tl), str(out))
        from PIL import Image
        with Image.open(out) as im:
            first = im.getpixel((300, 150)); last = im.getpixel((camcheck.W + camcheck.PAD + 300, 150))
        self.assertGreater(min(first), 150, first)
        self.assertGreater(min(last), 150, last)

    def test_camcheck_refuses_non_regular_video_and_timeline(self):
        v = self.d / "v.mp4"
        write_video(v, solid(3, (10, 10, 10)))
        tl = self.d / "tl.json"
        tl.write_text(json.dumps({"shots": [{"id": "a", "start": 0, "end": 1}]}))
        fifo = self.d / "fifo"
        os.mkfifo(fifo)
        with self.assertRaises(ValueError):
            camcheck.camcheck(str(fifo), str(tl), str(self.d / "o.jpg"))
        with self.assertRaises(ValueError):
            camcheck.camcheck(str(v), str(fifo), str(self.d / "o.jpg"))

    def test_camcheck_pads_non_16_9_frame_to_sheet_size(self):
        v = self.d / "portrait.mp4"
        write_video(v, moving(30, (40, 40, 40), w=180, h=320))
        f = camcheck._frame(str(v), 0.5, str(self.d / "p.jpg"))
        self.assertEqual(f.size, (camcheck.W, camcheck.H))

    def test_pops_main_events_json_strict_short_clip_and_rgb(self):
        v = self.d / "pop.mp4"
        write_video(v, moving(60, (40, 40, 40), jump=30))
        t = self.d / "t.json"
        t.write_text(json.dumps({"fps": 30, "cues": {"hit": 1.0}, "shots": [{"id": "s", "start": 0, "end": 2, "in": {"type": "cut"}}]}))
        j = self.d / "pops.json"
        with contextlib.redirect_stdout(io.StringIO()) as out:
            rc = pops.main([str(v), "--timeline", str(t), "--near", "0.1", "--json", str(j), "--strict"])
        self.assertEqual(rc, 0, out.getvalue())
        r = json.loads(j.read_text())
        self.assertEqual(r["flags"], [])
        self.assertTrue(r["events"]); self.assertEqual([e["cue"] for e in r["events"]], ["hit"] * len(r["events"]))
        self.assertIn("events (near a cue, not counted)", out.getvalue())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(pops.main([str(v), "--timeline", str(t), "--strict"]), 1)
            self.assertEqual(pops.main([str(v), "--timeline", str(t), "--only", "other"]), 0)
        rgb = pops.read_gray(str(v), width=160, rgb=True)
        self.assertEqual(rgb.shape, (60, 90, 160, 3))
        g = pops.read_gray(str(v), width=160)
        self.assertEqual(len(pops.diffs(g, box=[0, 0, 1920, 1080])), 59)
        self.assertEqual(len(pops.diffs(g, tiles=4)), 59)
        for kw in ({}, {"tiles": 4}, {"box": [200, 100, 900, 700]}):  # the chunked pass gives the one-pass values
            self.assertEqual(pops.diffs(g, chunk=7, **kw).tolist(), pops.diffs(g, chunk=len(g), **kw).tolist())
        self.assertEqual(len(pops.diffs(g[:1], tiles=4)), 0)
        short = self.d / "short.mp4"
        write_video(short, solid(3, (30, 30, 30)))
        st = self.d / "short.json"
        st.write_text(json.dumps({"shots": [{"id": "s", "start": 0, "end": 0.1}]}))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(pops.main([str(short), "--timeline", str(st)]), 0)
        self.assertIn("5 fps pass", out.getvalue())

    def test_pops_slow_pass_respects_box(self):
        frames = []
        for i in range(60):
            f = np.full((108, 192, 3), 30, np.uint8)
            if i >= 24:
                f[20:28, 40:48] = int(min(1.0, (i - 24) / 6) * 80) + 30
            frames.append(f)
        v = self.d / "slow.mp4"; write_video(v, frames)
        t = self.d / "slow.json"
        t.write_text(json.dumps({"shots": [{"id": "s", "start": 0, "end": 2}]}))
        box = [400, 200, 80, 80]                                  # maps to rows 20:28, cols 40:48 of the 192x108 frames
        whole = pops.analyse(str(v), t, floor=1000)
        boxed = pops.analyse(str(v), t, box=box, floor=1000)
        self.assertLess(max(whole["slow5fps"]), 5)
        self.assertGreater(max(boxed["slow5fps"]), 40)

    def test_pops_box_must_be_positive_and_inside_the_frame(self):
        g = np.zeros((2, 108, 192), np.uint8)
        for bad in ([0, 0, 0, 10], [0, 0, 10, -1], [-1, 0, 10, 10], [1900, 0, 100, 10],
                    [0, 900, 10, 200], [float("nan"), 0, 10, 10], [True, 0, 10, 10]):
            with self.subTest(box=bad), self.assertRaises(ValueError):
                pops.diffs(g, box=bad)
        v = self.d / "box.mp4"; write_video(v, solid(6, (40, 40, 40)))
        t = self.d / "box.json"; t.write_text(json.dumps({"shots": [{"id": "s", "start": 0, "end": 0.2}]}))
        for box in ("0,0,0,10", "0,0,1921,1080", "-1,0,10,10"):
            err = io.StringIO()
            with self.subTest(cli=box), contextlib.redirect_stderr(err):
                self.assertEqual(pops.main([str(v), "--timeline", str(t), f"--box={box}"]), 2)
            self.assertIn("box", err.getvalue()); self.assertNotIn("Traceback", err.getvalue())
        for args in (["--k", "nan"], ["--k", "0"], ["--k", "-1"], ["--floor", "nan"], ["--floor", "-1"],
                     ["--near", "nan"], ["--near", "-1"], ["--tiles", "-1"]):
            err = io.StringIO()
            with self.subTest(args=args), contextlib.redirect_stderr(err):
                self.assertEqual(pops.main([str(v), "--timeline", str(t)] + args), 2)
            self.assertNotIn("Traceback", err.getvalue())

    def test_pops_malformed_timeline_is_rejected_cleanly(self):
        v = self.d / "bad_tl.mp4"; write_video(v, solid(6, (40, 40, 40)))
        for tl in ({"shots": [{"id": "s", "start": 0, "end": 0.2}], "cues": []},
                   {"shots": [{"id": "s", "start": 0, "end": 0.2}, {"id": "t", "start": 0.2, "end": 0.4, "in": "fade"}]},
                   {"shots": [{"id": "s", "start": -1, "end": 0.2}]}):
            p = self.d / "bad_tl.json"; p.write_text(json.dumps(tl))
            err = io.StringIO()
            with self.subTest(tl=tl), contextlib.redirect_stderr(err):
                self.assertEqual(pops.main([str(v), "--timeline", str(p), "--near", "0.1"]), 2)
            self.assertNotIn("Traceback", err.getvalue())

    def test_pops_malformed_timeline_is_rejected_cleanly(self):
        v = self.d / "bad_tl.mp4"; write_video(v, solid(6, (40, 40, 40)))
        for tl in ({"shots": [{"id": "s", "start": 0, "end": 0.2}], "cues": []},
                   {"shots": [{"id": "s", "start": 0, "end": 0.2}, {"id": "t", "start": 0.2, "end": 0.4, "in": "fade"}]},
                   {"shots": [{"id": "s", "start": -1, "end": 0.2}]}):
            p = self.d / "bad_tl.json"; p.write_text(json.dumps(tl))
            err = io.StringIO()
            with self.subTest(tl=tl), contextlib.redirect_stderr(err):
                self.assertEqual(pops.main([str(v), "--timeline", str(p), "--near", "0.1"]), 2)
            self.assertNotIn("Traceback", err.getvalue())

    def test_null_in_transition_is_treated_as_a_hard_cut(self):
        from filmkit import timeline
        v = self.d / "cut.mp4"
        write_video(v, solid(30, (100, 100, 100)) + solid(30, (200, 200, 200)))
        shots = [dict(id="a", start=0, end=1, draw="."), dict(id="b", start=1, end=2, draw=".", **{"in": None})]
        t = self.d / "cut.json"
        t.write_text(json.dumps({"fps": 30, "w": 192, "h": 108, "duration": 2, "shots": shots}))
        self.assertEqual(timeline.validate(json.loads(t.read_text()), self.d), [])
        r = pops.analyse(str(v), str(t))
        self.assertTrue(r["cuts"][0]["ok"], r["cuts"])


if __name__ == "__main__": unittest.main()


class ReviewFixesVideo(unittest.TestCase):
    def test_seedance_other_models_keep_image_urls_and_pin_suffix(self):
        from filmkit.gen import gen, route
        self.assertIn("image_with_roles", gen._video_body("seedance-2.5@720p", "p", "u", 5))
        for m in ("seedance-2.0", "seedance-2.5-flash"):
            b = gen._video_body(m, "p", "u", 5); self.assertIn("image_urls", b); self.assertNotIn("image_with_roles", b)
        self.assertEqual(gen._video_body("MiniMax-Hailuo-2.3-Fast", "p", "u", 6)["first_frame_image"], "u")   # image-to-video only
        self.assertNotIn("first_frame_image", gen._video_body("veo3.1-fast", "p", "u", 8))
        m, _, _ = route.clip_plan({"clip": {"model": "seedance-2.5@720p"}})
        self.assertEqual(m["model"], "seedance-2.5@720p")
