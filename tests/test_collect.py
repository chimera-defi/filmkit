import os, subprocess, sys, tempfile, unittest
from PIL import Image
from filmkit.gen import chatgpt

class Collect(unittest.TestCase):
    def run_collect(self, img, opaque=False):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "in.png"); img.save(src)
            c = subprocess.run([sys.executable, chatgpt.COLLECT, "--src", src, "--name", "s.png", "--out", os.path.join(d, "out")],
                               capture_output=True, text=True)
            self.assertEqual(c.returncode, 0, c.stderr)
            self.assertTrue(os.path.exists(os.path.join(d, "out", "s.png")))
            return chatgpt.collect_label(c.stdout, opaque=opaque)

    def test_default_collector_is_in_the_kit(self):
        self.assertTrue(os.path.exists(chatgpt.COLLECT) or os.environ.get("CHATGPT_COLLECT"))

    def test_inbox_discovery_is_case_insensitive(self):
        from filmkit.gen import collect
        with tempfile.TemporaryDirectory() as d:
            for n in ("a.PNG", "b.JPG", "c.webp", "notes.txt"):
                open(os.path.join(d, n), "wb").write(b"x")
            found = sorted(os.path.basename(f) for f in collect.inbox_pngs(d))
            self.assertEqual(found, ["a.PNG", "b.JPG", "c.webp"])

    def test_cutout_passes_and_plate_reads_opaque(self):
        cut = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); cut.paste((200, 50, 50, 255), (8, 8, 24, 24))
        self.assertEqual(self.run_collect(cut), ("(64, 64)", "PASS"))
        plate = Image.new("RGBA", (64, 64), (90, 120, 160, 255))
        self.assertEqual(self.run_collect(plate)[1], "HAZE")
        self.assertIn("OPAQUE", self.run_collect(plate, opaque=True)[1])

if __name__ == "__main__": unittest.main()
