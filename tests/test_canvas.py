"""Canvas compositor end to end: renders examples/canvas_demo (3 s, 90 frames). Skips when Playwright/Chrome are missing."""
import json, unittest, subprocess, tempfile, pathlib, shutil, os, re, sys
from PIL import Image, ImageChops, ImageFilter, ImageStat

REPO = pathlib.Path(__file__).parents[1]
CANVAS = REPO / "filmkit" / "canvas"

def can_render():
    if not shutil.which("node") or not shutil.which("ffmpeg"):
        return "node or ffmpeg missing"
    chrome = os.environ.get("CHROME") or "/usr/bin/google-chrome"
    if not pathlib.Path(chrome).exists():
        return f"no browser at {chrome} (set CHROME)"
    from pwskip import no_pw
    return no_pw()

SKIP = can_render()
THRESH, TILE = 1.5, 6  # clean: mean 0.66, worst 120x67 tile 2.0. Mutation check: haze drawn at device width gave
# mean 1.96, worst tile 25.8 (caught); a blur filter in device px gave 0.68 / 2.1 (too subtle to catch here)

class CanvasStatic(unittest.TestCase):
    def test_no_nondeterminism(self):
        files = list(CANVAS.glob("*.js")) + list((REPO / "filmkit" / "rig").glob("*.js")) + list((REPO / "filmkit" / "helpers").glob("*.js"))
        self.assertTrue(files)
        self.assertTrue({"look.js", "rail.js", "fold.js", "face.js"} <= {f.name for f in files})  # ported helpers are covered
        for f in files:
            code = re.sub(r"//.*", "", f.read_text())
            for bad in ("Math.random", "Date.now", "new Date", "performance.now"):
                self.assertNotIn(bad, code, f"{bad} in {f.name}")

@unittest.skipIf(SKIP, SKIP or "")
class CanvasServerConfined(unittest.TestCase):
    def test_asset_symlink_outside_the_film_is_not_served(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d); film = root / "film"; film.mkdir()
            Image.new("RGB", (32, 32), (255, 0, 0)).save(root / "secret.png")
            os.symlink(root / "secret.png", film / "link.png")
            (film / "manifest.json").write_text("{}")
            (film / "timeline.json").write_text(json.dumps({"fps": 1, "w": 32, "h": 32, "duration": 1,
                "shots": [{"id": "a", "start": 0, "end": 1, "src": "link.png",
                           "move": [1, 1, .5, .5, .5, .5], "in": {"type": "cut"}}]}))
            out = root / "out.jpg"
            r = subprocess.run(["node", str(CANVAS / "render.js"), "--project", str(film), "--still", str(out), "--t", "0"],
                               capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse(out.exists())
            self.assertIn("load failed /link.png", r.stderr)


@unittest.skipIf(SKIP, SKIP or "")
class CanvasRender(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = pathlib.Path(tempfile.mkdtemp())
        cls.proj = cls.tmp / "demo"
        shutil.copytree(REPO / "examples" / "canvas_demo", cls.proj, ignore=shutil.ignore_patterns("assets", ".fk_cache"))
        cache = os.environ.get("FILMKIT_TEST_CANVAS_ASSETS")
        if cache:
            shutil.copytree(cache, cls.proj / "assets")
        else:
            subprocess.run([sys.executable, str(cls.proj / "make_assets.py")], check=True, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def still(self, name, t):
        out = self.tmp / name
        subprocess.run(["node", str(CANVAS / "render.js"), "--project", str(self.proj), "--still", str(out), "--t", str(t)],
                       check=True, capture_output=True)
        return out

    def render_small(self, name, *args, scale="0.125", mode=None, project=None):
        out = self.tmp / name
        mode = mode or ("--still" if name.endswith(".jpg") else "--out")
        subprocess.run(["node", str(CANVAS / "render.js"), "--project", str(project or self.proj),
                        mode, str(out), "--scale", scale, *args], check=True)
        return out.read_bytes()

    def test_temporal_grade_across_chunks(self):
        args = ["--grade", "noise=alls=3:allf=t", "--chunk", "17", "--x264", "-crf 20 -preset ultrafast"]
        single = self.render_small("single.mp4", "--jobs", "1", *args)
        pooled = self.render_small("pooled.mp4", "--jobs", "2", *args)
        self.assertTrue(single == pooled, "worker split changed the graded stream")

    def test_even_scaled_dimensions(self):
        self.render_small("odd.jpg", scale="0.101")  # 129.28 x 72.72
        self.render_small("odd.mp4", "--to", "0", scale="0.101")
        with Image.open(self.tmp / "odd.jpg") as still:
            self.assertEqual(still.size, (130, 72))
        size = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                        "stream=width,height", "-of", "csv=p=0", str(self.tmp / "odd.mp4")])
        self.assertEqual(size.strip().rstrip(b","), b"130,72")  # some ffprobe builds add a trailing comma

    def test_rounded_frame_preloads_fractional_cut(self):
        proj = self.tmp / "fractional-cut"
        proj.mkdir()
        cut = 0.1 + 0.2  # 0.30000000000000004, just after frame 9 at 30 fps
        for color in ("red", "blue"):
            Image.new("RGB", (160, 90), color).save(proj / f"{color}.png")
        (proj / "timeline.json").write_text(json.dumps({
            "w": 160, "h": 90, "fps": 30, "duration": 10 / 30,
            "shots": [{"id": "a", "src": "red.png", "start": 0, "end": cut},
                      {"id": "b", "src": "blue.png", "start": cut, "end": 10 / 30}],
        }))
        for mode, args in [("--sheet", ["--times", "0.31", "--cols", "1"]), ("--still", ["--t", "0.33"])]:
            with self.subTest(mode=mode):
                out = proj / f"{mode}.jpg"
                subprocess.run(["node", str(CANVAS / "render.js"), "--project", str(proj),
                                mode, str(out), *args], check=True)
                with Image.open(out) as frame:
                    self.assertGreater(frame.getpixel((frame.width // 2, frame.height // 2))[2], 240)

    def test_subframe_film_renders_frame_zero(self):
        proj = self.tmp / "subframe"
        proj.mkdir()
        (proj / "shot.js").write_text("""
            FK.shot({id: 'a', assets: [], draw(g, t) {
                g.fillStyle = t === 0 ? 'red' : 'blue';
                g.fillRect(0, 0, FK.W, FK.H);
            }});
        """)
        # Just below half a frame, adding 0.5 rounds to 1 but Math.round gives 0.
        for duration, jobs in [(0.019999999999999997, "1"), (0.001, "2")]:
            (proj / "timeline.json").write_text(json.dumps({
                "w": 160, "h": 90, "fps": 25, "duration": duration,
                "shots": [{"id": "a", "draw": "shot.js", "start": 0, "end": duration}],
            }))
            self.render_small("tiny.mp4", "--jobs", jobs, project=proj, scale="1")
            count = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "stream=nb_frames",
                                             "-of", "csv=p=0", str(self.tmp / "tiny.mp4")])
            self.assertEqual(count.strip().rstrip(b","), b"1")
        self.render_small("tiny.jpg", "--t", "0", project=proj, scale="1")
        self.render_small("bounds.jpg", "--times", "-1,1", "--cols", "2", project=proj, mode="--sheet")
        for name, xs in [("tiny.jpg", [80]), ("bounds.jpg", [240, 720])]:
            with Image.open(self.tmp / name) as frame:
                for x in xs:
                    self.assertGreater(frame.getpixel((x, frame.height // 2))[0], 240)

    def test_endcard_without_duration(self):
        proj = self.tmp / "implicit-duration"
        proj.mkdir()
        Image.new("RGB", (320, 180), "red").save(proj / "red.png")
        tl = {"w": 320, "h": 180, "fps": 30, "endcard": {},
              "shots": [{"id": "a", "src": "red.png", "start": 0, "end": 2}]}
        (proj / "timeline.json").write_text(json.dumps(tl))
        self.render_small("early.jpg", "--t", "0.5", project=proj, scale="1")
        with Image.open(self.tmp / "early.jpg") as frame:
            self.assertGreater(frame.getpixel((10, 10))[0], 240)
        implicit = self.render_small("implicit.mp4", project=proj, scale="1")
        (proj / "timeline.json").write_text(json.dumps(dict(tl, duration=2)))
        explicit = self.render_small("explicit.mp4", project=proj, scale="1")
        self.assertTrue(implicit == explicit, "omitting duration changed the end card or frame count")

    def test_sheet_rounds_into_long_dissolve(self):
        proj = self.tmp / "long-dissolve"
        proj.mkdir()
        for color in ("red", "blue"):
            Image.new("RGB", (160, 90), color).save(proj / f"{color}.png")
        (proj / "timeline.json").write_text(json.dumps({
            "w": 160, "h": 90, "fps": 30, "duration": 2,
            "shots": [{"id": "a", "src": "red.png", "start": 0, "end": 0.29},
                      {"id": "b", "src": "blue.png", "start": 0.29, "end": 2,
                       "in": {"type": "dissolve", "dur": 1}}],
        }))
        out = proj / "sheet.jpg"
        subprocess.run(["node", str(CANVAS / "render.js"), "--project", str(proj),
                        "--sheet", str(out), "--times", "0.99", "--cols", "1"], check=True)
        with Image.open(out) as frame:
            red, _, blue = frame.getpixel((240, 135))
            self.assertAlmostEqual(red, 74, delta=3)
            self.assertAlmostEqual(blue, 181, delta=3)

    def test_still_clamps_to_last_video_frame(self):
        self.assertEqual(self.render_small("late.jpg", "--t", "2.99"),
                         self.render_small("last.jpg", "--t", str(89 / 30)))

    def test_sheet_preloads_rounded_dissolve_frame(self):
        def cell(t):
            return self.render_small("cell.jpg", "--times", t, "--cols", "1", mode="--sheet")
        self.assertEqual(cell("2.19"), cell("2.20"))

    def test_still_rounds_to_nearest_frame(self):
        self.assertEqual(self.render_small("fraction.jpg", "--t", "2.51"),
                         self.render_small("frame.jpg", "--t", "2.50"))

    def test_full_pipeline(self):
        tl = subprocess.run([sys.executable, "-m", "filmkit.timeline", str(self.proj / "timeline.json")],
                            cwd=REPO, capture_output=True, text=True)
        self.assertIn("timeline ok", tl.stdout)
        mp4 = self.tmp / "demo.mp4"
        r = subprocess.run([str(CANVAS / "render.sh"), str(self.proj), str(mp4), "3"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        n = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                            "stream=nb_read_frames", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True).stdout.strip().rstrip(",")
        self.assertEqual(int(n), 90)
        for t in (0.8, 1.6, 2.4):  # frames of the video are neither black nor uniform
            png = self.tmp / f"f{t}.png"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(mp4), "-frames:v", "1", str(png)], check=True)
            st = ImageStat.Stat(Image.open(png).convert("L"))
            self.assertGreater(st.mean[0], 25, f"black at {t}"); self.assertGreater(st.stddev[0], 12, f"uniform at {t}")

    def test_builtin_clip_shot(self):  # a timeline `clip:` shot needs no script; render.js extracts its frames
        proj = self.tmp / "clipshot"; proj.mkdir(exist_ok=True)
        shutil.copy(self.proj / "assets" / "clouds.mp4", proj / "c.mp4")
        (proj / "manifest.json").write_text('{"images": {}, "cycles": {}, "clips": {}}')
        (proj / "timeline.json").write_text('{"fps": 30, "w": 640, "h": 360, "duration": 1.0, "shots": '
                                            '[{"id": "k", "start": 0, "end": 1.0, "clip": "c.mp4", "move": [1, 1.1, 0.5, 0.5, 0.5, 0.5]}]}')
        out = self.tmp / "clip.jpg"
        subprocess.run(["node", str(CANVAS / "render.js"), "--project", str(proj), "--still", str(out), "--t", "0.5"],
                       check=True, capture_output=True)
        st = ImageStat.Stat(Image.open(out).convert("L"))
        self.assertEqual(Image.open(out).size, (640, 360)); self.assertGreater(st.stddev[0], 3)

    def test_cast_shadow_follows_alpha_silhouette(self):
        """FK.castShadow: a two-lobed sprite (two discs, empty gap) throws two lobes, flattened (squash) and not an ellipse over the gap."""
        proj = self.tmp / "cast"; (proj / "shots").mkdir(parents=True, exist_ok=True)
        sp = Image.new("RGBA", (200, 100), (0, 0, 0, 0)); d = Image.new("RGBA", (60, 60), (255, 120, 0, 255))
        m = Image.new("L", (60, 60), 0); from PIL import ImageDraw; ImageDraw.Draw(m).ellipse((0, 0, 59, 59), fill=255); d.putalpha(m)
        sp.paste(d, (10, 20), d); sp.paste(d, (130, 20), d); sp.save(proj / "two.png")
        (proj / "manifest.json").write_text('{"images": {"two": {"file": "two.png", "fx": 0.5, "fy": 0.5}}, "cycles": {}, "clips": {}}')
        (proj / "timeline.json").write_text('{"fps": 30, "w": 640, "h": 360, "duration": 1.0, "shots": [{"id": "c", "start": 0, "end": 1.0, "draw": "shots/c.js"}]}')
        (proj / "shots" / "c.js").write_text("FK.shot({id: 'c', assets: ['two'], draw(g) { g.fillStyle = '#fff'; g.fillRect(0, 0, 640, 360);"
                                             " FK.castShadow(g, 'two', 320, 200, {s: 1, squash: 0.3, blur: 1, a: 1}); } });")
        out = self.tmp / "cast.png"
        subprocess.run(["node", str(CANVAS / "render.js"), "--project", str(proj), "--still", str(out), "--t", "0.2"], check=True, capture_output=True)
        im = Image.open(out).convert("L"); dark = im.point(lambda v: 255 if v < 120 else 0); box = dark.getbbox()
        self.assertIsNotNone(box, "no shadow drawn")
        self.assertLess((box[3] - box[1]) / (box[2] - box[0]), 0.35)            # flattened onto the ground
        self.assertLess(im.getpixel((320, 200)), 255 + 1); self.assertGreater(im.getpixel((320, 200)), 200)   # the gap between lobes stays lit
        self.assertLess(im.getpixel((320 - 70, 200)), 90); self.assertLess(im.getpixel((320 + 70, 200)), 90)  # both lobes are dark

    def test_sheet(self):
        out = self.tmp / "sheet.jpg"
        subprocess.run(["node", str(CANVAS / "render.js"), "--project", str(self.proj), "--sheet", str(out),
                        "--times", "0.2,0.7,1.3,1.6,2.4,2.9"], check=True, capture_output=True)
        self.assertEqual(Image.open(out).size, (1440, 540))

@unittest.skipIf(SKIP, SKIP or "")
class FilmHelpers(unittest.TestCase):
    """examples/film_helpers: formShade, haze, shafts, dapple, rail + clip, fold + bakeCycle, face, plate blur 0 -> 24."""
    @classmethod
    def setUpClass(cls):
        cls.tmp = pathlib.Path(tempfile.mkdtemp()); cls.proj = cls.tmp / "fh"
        shutil.copytree(REPO / "examples" / "film_helpers", cls.proj, ignore=shutil.ignore_patterns("assets", ".fk_cache"))
        subprocess.run([sys.executable, str(cls.proj / "make_assets.py")], check=True, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def still(self, name, t):
        out = self.tmp / name
        r = subprocess.run(["node", str(CANVAS / "render.js"), "--project", str(self.proj), "--still", str(out), "--t", str(t)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("[page]", r.stderr)  # no page errors
        return out

    def test_renders_90_frames_and_stills_are_stable(self):
        mp4 = self.tmp / "fh.mp4"
        r = subprocess.run([str(CANVAS / "render.sh"), str(self.proj), str(mp4), "3"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        n = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                            "stream=nb_read_frames", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True).stdout.strip().rstrip(",")
        self.assertEqual(int(n), 90)
        self.assertEqual(len(list((self.proj / ".fk_cache" / "blur").glob("scene_b*.jpg"))), 2)  # copies from --prep
        for t in (0.5, 1.5, 2.5):
            png = self.tmp / f"f{t}.png"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(mp4), "-frames:v", "1", str(png)], check=True)
            st = ImageStat.Stat(Image.open(png).convert("L"))
            self.assertGreater(st.mean[0], 25, f"black at {t}"); self.assertGreater(st.stddev[0], 12, f"uniform at {t}")
        a, b = self.still("a.jpg", 1.5), self.still("b.jpg", 1.5)  # two processes, same bytes
        self.assertEqual(a.read_bytes(), b.read_bytes())
        self.assertNotEqual(a.read_bytes(), self.still("c.jpg", 0.5).read_bytes())

    def test_plate_blur_softens(self):  # blur animates 0 -> 24: grass detail: the last frame has far less edge energy
        edges = lambda p: ImageStat.Stat(Image.open(p).convert("L").filter(ImageFilter.FIND_EDGES).crop((850, 600, 1250, 700))).mean[0]
        self.assertLess(edges(self.still("late.jpg", 2.9)), 0.5 * edges(self.still("early.jpg", 0.0)))

    def test_scale_075_matches_downscaled_scale_1(self):  # device px used where logical px belong (blur, strokes, shadows) shows here
        mp4 = self.tmp / "s075.mp4"
        r = subprocess.run([str(CANVAS / "render.sh"), str(self.proj), str(mp4), "3", "0.75"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        pr = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                             "stream=width,height,nb_read_frames", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True).stdout.strip().rstrip(",")
        self.assertEqual(pr, "960,540,90")
        small, full = self.tmp / "t075.jpg", self.still("t1.jpg", 1.8)
        r = subprocess.run(["node", str(CANVAS / "render.js"), "--project", str(self.proj), "--still", str(small), "--t", "1.8", "--scale", "0.75"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        a, b = Image.open(small).convert("RGB"), Image.open(full).convert("RGB").resize((960, 540), Image.LANCZOS)
        self.assertEqual(a.size, (960, 540))
        st = ImageStat.Stat(a.convert("L")); self.assertGreater(st.mean[0], 25); self.assertGreater(st.stddev[0], 12)
        d = sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3
        print(f"scale 0.75 vs downscaled scale 1: mean abs diff {d:.3f}")
        dl = ImageChops.difference(a, b).convert("L")  # a misplaced layer shows locally before it moves the mean
        worst = max(ImageStat.Stat(dl.crop((x, y, x + 120, y + 67))).mean[0]
                    for y in range(0, 536, 67) for x in range(0, 960, 120))
        self.assertLess(worst, TILE, f"worst tile diff {worst:.2f}")
        self.assertLess(d, THRESH)

if __name__ == "__main__":
    unittest.main()

class CodeOnlyStatic(unittest.TestCase):
    """examples/code_only is 100 % code: no art in the manifest, no image file, frames a pure function of t."""
    def test_no_assets_and_pure(self):
        d = REPO / "examples" / "code_only"; man = json.loads((d / "manifest.json").read_text())
        self.assertFalse(man.get("images") or man.get("cycles") or man.get("clips"))
        self.assertFalse([f for f in d.rglob("*") if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".mp4", ".ttf")
                          and "out" not in f.parts and ".fk_cache" not in f.parts])
        code = re.sub(r"//.*", "", (d / "shots" / "layers.js").read_text())
        for bad in ("Math.random", "Date.now", "new Date", "performance.now", "new Image"):
            self.assertNotIn(bad, code)
        cues = json.loads((d / "timeline.json").read_text())["cues"]
        self.assertEqual(len(cues), 9)                      # one cue per layer switched on
