"""Synthetic tests for review/pops, continuity, cues (ffmpeg + numpy, temp dir)."""
import json, subprocess, tempfile, unittest, pathlib, wave
import numpy as np
from filmkit.review import pops, continuity, cues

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
        self.assertTrue(json.load(open(j))[1]["flags"])
        continuity.main([str(self.d / "c.mp4"), "--timeline", t, "--allow", "two", "--json", str(j)])
        self.assertEqual(json.load(open(j))[1]["flags"], [])

    def test_cues_offsets(self):
        sr = 16000; x = np.zeros(sr * 3, np.float32); x += np.random.default_rng(0).normal(0, 1e-4,
            x.size).astype(np.float32)
        for t in (0.5, 1.5, 2.2): x[int(t * sr):int(t * sr) + 400] += 0.5 * np.sin(np.arange(400) * 0.3)
        with wave.open(str(self.d / "c.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype("<i2").tobytes())
        r = cues.check(str(self.d / "c.wav"), {"a": 0.5, "b": 1.5, "c": 2.2, "none": 2.8}, window=0.2)
        self.assertEqual([c["status"] for c in r], ["PASS", "PASS", "PASS", "no onset"])
        self.assertTrue(all(abs(c["frames"]) <= 1 for c in r[:3]))

if __name__ == "__main__": unittest.main()
