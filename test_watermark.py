import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image

SCRIPT = Path(__file__).with_name("watermark.py")


class CliTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.src = self.dir / "source.jpg"
        im = Image.new("RGB", (400, 300), "white")
        exif = Image.Exif()
        exif[315] = "synthetic-private-metadata"
        im.save(self.src, exif=exif)
        self.before = hashlib.sha256(self.src.read_bytes()).digest()

    def run_cli(self, output, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(self.src), str(output), *args],
            capture_output=True, text=True, timeout=15,
        )

    def test_watermark_location_and_metadata(self):
        output = self.dir / "new.png"
        run = self.run_cli(output, "--text", "Demo", "--corner", "bottom-right")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(hashlib.sha256(self.src.read_bytes()).digest(), self.before)
        with Image.open(output) as im:
            self.assertEqual(im.size, (400, 300))
            self.assertFalse(im.getexif())
            self.assertEqual(im.getpixel((12, 12)), (255, 255, 255, 255))
            self.assertLess(im.getpixel((376, 281))[0], 100)

    def test_existing_file_is_not_overwritten(self):
        output = self.dir / "exists.jpg"
        output.write_bytes(b"keep this")
        self.assertNotEqual(self.run_cli(output, "--text", "Test").returncode, 0)
        self.assertEqual(output.read_bytes(), b"keep this")

    def test_rejects_same_input_and_output(self):
        self.assertNotEqual(self.run_cli(self.src, "--text", "Test").returncode, 0)
        self.assertEqual(hashlib.sha256(self.src.read_bytes()).digest(), self.before)
