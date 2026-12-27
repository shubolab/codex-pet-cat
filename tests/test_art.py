"""Extra checks for maintainers with Pillow installed."""

import importlib.util
from pathlib import Path
import sys
import unittest

if importlib.util.find_spec("PIL"):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    from PIL import Image, ImageChops, ImageStat
    from previews import CATS, DELAYS, NAMES, OUT, matte, sequence


@unittest.skipUnless(importlib.util.find_spec("PIL"), "requires Pillow")
class ArtTests(unittest.TestCase):
    def test_lineup_matches_packages(self):
        self.assertEqual(CATS, ("yiyi", "xiaomi", "yaoling"))
        with Image.open(OUT / "cats.gif") as animation:
            self.assertEqual(animation.size, (240 * len(CATS), 260))
            # Compare the opaque fur in the first pose, ignoring the backdrop and captions.
            first = animation.convert("RGB")
            for i, cat in enumerate(CATS):
                with self.subTest(cat=cat):
                    cell = sequence(cat)[0][0]
                    x = 24 + 240 * i
                    panel = first.crop((x, 10, x + cell.width, 10 + cell.height))
                    mask = cell.getchannel("A").point(lambda a: 255 if a == 255 else 0)
                    self.assertIsNotNone(mask.getbbox())
                    diff = ImageChops.difference(cell.convert("RGB"), panel)
                    self.assertLess(max(ImageStat.Stat(diff, mask).mean), 5.0)

    def test_decoded_files_and_individual_previews(self):
        for cat in CATS:
            rows = sequence(cat)
            self.assertEqual([len(row) for row in rows], [6, 8, 8, 4, 5, 8, 6, 6, 6, 16])
            for state, frames, delays in zip(NAMES, rows, DELAYS):
                with (
                    self.subTest(cat=cat, state=state),
                    Image.open(OUT / cat / (state + ".gif")) as gif,
                ):
                    self.assertEqual(gif.size, (192, 208))
                    self.assertEqual(gif.n_frames, len(frames))
                    self.assertEqual(gif.info["loop"], 0)
                    for i, frame in enumerate(frames):
                        gif.seek(i)
                        self.assertEqual(gif.info["duration"], delays[i])
                        # GIF has at most 256 colours. Allow small quantization errors.
                        diff = ImageChops.difference(matte(frame), gif.convert("RGB"))
                        self.assertLess(max(ImageStat.Stat(diff).mean), 2.0)

    def test_combined_loops(self):
        for cat in CATS:
            with Image.open(OUT / cat / "all.gif") as animation:
                self.assertEqual(animation.n_frames, 73)
            with Image.open(OUT / cat / "idle-jump-idle.gif") as animation:
                self.assertEqual(animation.n_frames, 17)
        with Image.open(OUT / "cats.gif") as animation:
            self.assertEqual(animation.n_frames, 73)
            self.assertEqual(animation.info["loop"], 0)
