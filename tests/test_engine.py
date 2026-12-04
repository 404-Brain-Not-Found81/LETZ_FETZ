"""Tests der Engine (ohne GUI).  Start:  python -m unittest discover -s tests -v"""
from __future__ import annotations

import hashlib
import io
import os
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from letz_fetz import config as C                                   # noqa: E402
from letz_fetz import quality as Q                                  # noqa: E402
from letz_fetz.batch import build_jobs, run_batch, summarize        # noqa: E402
from letz_fetz.compressor import choose                             # noqa: E402
from letz_fetz.files import list_images, plan_outputs               # noqa: E402
from letz_fetz.imaging import ladder_for, load_source, prepare      # noqa: E402
from letz_fetz.processor import process_job, threads_per_job        # noqa: E402
from letz_fetz.progress import EtaEstimator, format_bytes, format_duration  # noqa: E402


def photo(w: int = 640, h: int = 420, seed: int = 3) -> Image.Image:
    """Fotoähnliches Testbild: weiche Verläufe, Kanten und feine Textur."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    base = np.stack([
        120 + 90 * np.sin(x / 47.0) * np.cos(y / 61.0),
        110 + 80 * np.cos(x / 29.0 + y / 83.0),
        100 + 70 * np.sin((x + y) / 55.0),
    ], axis=-1)
    base[(x - w * 0.6) ** 2 + (y - h * 0.45) ** 2 < (h * 0.22) ** 2] += 60
    noise = rng.normal(0, 9, (h, w, 3)).astype(np.float32)
    k = np.ones(3, np.float32) / 3
    noise = np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 1, noise)
    return Image.fromarray(np.clip(base + noise, 0, 255).astype(np.uint8), "RGB")


def sha(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


class QualityTests(unittest.TestCase):
    def test_identical_is_one(self):
        im = photo()
        self.assertAlmostEqual(Q.Reference(im).ssim(im), 1.0, places=6)

    def test_opencv_equals_numpy(self):
        rng = np.random.default_rng(1)
        x = rng.integers(0, 256, (300, 333), dtype=np.uint8)
        y = np.clip(x.astype(int) + rng.integers(-25, 25, x.shape), 0, 255).astype(np.uint8)
        fast = Q.ssim_plane(x, y)
        saved, Q.cv2 = Q.cv2, None
        try:
            slow = Q.ssim_plane(x, y)
        finally:
            Q.cv2 = saved
        self.assertAlmostEqual(fast, slow, places=5)

    def test_monotone_in_jpeg_quality(self):
        im = photo()
        ref = Q.Reference(im)
        vals = []
        for q in (95, 80, 60, 40):
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=q)
            vals.append(ref.ssim(Image.open(io.BytesIO(buf.getvalue()))))
        self.assertEqual(vals, sorted(vals, reverse=True))

    def test_estimate_jpeg_quality(self):
        for q in (60, 75, 90, 95):
            buf = io.BytesIO()
            photo(200, 150).save(buf, "JPEG", quality=q)
            est = Q.estimate_jpeg_quality(Image.open(io.BytesIO(buf.getvalue())))
            self.assertLessEqual(abs(est - q), 1, (q, est))


class SearchTests(unittest.TestCase):
    def test_matches_brute_force(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "a.jpg")
            photo().save(path, quality=95)
            src = load_source(path)
            p = prepare(src, "JPEG", transpose=False)
            rungs = ladder_for("JPEG", p, src)
            ref = Q.Reference(p.image)
            sizes = [len(r.encode()) for r in rungs]
            ssims = [ref.ssim(Image.open(io.BytesIO(r.encode()))) for r in rungs]
            for level in C.COMPRESSION_LEVELS:
                T = int(src.file_size * (100 - level) / 100)
                fit = [i for i, s in enumerate(sizes) if s <= T]
                i_star = fit[0] if fit else len(rungs) - 1
                if ssims[i_star] >= C.SSIM_GUARD:
                    expected = i_star
                else:
                    expected = max(j for j in range(i_star) if ssims[j] >= C.SSIM_GUARD)
                for threads in (1, 3):
                    got = choose(rungs, T, ref, C.SSIM_GUARD, threads=threads)
                    self.assertEqual(got.index, expected, (level, threads))
                    self.assertGreaterEqual(got.ssim, C.SSIM_GUARD)


class FileTests(unittest.TestCase):
    def test_plan_outputs_collisions_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, C.OUTPUT_DIR_NAME)
            os.makedirs(out)
            open(os.path.join(out, "c.webp"), "wb").close()          # Altbestand
            srcs = [os.path.join(d, n) for n in ("bild.png", "bild.JPG", "c.png")]
            dst = [os.path.basename(p) for p in plan_outputs(srcs, out, C.MODE_CONVERT, "webp")]
            self.assertEqual(dst, ["bild_png.webp", "bild_jpg.webp", "c_2.webp"])
            dst2 = [os.path.basename(p) for p in plan_outputs(srcs, out, C.MODE_COMPRESS, None)]
            self.assertEqual(dst2, ["bild.png", "bild.JPG", "c.png"])

    def test_list_images_by_mode(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ("b10.png", "b2.jpg", "x.bmp", "y.txt"):
                open(os.path.join(d, n), "wb").close()
            os.makedirs(os.path.join(d, C.OUTPUT_DIR_NAME))
            files, skipped = list_images(d, C.MODE_COMPRESS)
            self.assertEqual([os.path.basename(f) for f in files], ["b2.jpg", "b10.png"])
            self.assertEqual(skipped, 1)
            files, skipped = list_images(d, C.MODE_CONVERT)
            self.assertEqual(len(files), 3)


class ProcessTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        self.out = os.path.join(self.d, C.OUTPUT_DIR_NAME)
        os.makedirs(self.out)

    def tearDown(self):
        self.tmp.cleanup()

    def run_job(self, src, mode, level=None, target=None, threads=1):
        dst = plan_outputs([src], self.out, mode, target)[0]
        return process_job(dict(src=src, dst=dst, mode=mode, level=level, target=target, threads=threads))

    def test_compress_levels_keep_quality_and_original(self):
        src = os.path.join(self.d, "foto.jpg")
        photo(900, 600).save(src, quality=95)
        before = sha(src)
        for level in C.COMPRESSION_LEVELS:
            r = self.run_job(src, C.MODE_COMPRESS, level=level)
            self.assertTrue(r["ok"], r["error"])
            self.assertGreaterEqual(r["ssim"], C.SSIM_GUARD)
            self.assertLessEqual(r["out_bytes"], r["in_bytes"])
            if r["reached"]:
                self.assertLessEqual(r["out_bytes"], r["target_bytes"])
            with Image.open(r["dst"]) as im:
                self.assertEqual(im.format, "JPEG")
                self.assertEqual(im.size, (900, 600))             # Auflösung bleibt erhalten
        self.assertEqual(sha(src), before)                         # Original unverändert

    def test_compress_png_and_webp(self):
        for name, kw in (("p.png", {}), ("w.webp", {"lossless": True})):
            src = os.path.join(self.d, name)
            photo().save(src, **kw)
            r = self.run_job(src, C.MODE_COMPRESS, level=50)
            self.assertTrue(r["ok"], r["error"])
            self.assertGreaterEqual(r["ssim"], C.SSIM_GUARD)
            self.assertTrue(r["dst"].endswith(os.path.splitext(name)[1]))

    def test_convert_all_targets(self):
        src = os.path.join(self.d, "logo.png")
        rgba = photo(300, 200).convert("RGBA")
        a = np.asarray(rgba).copy()
        a[:40, :, 3] = 0
        Image.fromarray(a, "RGBA").save(src)
        expect = {"png": "PNG", "webp": "WEBP", "jpeg": "JPEG", "jpg": "JPEG"}
        for fmt, codec in expect.items():
            r = self.run_job(src, C.MODE_CONVERT, target=fmt)
            self.assertTrue(r["ok"], r["error"])
            self.assertTrue(r["dst"].endswith("." + fmt))
            with Image.open(r["dst"]) as im:
                self.assertEqual(im.format, codec)
                if codec == "JPEG":
                    self.assertEqual(im.mode, "RGB")
                    self.assertEqual(im.getpixel((5, 5)), (255, 255, 255))   # Transparenz -> Weiß
                else:                                                         # verlustfrei inkl. Alpha
                    self.assertTrue(np.array_equal(np.asarray(im.convert("RGBA"))[..., 3], a[..., 3]))

    def test_same_codec_conversion_is_bytewise_copy(self):
        src = os.path.join(self.d, "f.jpg")
        photo().save(src, quality=90)
        r = self.run_job(src, C.MODE_CONVERT, target="jpeg")
        self.assertTrue(r["dst"].endswith(".jpeg"))
        self.assertEqual(sha(r["dst"]), sha(src))

    def test_both_mode(self):
        src = os.path.join(self.d, "g.png")
        photo().save(src)
        r = self.run_job(src, C.MODE_BOTH, level=50, target="webp")
        self.assertTrue(r["ok"], r["error"])
        self.assertTrue(r["reached"])
        self.assertLessEqual(r["out_bytes"], r["target_bytes"])
        self.assertGreaterEqual(r["ssim"], C.SSIM_GUARD)
        with Image.open(r["dst"]) as im:
            self.assertEqual(im.format, "WEBP")
        # 80 %: entweder Ziel erreicht oder der Qualitätsschutz hat begrenzt – nie Qualität < Schutzgrenze
        r = self.run_job(src, C.MODE_BOTH, level=80, target="webp")
        self.assertTrue(r["reached"] or r["guard_limited"])
        self.assertGreaterEqual(r["ssim"], C.SSIM_GUARD)

    def test_exif_orientation_applied_on_format_change(self):
        src = os.path.join(self.d, "rot.jpg")
        im = photo(320, 200)
        exif = Image.Exif()
        exif[0x0112] = 6
        im.save(src, quality=92, exif=exif)
        r = self.run_job(src, C.MODE_CONVERT, target="png")
        with Image.open(r["dst"]) as out:
            self.assertEqual(out.size, (200, 320))
            self.assertIn(out.getexif().get(0x0112, 1), (1, None))

    def test_16bit_gray_is_scaled_not_clipped(self):
        src = os.path.join(self.d, "g16.png")
        arr = np.full((64, 64), 40000, dtype=np.uint16)
        Image.fromarray(arr).save(src)
        r = self.run_job(src, C.MODE_CONVERT, target="jpg")
        self.assertTrue(r["ok"], r["error"])
        with Image.open(r["dst"]) as out:
            self.assertAlmostEqual(np.asarray(out.convert("L")).mean(), 40000 / 256, delta=2)

    def test_broken_file_reports_error(self):
        src = os.path.join(self.d, "kaputt.png")
        with open(src, "wb") as fh:
            fh.write(b"\x89PNG\r\n\x1a\n kaputt")
        r = self.run_job(src, C.MODE_COMPRESS, level=20)
        self.assertFalse(r["ok"])
        self.assertTrue(r["error"])


class BatchTests(unittest.TestCase):
    def test_parallel_batch(self):
        with tempfile.TemporaryDirectory() as d:
            for i in range(4):
                photo(300, 200, seed=i).save(os.path.join(d, f"b{i}.png"))
            files, _ = list_images(d, C.MODE_BOTH)
            out_dir, jobs = build_jobs(files, d, C.MODE_BOTH, 50, "jpg", workers=2)
            results = []
            self.assertTrue(run_batch(jobs, 2, results.append))
            s = summarize(results, len(jobs))
            self.assertEqual(s["done"], 4)
            self.assertEqual(sorted(os.listdir(out_dir)), [f"b{i}.jpg" for i in range(4)])
            self.assertEqual(len(os.listdir(d)), 5)                  # Originale + Ausgabeordner


class SmallTests(unittest.TestCase):
    def test_threads(self):
        threads, workers = C.detect_threads()
        self.assertEqual(workers, max(1, threads - 1))
        self.assertEqual(threads_per_job(15, 3), 5)
        self.assertEqual(threads_per_job(15, 100), 1)

    def test_eta(self):
        t = [0.0]
        eta = EtaEstimator(1000, clock=lambda: t[0])
        self.assertIsNone(eta.remaining())
        t[0] = 10.0
        eta.add(250)                                   # 25 px/s -> 750 px Rest = 30 s
        self.assertAlmostEqual(eta.remaining(), 30.0)
        t[0] = 15.0
        self.assertAlmostEqual(eta.remaining(), 25.0)  # läuft live herunter
        self.assertEqual(format_duration(3725), "1:02:05")
        self.assertEqual(format_bytes(1536), "1,5 KB")


if __name__ == "__main__":
    unittest.main()
