"""postprocess_metrics.py（SVG の検証とアバターの縮小）のテスト。"""

import base64
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import postprocess_metrics as pm  # noqa: E402


def make_png(width, height, color, scanlines, depth=8):
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, depth, color, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(scanlines))
        + chunk(b"IEND", b"")
    )


def solid_png(size, rgb):
    return make_png(size, size, 2, (b"\x00" + bytes(rgb) * size) * size)


def make_svg(body="", padding=3000):
    return f'<svg xmlns="http://www.w3.org/2000/svg"><!--{"x" * padding}-->{body}</svg>'.encode()


def avatar(png):
    return f'<image class="avatar" src="data:image/png;base64,{base64.b64encode(png).decode()}"/>'


class ValidateTest(unittest.TestCase):
    def test_accepts_svg(self):
        pm.validate("ok.svg", make_svg())

    def test_rejects_too_small(self):
        with self.assertRaises(ValueError):
            pm.validate("small.svg", make_svg(padding=0))

    def test_rejects_non_svg_root(self):
        with self.assertRaises(ValueError):
            pm.validate("html.svg", b"<html>" + b"x" * 3000 + b"</html>")

    def test_rejects_broken_xml(self):
        with self.assertRaises(pm.ET.ParseError):
            pm.validate("broken.svg", make_svg()[:-6])


class PngTest(unittest.TestCase):
    def test_decodes_every_filter_type(self):
        # 2x2 グレースケール。1 行目は [10, 20]、2 行目は [30, 50]。2 行目の各フィルタの差分は手計算した値
        encoded = {0: (30, 50), 1: (30, 20), 2: (20, 30), 3: (25, 25), 4: (20, 20)}
        for kind, line in encoded.items():
            with self.subTest(filter=kind):
                png = make_png(2, 2, 0, bytes([0, 10, 20, kind, *line]))
                rows = pm._decode_png(png)[4]
                self.assertEqual([list(r) for r in rows], [[10, 20], [30, 50]])

    def test_shrinks_and_keeps_color(self):
        small = pm.shrink_png(solid_png(100, (10, 120, 250)), 40)
        width, height, _, _, rows = pm._decode_png(small)
        self.assertEqual((width, height), (40, 40))
        self.assertTrue(all(bytes(r) == bytes((10, 120, 250)) * 40 for r in rows))

    def test_averages_area(self):
        png = make_png(2, 2, 0, bytes([0, 0, 100, 0, 100, 200]))
        self.assertEqual(list(pm._decode_png(pm.shrink_png(png, 1))[4][0]), [100])

    def test_keeps_small_image(self):
        png = solid_png(20, (1, 2, 3))
        self.assertEqual(pm.shrink_png(png, 40), png)


class AvatarTest(unittest.TestCase):
    def test_replaces_large_avatar(self):
        text = avatar(solid_png(100, (1, 2, 3)))
        self.assertNotEqual(pm.shrink_avatars(text), text)

    def test_keeps_unsupported_png(self):
        text = avatar(make_png(1, 1, 0, b"\x00\x00\x00", depth=16))
        self.assertEqual(pm.shrink_avatars(text), text)


class CommandTest(unittest.TestCase):
    def run_script(self, files, names):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp, "src"), Path(tmp, "dst")
            src.mkdir()
            dst.mkdir()
            for name, data in files.items():
                (src / name).write_bytes(data)
            result = subprocess.run(
                [sys.executable, "-I", str(SCRIPTS / "postprocess_metrics.py"), str(src), str(dst), *names],
                capture_output=True,
            )
            return result.returncode, sorted(p.name for p in dst.iterdir())

    def test_writes_all_files(self):
        self.assertEqual(
            self.run_script({"a.svg": make_svg(), "b.svg": make_svg()}, ["a.svg", "b.svg"]),
            (0, ["a.svg", "b.svg"]),
        )

    def test_writes_nothing_when_one_is_invalid(self):
        self.assertEqual(self.run_script({"a.svg": make_svg(), "b.svg": b""}, ["a.svg", "b.svg"]), (1, []))

    def test_writes_nothing_when_one_is_missing(self):
        self.assertEqual(self.run_script({"a.svg": make_svg()}, ["a.svg", "b.svg"]), (1, []))


if __name__ == "__main__":
    unittest.main()
