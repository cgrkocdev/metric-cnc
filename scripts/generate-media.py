#!/usr/bin/env python3
"""Yerel örnek fotoğraf ve video üretir (ağ gerektirmez)."""
from __future__ import annotations

import os
import subprocess
import struct
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "assets", "images")
VID = os.path.join(ROOT, "assets", "videos")


def write_jpeg(path: str, w: int, h: int, base: tuple[int, int, int], accent: tuple[int, int, int]) -> None:
    """Minimal RGB JPEG (stdlib only)."""
    import io

    def line(y: int) -> bytes:
        row = bytearray()
        for x in range(w):
            t = x / max(w - 1, 1)
            u = y / max(h - 1, 1)
            r = int(base[0] + accent[0] * t * 0.6 + accent[0] * u * 0.2)
            g = int(base[1] + accent[1] * t * 0.5 + accent[1] * u * 0.25)
            b = int(base[2] + accent[2] * (1 - t) * 0.4)
            row += bytes([max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b))])
        return bytes([0]) + row

    # Use sips via PPM on macOS — faster quality
    ppm = path + ".ppm"
    with open(ppm, "wb") as f:
        f.write(f"P6\n{w} {h}\n255\n".encode())
        for y in range(h):
            f.write(line(y)[1:])  # skip filter byte
    subprocess.run(["sips", "-s", "format", "jpeg", ppm, "--out", path], check=True, capture_output=True)
    os.remove(ppm)


def write_png(path: str, w: int, h: int, base: tuple[int, int, int], accent: tuple[int, int, int]) -> None:
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        for x in range(w):
            t, u = x / max(w - 1, 1), y / max(h - 1, 1)
            r = int(base[0] + accent[0] * t * 0.7)
            g = int(base[1] + accent[1] * u * 0.6)
            b = int(base[2] + accent[2] * (1 - t) * 0.5)
            raw += bytes([max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b))])

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def make_videos() -> None:
    os.makedirs(VID, exist_ok=True)
    hero = os.path.join(VID, "hero.mp4")
    uretim = os.path.join(VID, "uretim.mp4")
    poster = os.path.join(IMG, "hero-poster.jpg")
    cmd_hero = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", poster,
        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
        "-t", "8", "-pix_fmt", "yuv420p",
        "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
        "-c:v", "libx264", "-crf", "28", "-preset", "fast",
        "-c:a", "aac", "-shortest",
        hero,
    ]
    subprocess.run(cmd_hero, check=True, capture_output=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", hero, "-t", "12", "-c", "copy", uretim,
        ],
        check=True,
        capture_output=True,
    )


def main() -> None:
    os.makedirs(IMG, exist_ok=True)
    palette = {
        "hero-poster": ((12, 17, 24), (232, 93, 42), 1920, 1080),
        "sektor-otomotiv": ((18, 26, 36), (91, 141, 239), 500, 340),
        "sektor-savunma": ((14, 22, 32), (180, 90, 50), 500, 340),
        "sektor-medikal": ((16, 28, 38), (80, 200, 180), 500, 340),
        "sektor-beyaz-esya": ((20, 24, 30), (200, 200, 210), 500, 340),
        "uretim-poster": ((12, 17, 24), (232, 93, 42), 1280, 800),
        "galeri-01": ((22, 32, 44), (232, 93, 42), 600, 400),
        "galeri-02": ((18, 28, 40), (91, 141, 239), 800, 400),
        "galeri-03": ((16, 24, 34), (200, 120, 60), 600, 400),
        "galeri-04": ((14, 20, 30), (100, 180, 220), 600, 400),
        "galeri-05": ((20, 30, 42), (232, 93, 42), 600, 400),
        "galeri-06": ((12, 18, 28), (140, 160, 200), 600, 400),
        "hakkimizda": ((14, 22, 32), (232, 93, 42), 560, 420),
    }
    for name, (base, accent, w, h) in palette.items():
        write_jpeg(os.path.join(IMG, f"{name}.jpg"), w, h, base, accent)
        print(f"✓ {name}.jpg")

    make_videos()
    for f in ("hero.mp4", "uretim.mp4"):
        p = os.path.join(VID, f)
        print(f"✓ {f} ({os.path.getsize(p) // 1024} KB)")


if __name__ == "__main__":
    main()
