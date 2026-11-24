"""filmkit make: brief -> plan, plan stage, keys (mocked Gen), caps, in-flight marker, pops --tiles. No paid calls."""
import argparse, io, json, os, pathlib, subprocess, sys, tempfile, unittest
from contextlib import redirect_stdout
from unittest import mock
import numpy as np
from PIL import Image, ImageStat
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from filmkit import env, make
from filmkit.gen import gen as genmod
from filmkit.review import pops

BRIEF = ("title: Test film\nseconds: 22 s\ncharacter: a small red fox\nsound: river\n"
         "- A fox wakes in a meadow.\n- It trots along the river.\n- It stops at the water.\n"
         "- It looks at the hills.\n")

class FakeGen:
    """Stands in for Gen: writes a coloured png instead of calling the API."""
    calls = []
    def __init__(self, **kw): self.out = pathlib.Path(kw["out"])
    def image(self, tag, prompt, refs=(), size="16:9", **kw):
        FakeGen.calls.append((tag, prompt, [str(r) for r in refs]))
        dest = self.out / f"{tag}.png"
        if tag.endswith("_raw") or tag == "char":
            im = Image.new("RGB", (200, 200), (255, 0, 255)); im.paste((200, 60, 30), (60, 40, 140, 190))
        else: im = Image.new("RGB", (640, 360), (90, 140, 200))
        im.save(dest); return dest
    def video(self, *a, **k): raise AssertionError("a paid video call was made")

def film(tmp, brief=BRIEF):
    b = pathlib.Path(tmp) / "brief.md"; b.write_text(brief); d = pathlib.Path(tmp) / "f"
    subprocess.run([sys.executable, "-m", "filmkit", "new", str(d), "--brief", str(b)], cwd=ROOT, check=True,
                   capture_output=True)
    return d

class Plan(unittest.TestCase):
    def test_brief_to_plan(self):
        p = make.parse_brief(BRIEF)
        self.assertEqual([s["id"] for s in p["shots"]], ["s1", "s2", "s3", "s4"])
        self.assertEqual([s["seconds"] for s in p["shots"]], [5.5] * 4); self.assertEqual(p["size"], "1920x1080")
        self.assertEqual((p["fps"], p["sound"]["bed"], p["caps"]["renders"]), (30, "river", 2))
        self.assertEqual([s["camera"]["move"] for s in p["shots"]], ["push", "pan-right", "rise", "pull"])
        self.assertEqual([s["in"] for s in p["shots"]], ["fade", "cut", "cut", "cut"])
        self.assertEqual([bool(s["fg"]) for s in p["shots"]], [True, False, False, True])
        self.assertTrue(all(s["subject"] and "small red fox" in s["subject"]["prompt"] for s in p["shots"]))
        self.assertNotIn("subject", [k for s in make.parse_brief("title: x\n- a\n")["shots"] for k in s if s[k]])
        c = make.parse_brief("character: a girl\n- Wide: a valley at dusk\n- Close: she waves (clip: a heron lands)\n")["shots"]
        self.assertNotIn("Wide", c[0]["plate"]); self.assertIn("wide view", c[0]["plate"]); self.assertIsNone(c[0]["clip"])
        self.assertNotIn("heron", c[1]["subject"]["prompt"]); self.assertEqual(c[1]["clip"]["prompt"], "a heron lands")
        self.assertGreater(c[1]["subject"]["h"], c[0]["subject"]["h"]); self.assertEqual(c[0]["light"], "dusk")
        L = make.parse_brief("character: a small girl in a raincoat holding a lantern\n- Wide: a valley at dusk, a stone bridge\n"
                             "- The girl walks onto the bridge, petals drifting\n- Close: she lifts the lantern (clip: a heron lands)\n")["shots"]
        for x in L: self.assertIn("a valley at dusk", x["plate"]); self.assertNotRegex(x["plate"].split(":", 1)[1], r"\b(girl|she|lantern)\b")
        self.assertIn("a heron lands", L[2]["plate"]); self.assertIn("no base or platform", make.SPRITE)   # the clip animates the plate
        q = make.parse_brief("seconds: 10\nA fox runs. It stops. It sleeps.")      # no bullets: sentences become beats
        self.assertEqual([s["seconds"] for s in q["shots"]], [3.3, 3.3, 3.4])

    def test_gaits_and_cast_clips(self):
        P = make.parse_brief("character: a small girl in a raincoat\n- Wide: a valley at dusk\n- The girl walks left along the bridge\n"
                             "- Wide: she runs across the field\n- Close: she lifts the lantern (act: lifts the lantern, hair moves)\n")
        w, r, a = P["shots"][1], P["shots"][2], P["shots"][3]
        self.assertEqual((w["subject"]["motion"], w["subject"]["dir"], w["subject"]["pace"]), ("walk", -1, .9))
        self.assertEqual((w["camera"]["move"], r["subject"]["motion"], r["camera"]["move"], r["subject"]["x"]), ("track", "run", "drift", .3))
        self.assertIsNone(a["subject"]); self.assertTrue(a["clip"]["cast"]); self.assertIn("small girl", a["plate"])
        self.assertNotIn("cast", P["shots"][0]["clip"] or {}); self.assertEqual(P["caps"]["video"], .42)
        self.assertEqual(make.check_plan(P), []); w["subject"]["pace"] = 0; self.assertIn("pace", make.check_plan(P)[0])

    def test_gait_sheet_keys_and_grid(self):
        def sheet(path, bad=False):    # 4x2 magenta sheet, one dark ellipse per cell (one crossing the cell edge when bad)
            from PIL import ImageDraw
            im = Image.new("RGB", (800, 400), (255, 0, 255)); d = ImageDraw.Draw(im)
            for i in range(8): x, y = i % 4 * 200 + 100, i // 4 * 200 + 100; d.ellipse([x - 40 - (100 if bad and i == 1 else 0), y - 60, x + 40, y + 70], fill=(60, 40, 40))
            im.save(path)
        class G(FakeGen):
            def image(self, tag, prompt, refs=(), size="16:9", **kw):
                FakeGen.calls.append((tag, prompt, [str(r) for r in refs]))
                if "sheet" in tag: sheet(self.out / f"{tag}.png"); return self.out / f"{tag}.png"
                return super().image(tag, prompt, refs, size)
        from filmkit.cut import cells
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(make, "Gen", G):
            sheet(tmp + "/b.png", True); self.assertTrue(any("touches" in x for x in cells.grid_ok(tmp + "/b.png")))
            sheet(tmp + "/g.png"); self.assertEqual(cells.grid_ok(tmp + "/g.png"), [])
            d = film(tmp, "title: T\nseconds: 8\ncharacter: a girl\n- Wide: a valley\n- The girl walks along the bridge\n"); FakeGen.calls.clear()
            with redirect_stdout(io.StringIO()): self.assertEqual(make.main([str(d), "--only", "keys"]), 0)
            c = json.loads((d / "manifest.json").read_text())["cycles"]["walk"]
            self.assertEqual(len(c["frames"]), 8); self.assertEqual(c["n"], 8); self.assertGreater(c["stride"], 0)
            self.assertTrue(all((d / x).is_file() and not x.startswith("/") for x in c["frames"]))
            self.assertNotIn("s2_subj_raw", [x[0] for x in FakeGen.calls]); self.assertIn("gait_walk_sheet", [x[0] for x in FakeGen.calls])

    def test_plan_stage_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = film(tmp); self.assertFalse((d / "shots/open.js").exists()); self.assertTrue((d / "brief.md").exists())
            for f in ("plan.json", "timeline.json", "manifest.json", "shots/s1.js", "shots/s4.js"):
                self.assertTrue((d / f).is_file(), f)
            self.assertEqual(json.loads((d / "manifest.json").read_text())["helpers"], ["particles", "look", "auto"])
            self.assertIn("_doc", json.loads((d / "plan.json").read_text()))
            (d / "shots/s2.js").write_text("// hand code\n")
            plan = json.loads((d / "plan.json").read_text()); plan["shots"][0]["camera"]["move"] = "pull"
            (d / "plan.json").write_text(json.dumps(plan)); m = json.loads((d / "manifest.json").read_text())
            m["extra"] = {"keep": 1}; (d / "manifest.json").write_text(json.dumps(m))
            with redirect_stdout(io.StringIO()): self.assertEqual(make.main([str(d), "--until", "plan"]), 0)
            self.assertEqual((d / "shots/s2.js").read_text(), "// hand code\n")
            self.assertIn('"pull"', (d / "shots/s1.js").read_text())     # untouched shot file follows plan.json
            self.assertEqual(json.loads((d / "manifest.json").read_text())["extra"], {"keep": 1})
            for f in d.rglob("*"):
                if f.is_file(): self.assertNotIn(str(ROOT), f.read_text(errors="ignore"), f)
            plan["shots"][1]["camera"]["move"] = "spin"; (d / "plan.json").write_text(json.dumps(plan))
            buf = io.StringIO()
            with redirect_stdout(buf): self.assertEqual(make.main([str(d), "--until", "plan"]), 1)
            self.assertIn("camera.move", buf.getvalue())

    def test_keys_with_mocked_gen(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(make, "Gen", FakeGen):
            d = film(tmp); FakeGen.calls.clear()
            with redirect_stdout(io.StringIO()): self.assertEqual(make.main([str(d), "--only", "keys"]), 0)
            m = json.loads((d / "manifest.json").read_text())["images"]
            self.assertEqual(len(m), 4 + 4 + 2); self.assertEqual(m["s1_subj"]["fy"], 1)
            self.assertTrue((d / "review/keys.jpg").is_file()); self.assertTrue((d / "art/s1_subj.png").is_file())
            with Image.open(d / "art/s1_subj.png") as im: self.assertEqual(im.mode, "RGBA")
            subj = [c for c in FakeGen.calls if c[0] == "s1_subj_raw"][0]
            self.assertIn("magenta", subj[1]); self.assertTrue(subj[2][0].endswith("char.png"))
            n = len(FakeGen.calls)
            with redirect_stdout(io.StringIO()): make.main([str(d), "--only", "keys"])
            self.assertEqual(len(FakeGen.calls), n)                                   # idempotent: nothing re-generated
            (d / "art/s1_subj.png").unlink()                              # delete a bad png: redone from scratch
            with redirect_stdout(io.StringIO()): make.main([str(d), "--only", "keys"])
            self.assertEqual([c[0] for c in FakeGen.calls[n:]], ["s1_subj_raw"])

    def test_render_refused_past_cap_and_rerun_is_up_to_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = film(tmp); (d / "out").mkdir(exist_ok=True); (d / "out/renders.log").write_text("a\nb\n")
            ns = argparse.Namespace(force_render=False)
            ok, msg = make.s_render(d, make.load_plan(d), ns); self.assertFalse(ok); self.assertIn("renders used", msg)
            (d / "out/film.mp4").write_bytes(b"x")                # a re-run of plan must not make the film look stale
            with redirect_stdout(io.StringIO()): self.assertEqual(make.main([str(d), "--until", "plan"]), 0)
            ok, msg = make.s_render(d, make.load_plan(d), ns); self.assertTrue(ok); self.assertIn("skipped", msg)

    def test_clip_refused_past_video_cap(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(make, "Gen", FakeGen):
            d = film(tmp); p = make.load_plan(d); p["shots"][0]["clip"] = {"prompt": "it moves", "seconds": 4}
            (d / "art").mkdir(exist_ok=True); Image.new("RGB", (64, 36)).save(d / "art/s1_plate.png")
            (d / "cost.log").write_text("x\tveo3.1-fast\t0.30\tdone\ny\tgpt-image-2\t0.05\tdone\n")  # .30 + .14 > .40
            ok, msg = make.s_clips(d, p, None); self.assertFalse(ok); self.assertIn("refused", msg)
            self.assertEqual(make.spend(d), (0.05, 0.30))

    @unittest.skipIf(env.playwright() is None, "playwright not resolvable (set PW)")
    def test_sheet_from_placeholders_and_art(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(make, "Gen", FakeGen):
            d = film(tmp, "title: T\nseconds: 4\ncharacter: a fox\n- one\n- two\n")
            def sheet(*args):
                with redirect_stdout(io.StringIO()): self.assertEqual(make.main([str(d), *args]), 0)
                with Image.open(d / "review/sheet.jpg") as im: return ImageStat.Stat(im.convert("L"))
            st = sheet("--only", "sheet")                                  # no art at all: placeholders
            self.assertFalse((d / "art/s1_plate.png").exists()); self.assertGreater(st.mean[0], 30)
            self.assertGreater(st.stddev[0], 8)
            plan = json.loads((d / "plan.json").read_text())               # a prop: an extra keyed sprite that rises
            plan["shots"][0]["props"] = [{"name": "lamp", "prompt": "a paper lamp", "x": .3, "y": .5, "h": .1, "motion": "rise"}]
            (d / "plan.json").write_text(json.dumps(plan))
            st = sheet("--from", "plan", "--until", "sheet")               # with art
            self.assertEqual(json.loads((d / "manifest.json").read_text())["images"]["s1_lamp"]["fy"], .5)
            self.assertIn('"name": "lamp"', (d / "shots/s1.js").read_text())
            self.assertIn("s1_plate", (d / "manifest.json").read_text()); self.assertGreater(st.mean[0], 30)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=s=320x180:r=24:d=2",
                            "-pix_fmt", "yuv420p", str(d / "art/s1_clip.mp4")], check=True)       # the clip branch of auto.js
            m = json.loads((d / "manifest.json").read_text()); m["clips"]["s1_clip"] = {"file": "art/s1_clip.mp4", "fps": 24}
            (d / "manifest.json").write_text(json.dumps(m)); self.assertGreater(sheet("--only", "sheet").stddev[0], 8)

class Gen(unittest.TestCase):
    class Prov:
        def submit_image(self, *a): return "t"
        submit_video = submit_image
        def poll(self, t): return "done", "http://x/y", 0.01

    def test_inflight_marker(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(genmod.requests, "get") as g:
            g.return_value.content = b"png"; gn = genmod.Gen(provider=self.Prov(), out=tmp)
            mark = pathlib.Path(tmp) / "k.png.inflight"; mark.write_text("")
            with self.assertRaisesRegex(RuntimeError, "already in flight"): gn.image("k", "p")
            self.assertFalse((pathlib.Path(tmp) / "k.png").exists())                  # nothing was submitted or paid
            mark.unlink(); self.assertTrue(gn.image("k", "p").exists()); self.assertFalse(mark.exists())

    def test_cap_video(self):
        with tempfile.TemporaryDirectory() as tmp:
            gn = genmod.Gen(provider=self.Prov(), out=tmp, cap_video=0.2)
            (pathlib.Path(tmp) / "cost.log").write_text("a\tveo3.1-fast\t0.14\tdone\nb\tgpt-image-2\t5\tdone\n")
            with self.assertRaisesRegex(RuntimeError, "video cap"):
                gn.video("v", "p", image="x.png", model="veo3.1-fast")

class Tiles(unittest.TestCase):
    def test_small_tile_one_frame(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp); fr = np.full((64, 270, 480), 100, np.uint8)
            fr[30, 100:112, 200:212] = 255                                             # a 12 px tile, one frame
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "480x270",
                            "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p",
                            str(tmp / "v.mp4")], input=fr.tobytes(), check=True)
            (tmp / "t.json").write_text(json.dumps({"shots": [{"id": "a", "start": 0, "end": 64 / 30}]}))
            whole = pops.analyse(str(tmp / "v.mp4"), str(tmp / "t.json"))["flags"]
            tiled = pops.analyse(str(tmp / "v.mp4"), str(tmp / "t.json"), tiles=8)["flags"]
            self.assertEqual(whole, []); self.assertTrue(any(abs(f["frame"] - 30) <= 1 for f in tiled), tiled)

class Env(unittest.TestCase):
    def test_playwright_found_without_pw(self):
        if env.playwright() is None: self.skipTest("no playwright on this machine")
        r = subprocess.run([sys.executable, "-c", "from filmkit import env; print(env.playwright())"], cwd=ROOT,
                           capture_output=True, text=True, env={k: v for k, v in os.environ.items() if k != "PW"})
        self.assertNotEqual(r.stdout.strip(), "None", r.stderr)

if __name__ == "__main__":
    unittest.main()
