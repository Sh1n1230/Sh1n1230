"""lowlighter/metrics が書き出した SVG を検証し、公開用に軽くしてから出力先へ置く。

使い方: python3 postprocess_metrics.py <入力ディレクトリ> <出力ディレクトリ> <ファイル名>...

- 検証: XML として読めること、ルートが <svg> であること、極端に小さくないこと。
  1 枚でも落ちたら何も書き出さずに失敗し、前回の画像を残す。
- 軽量化: classic に埋め込まれるアバターは 460px の PNG（約 150 KB）だが、
  表示は 20px なので、表示の 2 倍の 40px に縮める。
  ランナーに ImageMagick も Pillow も無いため、PNG のデコードとエンコードは標準ライブラリで行う。
  対応していない PNG の形式なら、縮めずにそのまま使う（警告だけ出す）。
"""

import base64
import re
import struct
import sys
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

MIN_BYTES = 2_000
AVATAR_PX = 40
# 1 チャンネルあたりのバイト数（ビット深度 8 のみ対応）
CHANNELS = {0: 1, 2: 3, 4: 2, 6: 4}


def validate(name: str, data: bytes) -> None:
    if len(data) < MIN_BYTES:
        raise ValueError(f"{name}: {len(data)} バイトしかない")
    root = ET.fromstring(data)
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError(f"{name}: ルート要素が svg ではない（{root.tag}）")


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def _decode_png(png: bytes):
    if png[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("PNG ではない")
    pos, idat, header = 8, b"", None
    while pos < len(png):
        (length,) = struct.unpack(">I", png[pos : pos + 4])
        kind = png[pos + 4 : pos + 8]
        body = png[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if kind == b"IHDR":
            header = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat += body
    width, height, depth, color, _, _, interlace = header
    if depth != 8 or color not in CHANNELS or interlace:
        raise ValueError(f"未対応の PNG（深度 {depth}、色 {color}、インターレース {interlace}）")
    bpp = CHANNELS[color]
    raw = zlib.decompress(idat)
    stride = width * bpp
    rows, prev, i = [], bytearray(stride), 0
    for _ in range(height):
        kind, line = raw[i], bytearray(raw[i + 1 : i + 1 + stride])
        i += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x - bpp] if x >= bpp else 0
            line[x] = (
                line[x]
                + (0, a, b, (a + b) // 2, _paeth(a, b, c))[kind]
            ) & 0xFF
        rows.append(line)
        prev = line
    return width, height, color, bpp, rows


def _encode_png(width: int, height: int, color: int, rows) -> bytes:
    def chunk(kind: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, color, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def shrink_png(png: bytes, size: int) -> bytes:
    """面積平均で size x size 以下に縮める（元が小さければそのまま返す）。"""
    width, height, color, bpp, rows = _decode_png(png)
    if width <= size and height <= size:
        return png
    scale = max(width, height) / size
    nw, nh = max(1, round(width / scale)), max(1, round(height / scale))
    out = []
    for oy in range(nh):
        y0, y1 = oy * height // nh, max(oy * height // nh + 1, (oy + 1) * height // nh)
        line = bytearray()
        for ox in range(nw):
            x0, x1 = ox * width // nw, max(ox * width // nw + 1, (ox + 1) * width // nw)
            n = (y1 - y0) * (x1 - x0)
            for ch in range(bpp):
                total = sum(rows[y][x * bpp + ch] for y in range(y0, y1) for x in range(x0, x1))
                line.append(total // n)
        out.append(line)
    return _encode_png(nw, nh, color, out)


def shrink_avatars(text: str) -> str:
    def replace(m: re.Match) -> str:
        try:
            small = shrink_png(base64.b64decode(m.group(1)), AVATAR_PX)
        except Exception as e:  # 縮められなくても公開は止めない
            print(f"::warning::アバターを縮めずに使う: {e}")
            return m.group(0)
        return 'class="avatar" src="data:image/png;base64,' + base64.b64encode(small).decode()

    return re.sub(r'class="avatar" src="data:image/png;base64,([A-Za-z0-9+/=]+)', replace, text)


def main() -> int:
    src, dst, names = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
    results = {}
    for name in names:
        data = (src / name).read_bytes()
        validate(name, data)
        out = shrink_avatars(data.decode("utf-8")).encode("utf-8")
        validate(name, out)
        results[name] = out
        print(f"{name}: {len(data):,} -> {len(out):,} バイト")
    for name, out in results.items():
        (dst / name).write_bytes(out)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print(f"::error::生成された SVG が不正なため公開しない: {e}")
        sys.exit(1)
