"""Engine features: manifest libs order and escape, clip vf stamp, clip map/clipN, render --lock, new --size/--fps."""
import json, pathlib, shutil, subprocess, sys, tempfile, unittest
from PIL import Image
from pwskip import no_pw
ROOT = pathlib.Path(__file__).resolve().parents[1]
RJ = ROOT / "filmkit/canvas/render.js"
SKIP = no_pw()

def film(d, shot, man=None, w=320, h=180, fps=10):
    subprocess.run([sys.executable, "-m", "filmkit", "new", str(d), "--seconds", "1", "--size", f"{w}x{h}", "--fps",
                    str(fps)], cwd=ROOT, check=True, capture_output=True)
    (d / "shots/open.js").write_text(shot)
    m = json.loads((d / "manifest.json").read_text())
    m.update(man or {})
    (d / "manifest.json").write_text(json.dumps(m))
    return d

def clip_mp4(d):  # three one-frame colours: red, green, blue
    for i, c in enumerate(("red", "lime", "blue")): Image.new("RGB", (320, 180), c).save(d / f"f{i}.png")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "10", "-i", str(d / "f%d.png"), "-start_number", "0",
                    "-pix_fmt", "yuv420p", str(d / "c.mp4")], check=True)

def rj(d, *a, env=None):
    return subprocess.run(["node", str(RJ), "--project", str(d), *map(str, a)], capture_output=True, text=True)

def px(path, x=160, y=90): return Image.open(path).convert("RGB").getpixel((x, y))

class Prep(unittest.TestCase):  # ffmpeg only, no browser
    def test_vf_in_stamp(self):
        with tempfile.TemporaryDirectory() as t:
            d = film(pathlib.Path(t) / "f", "FK.shot({id:'open',assets:[],draw(){}});",
                     {"clips": {"c": {"file": "c.mp4", "fps": 10}}}); clip_mp4(d)
            self.assertEqual(rj(d, "--prep").returncode, 0)
            st = d / ".fk_cache/clip_c.stamp"
            s0 = st.read_text()
            self.assertEqual(Image.open(d / ".fk_cache/clip_c/00001.jpg").size, (320, 180))
            m = json.loads((d / "manifest.json").read_text()); m["clips"]["c"]["vf"] = "scale=64:36"
            (d / "manifest.json").write_text(json.dumps(m))
            self.assertEqual(rj(d, "--prep").returncode, 0)
            self.assertNotEqual(st.read_text(), s0)
            self.assertEqual(Image.open(d / ".fk_cache/clip_c/00001.jpg").size, (64, 36))

    def test_prep_rebuilds_missing_clip_cache_dir(self):
        with tempfile.TemporaryDirectory() as t:
            d = film(pathlib.Path(t) / "f", "FK.shot({id:'open',assets:[],draw(){}});",
                     {"clips": {"c": {"file": "c.mp4", "fps": 10}}}); clip_mp4(d)
            self.assertEqual(rj(d, "--prep").returncode, 0)
            shutil.rmtree(d / ".fk_cache/clip_c")
            r = rj(d, "--prep")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue((d / ".fk_cache/clip_c/00001.jpg").is_file())

@unittest.skipIf(SKIP, SKIP or "")
class Browser(unittest.TestCase):
    def test_libs_order_and_escape(self):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            shot = ("FK.shot({id:'open',assets:[],draw(g){g.fillStyle=(window.ORD||[]).join('')==='abS'?'#0f0':'#f00';"
                    "g.fillRect(0,0,320,180);}});")
            d = film(t / "f", shot, {"libs": ["lib/a.js", "lib/b.js"]}); (d / "lib").mkdir()
            (d / "lib/a.js").write_text("window.ORD=['a'];")
            (d / "lib/b.js").write_text("ORD.push('b');ORD.push('S');")
            r = rj(d, "--still", t / "o.jpg", "--t", 0.5); self.assertEqual(r.returncode, 0, r.stderr)
            self.assertGreater(px(t / "o.jpg")[1], 200); self.assertLess(px(t / "o.jpg")[0], 60)
            for bad in ("../x.js", "/etc/x.js"):
                m = json.loads((d / "manifest.json").read_text())
                m["libs"] = [bad]
                (d / "manifest.json").write_text(json.dumps(m))
                r = rj(d, "--still", t / "o2.jpg", "--t", 0.5)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("bad lib path", r.stderr)

    def test_clip_map_n_and_lock(self):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            shot = ("FK.shot({id:'open',assets:['c'],draw(g,t){const P=FK.clip(g,'c',t,{map:n=>2,zoom:2,fx:.9,dx:3});"
                    "if(FK.clipN('c',t,{map:n=>2})!==2||P.n!==2||!P.el)throw new Error('clipN');"
                    "FK.camera(g,{x:210,y:90,zoom:2,t}).layer(1,g=>{g.fillStyle='#fff';"
                    "g.fillRect(100,60,40,40);});}});")
            d = film(t / "f", shot, {"clips": {"c": {"file": "c.mp4", "fps": 10}}}); clip_mp4(d)
            r = rj(d, "--still", t / "a.jpg", "--t", 0.5); self.assertEqual(r.returncode, 0, r.stderr)
            a = px(t / "a.jpg", 5, 5); self.assertTrue(a[2] > 200 and a[0] < 60, a)        # map -> blue frame 2
            self.assertLess(px(t / "a.jpg", 120, 80)[0], 120)  # camera moved: rect not at 120,80
            r = rj(d, "--still", t / "b.jpg", "--t", 0.5, "--lock"); self.assertEqual(r.returncode, 0, r.stderr)
            self.assertGreater(min(px(t / "b.jpg", 120, 80)), 200)                          # locked: rect where drawn
            self.assertEqual(rj(d, "--sheet", t / "s.jpg", "--times", "0,0.5", "--lock").returncode, 0)
            self.assertEqual(rj(d, "--out", t / "o.mp4", "--from", 0, "--to", 2, "--lock").returncode, 0)

    def test_size_fps_render(self):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            subprocess.run([sys.executable, "-m", "filmkit", "new", str(t / "f"), "--size", "640x360",
                                                 "--fps", "24"], cwd=ROOT, check=True, capture_output=True)
            for sz, sc in ((640, 1), (1920, 0.5)):
                r = rj(t / "f", "--still", t / "o.jpg", "--t", 1.0, "--scale", sc)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(Image.open(t / "o.jpg").size, (round(640 * sc), round(360 * sc)))
            tl = json.loads((t / "f/timeline.json").read_text()); tl["w"], tl["h"] = 1920, 1080
            (t / "f/timeline.json").write_text(json.dumps(tl))
            r = rj(t / "f", "--still", t / "big.jpg", "--t", 1.0); self.assertEqual(r.returncode, 0, r.stderr)
            im = Image.open(t / "big.jpg"); self.assertEqual(im.size, (1920, 1080))
            self.assertGreater(len(set(im.convert("L").resize((16, 9)).getdata())), 5)       # hills, not a blank frame

if __name__ == "__main__":
    unittest.main()
