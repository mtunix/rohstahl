"""Reads and writes .TGA textures, and makes pictures that a browser can show."""

import struct
import zlib
from pathlib import Path


def png_from_tga(file: Path) -> bytes:
    """Reads an uncompressed .TGA with 24 or 32 bits per pixel. Transparency is left out."""
    data = file.read_bytes()
    name_length, _, kind = data[:3]
    width, height, depth, flags = struct.unpack_from("<HHBB", data, 12)
    if kind != 2 or depth not in (24, 32):
        raise ValueError(f"{file} is not an uncompressed true-colour .TGA")

    size = depth // 8
    start = 18 + name_length
    pixels = data[start : start + width * height * size]
    colours = bytearray(width * height * 3)
    for channel in range(3):  # blue, green, red becomes red, green, blue
        colours[channel::3] = pixels[2 - channel :: size]

    rows = [colours[i : i + width * 3] for i in range(0, len(colours), width * 3)]
    top_row_first = flags & 0x20
    if not top_row_first:
        rows.reverse()
    return _png(width, height, rows)


def save_tga(pixels, file: Path):
    """Uncompressed, 24 bits: a short header, then blue, green, red from the bottom row up.

    `pixels` is a numpy array of whole numbers: height x width x red, green, blue.
    """
    height, width, _ = pixels.shape
    header = struct.pack("<3B9xHHBB", 0, 0, 2, width, height, 24, 0)
    file.write_bytes(header + pixels[::-1, :, ::-1].tobytes())


def save_webp(pixels, file: Path):
    """Without any loss, and about a third smaller than .PNG. `pixels` as for `save_tga`. Needs Pillow."""
    from PIL import Image  # only here, because the pack is built without it

    Image.fromarray(pixels).save(file, lossless=True, quality=100, method=6)


def _png(width: int, height: int, rows: list[bytes]) -> bytes:
    def block(name: bytes, content: bytes) -> bytes:
        return struct.pack(">I", len(content)) + name + content + struct.pack(">I", zlib.crc32(name + content))

    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    picture = zlib.compress(b"".join(b"\0" + bytes(row) for row in rows), 9)
    return b"\x89PNG\r\n\x1a\n" + block(b"IHDR", header) + block(b"IDAT", picture) + block(b"IEND", b"")
