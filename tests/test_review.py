import json, os, shutil, subprocess, tempfile, unittest, wave
import numpy as np
from filmkit.review import same, pops, continuity, blind

@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg missing")
class Review(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.d = tempfile.mkdtemp(); d = c.d
        def mk(name, src):
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", src, "-t", "3", "-pix_fmt", "yuv420p", f"{d}/{name}.mp4"], check=True)
            return f"{d}/{name}.mp4"
        # shot 1 (0-1.5): grey; shot 2 (1.5-3): red; a one-frame white flash at 0.8 s (fps 10)
        c.a = mk("a", "color=c=0x606060:s=160x90:r=10,drawbox=x=0:y=0:w=160:h=90:color=white:t=fill:enable='between(t,0.8,0.85)',"
                      "drawbox=x=0:y=0:w=160:h=90:color=0xc02020:t=fill:enable='gte(t,1.5)'")
        c.b = mk("b", "testsrc2=s=160x90:r=10")
        c.tl = f"{d}/tl.json"
        json.dump({"shots": [{"id": "s1", "start": 0, "end": 1.5}, {"id": "s2", "start": 1.5, "end": 3.0, "in": {"type": "cut"}}],
                   "cues": {"k1": 0.5, "k2": 1.7}}, open(c.tl, "w"))
        x = np.zeros(48000 * 3, np.int16)
        for t in (0.5, 1.7): x[int(t * 48000):int(t * 48000) + 40] = 20000
        c.wav = f"{d}/t.wav"
        with wave.open(c.wav, "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes(x.tobytes())

    @classmethod
    def tearDownClass(c): shutil.rmtree(c.d, ignore_errors=True)

    def test_same(self):
        self.assertEqual(same.main([self.a, self.a, "--times", "0.3,2"]), 0)
        self.assertEqual(same.main([self.a, self.b, "--times", "0.3,2"]), 1)

    def test_same_time_past_last_frame_uses_final_frame(self):
        clip = f"{self.d}/lowfps.mp4"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=64x36:d=6:r=1",
                        "-f", "lavfi", "-i", "sine=frequency=440:duration=10", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", clip], check=True)
        self.assertEqual(same.main([clip, clip, "--times", "5.5"]), 0)
        self.assertTrue(np.array_equal(same.frame(clip, 5.5), same.frame(clip, 5.0)))
        mkv = f"{self.d}/lowfps.mkv"  # mkv has no stream duration, so the container runs to the audio end
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=64x36:d=6:r=1",
                        "-f", "lavfi", "-i", "sine=frequency=440:duration=10", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", mkv], check=True)
        self.assertTrue(np.array_equal(same.frame(mkv, 5.5), same.frame(mkv, 5.0)))

    def test_pops_cut_check_and_cue_events(self):  # kit additions to main's pops: "cuts" verdicts, --near events
        r = pops.analyse(self.a, self.tl)
        self.assertEqual([(c["shot"], c["ok"]) for c in r["cuts"]], [("s2", True)])
        self.assertTrue(r["flags"] and all(0.75 < f["t"] < 0.95 for f in r["flags"]))   # the white flash at 0.8 s
        r = pops.analyse(self.a, self.tl, near=0.45)                                   # cue k1 at 0.5 s
        self.assertEqual(r["flags"], []); self.assertEqual({e["cue"] for e in r["events"]}, {"k1"})

    def test_continuity_crop_distance(self):  # kit addition to main's continuity: delta E per crop set
        o = f"{self.d}/crops.jpg"   # boxes in 1080p px; the test video is 160x90
        r = continuity.sheet(self.a, {"c": [[0.2, 0, 0, 480, 480], [0.3, 120, 120, 480, 480], [1.7, 0, 0, 480, 480]]}, o)
        d = r["c"]["dE"]; self.assertEqual(d[0], 0); self.assertLess(d[1], 5); self.assertGreater(d[2], 15)
        self.assertTrue(r["c"]["flag"]); self.assertTrue(os.path.exists(o))

    def test_blind(self):
        sp = f"{self.d}/sp.json"; o = f"{self.d}/blind"
        cut = lambda v: {"video": v, "beats": {"one": [0, 1], "two": [1, 2.5]}, "cuts": [1.5]}
        json.dump({"cuts": {"cutAlpha": cut(self.a), "cutBeta": cut(self.b), "cutGamma": cut(self.a), "cutDelta": cut(self.b)},
                   "tiles": {"one": {"fps": 4, "cols": 4, "w": 80}, "_film": {"fps": 2, "cols": 4, "w": 80}}, "reference": {"video": self.a, "fps": 2}}, open(sp, "w"))
        self.assertEqual(blind.main([sp, "--out", o, "--reviewers", "r1,r2,r3"]), 0)
        key = json.load(open(f"{o}/KEY.json")); self.assertEqual(len({json.dumps(v) for v in key.values()}), 3)
        for r in key:
            fs = sorted(os.listdir(f"{o}/{r}")); self.assertIn("A_cuts.jpg", fs); self.assertIn("ref.jpg", fs)
            txt = open(f"{o}/{r}/README.txt").read(); self.assertNotIn("cut", txt.replace("_cuts", "").replace("one row per cut", "").lower().replace("cuts.jpg", ""))
            self.assertNotIn(self.d, txt)

    def test_blind_reserved_beat_names_do_not_collide(self):
        from PIL import Image
        sp = f"{self.d}/sp_reserved.json"; o = f"{self.d}/blind_reserved"
        cut = {"video": self.a, "beats": {"_film": [0, 1], "_cuts": [0, 1]}, "cuts": [1.5]}
        json.dump({"cuts": {"c": cut}, "tiles": {"_film": {"fps": 1, "cols": 1, "w": 16}}}, open(sp, "w"))
        self.assertEqual(blind.main([sp, "--out", o, "--reviewers", "r"]), 0)
        r = f"{o}/r"
        self.assertNotEqual(Image.open(f"{r}/A__film.jpg").size, Image.open(f"{r}/A_film.jpg").size)
        self.assertNotEqual(open(f"{r}/A__cuts.jpg", "rb").read(), open(f"{r}/A_cuts.jpg", "rb").read())

    def test_blind_beat_names_film_and_cuts_do_not_overwrite_strips(self):
        from PIL import Image
        sp = f"{self.d}/sp_fc.json"; o = f"{self.d}/blind_fc"
        cut = {"video": self.a, "beats": {"film": [0, 1], "cuts": [0, 1]}, "cuts": [1.5]}
        json.dump({"cuts": {"c": cut}, "tiles": {"_film": {"fps": 1, "cols": 1, "w": 16}}}, open(sp, "w"))
        self.assertEqual(blind.main([sp, "--out", o, "--reviewers", "r"]), 0)
        r = f"{o}/r"
        names = [line.split(":")[0] for line in open(f"{r}/README.txt").read().splitlines()[1:]]
        self.assertEqual(len(names), len(set(names)))
        self.assertTrue(all(os.path.exists(f"{r}/{n}") for n in names))
        self.assertNotEqual(Image.open(f"{r}/A_.film.jpg").size, Image.open(f"{r}/A_film.jpg").size)
        self.assertNotEqual(open(f"{r}/A_.cuts.jpg", "rb").read(), open(f"{r}/A_cuts.jpg", "rb").read())

if __name__ == "__main__": unittest.main()
