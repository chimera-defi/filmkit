"""Offline tests for the Google Gemini image provider, routing, and models.json."""
import base64, json, os, pathlib, sys, tempfile, unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from filmkit.gen import gen as genmod
from filmkit.gen import google as gmod
from filmkit.gen import route

PNG_BYTES = b"\x89PNG\r\n\x1a\nfake-png-payload"


def _fake_reply(png=PNG_BYTES, mime="image/png"):
    return {
        "candidates": [{"content": {"parts": [{"inlineData": {"mimeType": mime, "data": base64.b64encode(png).decode()}}]}}],
        "usageMetadata": {"promptTokenCount": 12, "candidatesTokenCount": 1290},
    }


class GoogleProvider(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = pathlib.Path(self.tmp.name)
        (self.home / "secrets").mkdir()
        (self.home / "secrets/gemini_api_key").write_text("gem-secret-key-xyz\n"); (self.home / "secrets/gemini_api_key").chmod(0o600)
        self._env = mock.patch.dict(os.environ, {"HOME": str(self.home)}, clear=False)
        self._env.start()
        self.addCleanup(self._env.stop)
        os.environ.pop("GEN_API_KEY", None)
        os.environ.pop("GEN_PROVIDER", None)

    def test_load_key_reads_secrets_gemini(self):
        self.assertEqual(genmod.load_key("gemini"), "gem-secret-key-xyz")

    def test_submit_poll_refs_aspect_and_gen_image(self):
        ref = self.home / "ref.jpg"
        ref.write_bytes(b"\xff\xd8\xff\xe0refbytes")
        resp = mock.Mock(status_code=200)
        resp.json.return_value = _fake_reply()
        seen = {}

        def fake_post(url, headers=None, json=None, timeout=None):
            seen["url"] = url
            seen["headers"] = headers
            seen["body"] = json
            return resp

        out_dir = self.home / "art"
        with mock.patch.object(gmod.requests, "post", side_effect=fake_post), \
             mock.patch.object(genmod.requests, "get", side_effect=AssertionError("should not HTTP GET data URI")):
            gn = genmod.Gen(out=out_dir)
            dest = gn.image("bird", "a paper bird", refs=[ref], model="gemini-3.1-flash-image", size="1024x1024")

        self.assertEqual(dest, out_dir / "bird.png")
        self.assertEqual(dest.read_bytes(), PNG_BYTES)
        self.assertEqual(seen["url"], "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-image:generateContent")
        self.assertEqual(seen["headers"]["x-goog-api-key"], "gem-secret-key-xyz")
        parts = seen["body"]["contents"][0]["parts"]
        self.assertEqual(parts[0]["inlineData"]["mimeType"], "image/jpeg")
        self.assertEqual(base64.b64decode(parts[0]["inlineData"]["data"]), b"\xff\xd8\xff\xe0refbytes")
        self.assertEqual(parts[1], {"text": "a paper bird"})
        self.assertEqual(seen["body"]["generationConfig"]["imageConfig"]["aspectRatio"], "1:1")
        self.assertEqual(seen["body"]["generationConfig"]["responseModalities"], ["IMAGE"])
        log_lines = (self.home / "cost.log").read_text().splitlines()
        self.assertEqual(len(log_lines), 1)
        tag, model, cost, note = log_lines[0].split("\t")
        self.assertEqual((tag, model, float(cost)), ("bird", "gemini-3.1-flash-image", 0.04))
        self.assertIn("estimate", note)
        self.assertAlmostEqual(genmod.total_cost(self.home / "cost.log"), 0.04)

    def test_model_name_validated_before_posting(self):
        out = self.home / "bad_model_out"
        g = gmod.Gemini()
        with mock.patch.object(gmod.requests, "post", side_effect=AssertionError("must not POST")):
            with self.assertRaises(genmod.Refused):
                genmod.Gen(provider=g, out=out).image("k", "p", model="../other?x=1")
        self.assertFalse((out / "k.png.inflight").exists())

    def test_aspect_mapping(self):
        self.assertEqual(gmod._aspect("16:9"), "16:9")
        self.assertEqual(gmod._aspect("1024x1024"), "1:1")
        self.assertEqual(gmod._aspect("1920x1080"), "16:9")
        self.assertEqual(gmod._aspect("1200x900"), "4:3")
        self.assertIsNone(gmod._aspect("weird"))

    def test_oversized_size_returns_none_and_does_not_crash_submit(self):
        self.assertIsNone(gmod._aspect("1" * 400 + "x1"))
        self.assertIsNone(gmod._aspect("9" * 5000 + "x1"))
        resp = mock.Mock(status_code=200)
        resp.json.return_value = _fake_reply()
        seen = {}
        def fake_post(url, headers=None, json=None, timeout=None):
            seen["body"] = json
            return resp
        out = self.home / "huge_size_out"
        with mock.patch.object(gmod.requests, "post", side_effect=fake_post):
            dest = genmod.Gen(provider=gmod.Gemini(), out=out).image(
                "k", "p", model="gemini-3.1-flash-image", size="1" * 400 + "x1")
        self.assertEqual(dest.read_bytes(), PNG_BYTES)
        self.assertNotIn("imageConfig", seen["body"]["generationConfig"])

    def test_estimate_cost(self):
        self.assertEqual(gmod.estimate_cost("gemini-3.1-flash-image"), (0.04, "estimate"))
        self.assertEqual(gmod.estimate_cost("gemini-unknown-future"), (0.04, "estimate"))
        self.assertEqual(gmod.estimate_cost("gpt-image-2"), (0.0085, ""))

    def test_errors_redacted_and_video_refused(self):
        g = gmod.Gemini()
        r400 = mock.Mock(status_code=429, text="quota exceeded for gem-secret-key-xyz")
        with mock.patch.object(gmod.requests, "post", return_value=r400):
            with self.assertRaises(genmod.Refused) as ctx:
                genmod.Gen(provider=g, out=self.home / "o").image("k", "p", model="gemini-3.1-flash-image")
        self.assertNotIn("gem-secret-key-xyz", str(ctx.exception))
        self.assertIn("[REDACTED]", str(ctx.exception))
        self.assertFalse((self.home / "o/k.png.inflight").exists())

        r500 = mock.Mock(status_code=503, text="backend err gem-secret-key-xyz")
        with mock.patch.object(gmod.requests, "post", return_value=r500):
            with self.assertRaises(RuntimeError) as ctx5:
                g.submit_image("gemini-3.1-flash-image", "p", [], "1:1")
        self.assertNotIn("gem-secret-key-xyz", str(ctx5.exception))
        self.assertIn("[REDACTED]", str(ctx5.exception))

        r_empty = mock.Mock(status_code=200)
        r_empty.json.return_value = {"candidates": [{"content": {"parts": [{"text": "refused"}]}}]}
        with mock.patch.object(gmod.requests, "post", return_value=r_empty):
            with self.assertRaises(genmod.Refused):
                g.submit_image("gemini-3.1-flash-image", "p", [], "1:1")

        self.assertEqual(g.poll("missing"), ("failed", None, None))
        with self.assertRaises(genmod.Refused):
            genmod.Gen(provider=g, out=self.home / "o").video("v", "p", image="x.png", model="veo3.1-fast")
        self.assertFalse((self.home / "o/v.mp4.inflight").exists())

    def test_error_bodies_redact_the_key_before_truncating(self):
        key = "gem-secret-key-xyz"
        g = gmod.Gemini()
        for status, text, reply in (
            (500, "x" * 490 + key, None),
            (429, "x" * 490 + key, None),
            (200, None, {"candidates": [{"content": {"parts": [{"text": "x" * 200 + key}]}}]}),
        ):
            with self.subTest(status=status):
                resp = mock.Mock(status_code=status, text=text)
                if reply is not None:
                    resp.json.return_value = reply
                with mock.patch.object(gmod.requests, "post", return_value=resp):
                    with self.assertRaises((RuntimeError, gmod.Refused)) as ctx:
                        g.submit_image("gemini-3.1-flash-image", "p", [], "1:1")
                self.assertNotIn(key[:5], str(ctx.exception))
                self.assertIn("[REDACTED]", str(ctx.exception))

    def test_missing_reference_refused_without_posting_or_leaving_a_marker(self):
        out = self.home / "missing_ref_out"
        g = gmod.Gemini()
        with mock.patch.object(gmod.requests, "post", side_effect=AssertionError("must not POST")):
            with self.assertRaises(genmod.Refused):
                genmod.Gen(provider=g, out=out).image("k", "p", refs=[self.home / "nope.png"], model="gemini-3.1-flash-image")
        self.assertFalse((out / "k.png.inflight").exists())

    def test_empty_or_non_image_inline_body_rejected(self):
        bad = [
            ("whitespace-body", "image/png", "   "),
            ("invalid-body", "image/png", "!!!!"),
            ("text-mime", "text/plain", base64.b64encode(b"not an image").decode()),
            ("html-mime", "text/gem-secret-key-xyz", base64.b64encode(b"<html>").decode()),
        ]
        for label, mime, data in bad:
            with self.subTest(label), tempfile.TemporaryDirectory() as d:
                home = pathlib.Path(d); (home / "secrets").mkdir()
                (home / "secrets/gemini_api_key").write_text("gem-secret-key-xyz\n"); (home / "secrets/gemini_api_key").chmod(0o600)
                reply = {"candidates": [{"content": {"parts": [{"inlineData": {"mimeType": mime, "data": data}}]}}]}
                resp = mock.Mock(status_code=200)
                resp.json.return_value = reply
                out = home / "o"
                with mock.patch.dict(os.environ, {"HOME": str(home)}), \
                     mock.patch.object(gmod.requests, "post", return_value=resp):
                    g = gmod.Gemini()
                    with self.assertRaises(RuntimeError) as ctx:
                        genmod.Gen(provider=g, out=out).image("k", "p", model="gemini-3.1-flash-image")
                self.assertNotIsInstance(ctx.exception, genmod.Refused)
                self.assertNotIn("gem-secret-key-xyz", str(ctx.exception))
                self.assertFalse((out / "k.png").exists())
                self.assertTrue((out / "k.png.inflight").exists())

    def test_provider_selection(self):
        (self.home / "secrets/apimart_api_key").write_text("am-secret"); (self.home / "secrets/apimart_api_key").chmod(0o600)
        self.assertIsInstance(genmod.select_provider(), genmod.ApiMart)
        self.assertIsInstance(genmod.select_provider("gemini-2.5-flash-image"), gmod.Gemini)
        self.assertIsInstance(genmod.select_provider("nano-banana-pro-preview"), gmod.Gemini)
        with mock.patch.dict(os.environ, {"GEN_PROVIDER": "gemini"}):
            self.assertIsInstance(genmod.select_provider(), gmod.Gemini)
            resp = mock.Mock(status_code=200)
            resp.json.return_value = _fake_reply()
            with mock.patch.object(gmod.requests, "post", return_value=resp):
                out = genmod.Gen(out=self.home / "g").image("dflt", "a bird")
            self.assertEqual(out.read_bytes(), PNG_BYTES)
            self.assertIn("\tgemini-3.1-flash-image\t", (self.home / "g/cost.log").read_text())
        with mock.patch.dict(os.environ, {"GEN_PROVIDER": "bogus"}):
            with self.assertRaises(ValueError):
                genmod.select_provider()

    def test_models_json_and_route_skip_unmeasured(self):
        db = json.loads((ROOT / "filmkit/gen/models.json").read_text())
        names = ["gemini-2.5-flash-image", "gemini-3.1-flash-image", "gemini-3-pro-image",
                 "nano-banana-pro-preview", "gemini-3.1-flash-lite-image"]
        by_name = {m["model"]: m for m in db["image"]}
        for n in names:
            self.assertIn(n, by_name)
            self.assertIsNone(by_name[n]["quality"])
            self.assertEqual(by_name[n]["note"], "unmeasured")
        self.assertEqual(route.pick("image")["model"], "gpt-image-2")
        self.assertNotIn(route.pick("image", min_quality=0.0)["model"], names)
        self.assertTrue(any(r[0] == "gemini-3.1-flash-image" and r[1] is None for r in route.table("image")))

    def test_file_url_download(self):
        src = self.home / "local.png"
        src.write_bytes(PNG_BYTES)
        class FileProv:
            sync = True
            def submit_image(self, *a): return "t1"
            def poll(self, t): return "done", src.as_uri(), 0.04
        with mock.patch.object(genmod.requests, "get", side_effect=AssertionError("should not HTTP GET file://")):
            out = genmod.Gen(provider=FileProv(), out=self.home / "f").image("k", "p", model="m")
        self.assertEqual(out.read_bytes(), PNG_BYTES)


if __name__ == "__main__":
    unittest.main()
