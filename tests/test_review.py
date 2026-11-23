import json, os, shutil, subprocess, tempfile, unittest, wave
import numpy as np
from filmkit.review import same, pops, cues, continuity, blind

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

    def test_pops(self):
        out = f"{self.d}/p.json"
        self.assertEqual(pops.main([self.a, "--timeline", self.tl, "--fps", "10", "--out", out]), 1)
        j = json.load(open(out))
        self.assertEqual([c["cut"] for c in j["cuts"]], [1.5]); self.assertTrue(j["cuts"][0]["pass"])
        self.assertTrue(any(abs(p["t"] - 0.8) < 0.11 for p in j["pops"]))
        self.assertTrue(all(0.7 < p["t"] < 0.95 for p in j["pops"]))

    def test_cues(self):
        out = f"{self.d}/c.json"; self.assertEqual(cues.main([self.wav, self.tl, "--out", out]), 0)
        for r in json.load(open(out))["cues"]: self.assertLess(abs(r["delta"]), 0.03)

    def test_continuity(self):
        bx = f"{self.d}/bx.json"; o = f"{self.d}/cont"
        json.dump({"crops": {"c": [{"shot": "s1", "t": 0.2, "box": [0, 0, 40, 40]}, {"shot": "s1", "t": 0.3, "box": [10, 10, 40, 40]},
                                   {"shot": "s2", "t": 0.2, "box": [0, 0, 40, 40]}]}, "limits": {"dE": 15}}, open(bx, "w"))
        self.assertEqual(continuity.main([self.a, self.tl, bx, "--out", o]), 1)
        r = json.load(open(f"{o}/continuity.json"))["crops"]["c"]
        self.assertEqual([x["pass"] for x in r], [True, True, False]); self.assertTrue(os.path.exists(f"{o}/c.jpg"))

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

if __name__ == "__main__": unittest.main()
