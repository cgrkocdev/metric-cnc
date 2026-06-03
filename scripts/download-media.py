#!/usr/bin/env python3
"""CNC makinesi odaklı stok fotoğraf ve video indirir (Unsplash + Pexels)."""
from __future__ import annotations

import os
import subprocess
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "assets", "images")
VID = os.path.join(ROOT, "assets", "videos")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"

# (kaynak, id, genişlik, yükseklik, açıklama)
CNC_PHOTOS = {
    # Hero — CNC freze tezgahı, iş parçası
    "hero-poster": (
        "pexels",
        "32845670",
        1920,
        1080,
        "CNC freze tezgahında işlenen metal parça",
    ),
    # Sektörler — hepsi CNC/talaşlı imalat
    "sektor-otomotiv": (
        "unsplash",
        "photo-1764114441097-6a475eca993d",
        800,
        540,
        "Torna tezgahı — otomotiv parça üretimi",
    ),
    "sektor-savunma": (
        "unsplash",
        "photo-1764114235916-74de69e6851f",
        800,
        540,
        "CNC lazer kesim — hassas metal işleme",
    ),
    "sektor-medikal": (
        "pexels",
        "32845668",
        800,
        540,
        "CNC kontrol paneli — hassas üretim",
    ),
    "sektor-beyaz-esya": (
        "unsplash",
        "photo-1776090188130-26c7253ff423",
        800,
        540,
        "Torna tezgahı — seri parça imalatı",
    ),
    "uretim-poster": (
        "unsplash",
        "photo-1764114235916-74de69e6851f",
        1280,
        800,
        "CNC lazer ile metal kesim",
    ),
    "galeri-01": (
        "pexels",
        "32845670",
        900,
        600,
        "CNC freze — tabla ve iş parçası",
    ),
    "galeri-02": (
        "unsplash",
        "photo-1776090188130-26c7253ff423",
        1000,
        500,
        "Atölyede torna tezgahı",
    ),
    "galeri-03": (
        "unsplash",
        "photo-1764114441097-6a475eca993d",
        900,
        600,
        "Torna tezgahı ve talaş",
    ),
    "galeri-04": (
        "unsplash",
        "photo-1764114235916-74de69e6851f",
        900,
        600,
        "CNC lazer kesim makinesi",
    ),
    "galeri-05": (
        "pexels",
        "32845668",
        900,
        600,
        "Operatör CNC tezgah kontrolünde",
    ),
    "galeri-06": (
        "unsplash",
        "photo-1776090188130-26c7253ff423",
        900,
        600,
        "Torna tezgahı detay",
    ),
    "hakkimizda": (
        "pexels",
        "32845668",
        840,
        630,
        "CNC operatörü ve üretim hattı",
    ),
}


def download_image(source: str, photo_id: str, w: int, h: int, dest: str) -> None:
    if source == "unsplash":
        url = (
            f"https://images.unsplash.com/{photo_id}"
            f"?auto=format&fit=crop&w={w}&h={h}&q=82&fm=jpg"
        )
    elif source == "pexels":
        url = (
            f"https://images.pexels.com/photos/{photo_id}/"
            f"pexels-photo-{photo_id}.jpeg?auto=compress&cs=tinysrgb&w={w}&h={h}"
        )
    else:
        raise ValueError(source)

    req = urllib.request.Request(url, headers={"User-Agent": UA})
    tmp = dest + ".part"
    with urllib.request.urlopen(req, timeout=90) as resp:
        data = resp.read()
    if len(data) < 8000:
        raise RuntimeError(f"İndirme başarısız ({len(data)} B): {url}")
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, dest)
    subprocess.run(
        ["sips", "-z", str(h), str(w), dest, "--out", dest],
        check=True,
        capture_output=True,
    )


def make_hero_video(poster: str, out: str) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loop",
            "1",
            "-i",
            poster,
            "-vf",
            (
                "scale=1280:720:force_original_aspect_ratio=increase,"
                "crop=1280:720,"
                "zoompan=z='min(zoom+0.0008,1.1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                "d=1:s=1280x720:fps=25"
            ),
            "-t",
            "12",
            "-an",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "26",
            "-preset",
            "fast",
            out,
        ],
        check=True,
        capture_output=True,
    )


def make_uretim_video(slides: list[str], out: str) -> None:
    list_path = os.path.join(VID, "_slides.txt")
    tmp_dir = os.path.join(VID, "_frames")
    os.makedirs(tmp_dir, exist_ok=True)

    for i, src in enumerate(slides):
        frame = os.path.join(tmp_dir, f"slide_{i:02d}.jpg")
        subprocess.run(
            ["sips", "-z", "720", "1280", src, "--out", frame],
            check=True,
            capture_output=True,
        )

    with open(list_path, "w") as f:
        for i in range(len(slides)):
            path = os.path.join(tmp_dir, f"slide_{i:02d}.jpg")
            f.write(f"file '{path}'\n")
            f.write("duration 3\n")
        last = os.path.join(tmp_dir, f"slide_{len(slides) - 1:02d}.jpg")
        f.write(f"file '{last}'\n")

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            list_path,
            "-vf",
            "scale=1280:720:force_original_aspect_ratio=decrease,"
            "pad=1280:720:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
            "-c:v",
            "libx264",
            "-crf",
            "26",
            "-preset",
            "fast",
            "-pix_fmt",
            "yuv420p",
            "-an",
            out,
        ],
        check=True,
        capture_output=True,
    )

    for name in os.listdir(tmp_dir):
        os.remove(os.path.join(tmp_dir, name))
    os.rmdir(tmp_dir)
    os.remove(list_path)


def main() -> None:
    os.makedirs(IMG, exist_ok=True)
    os.makedirs(VID, exist_ok=True)

    for name, (src, pid, w, h, _label) in CNC_PHOTOS.items():
        dest = os.path.join(IMG, f"{name}.jpg")
        print(f"→ {name}.jpg ({_label})")
        download_image(src, pid, w, h, dest)
        print(f"  ✓ {os.path.getsize(dest) // 1024} KB")

    hero = os.path.join(IMG, "hero-poster.jpg")
    print("→ hero.mp4")
    make_hero_video(hero, os.path.join(VID, "hero.mp4"))
    print(f"  ✓ {os.path.getsize(os.path.join(VID, 'hero.mp4')) // 1024} KB")

    slides = [
        os.path.join(IMG, "galeri-04.jpg"),  # lazer CNC
        os.path.join(IMG, "galeri-01.jpg"),  # freze
        os.path.join(IMG, "galeri-03.jpg"),  # torna
        os.path.join(IMG, "galeri-05.jpg"),  # operatör/CNC
    ]
    print("→ uretim.mp4")
    make_uretim_video(slides, os.path.join(VID, "uretim.mp4"))
    print(f"  ✓ {os.path.getsize(os.path.join(VID, 'uretim.mp4')) // 1024} KB")

    # Eski SVG / yer tutucu
    for f in os.listdir(IMG):
        if f.endswith(".svg"):
            os.remove(os.path.join(IMG, f))

    probe = os.path.join(IMG, "_probe")
    if os.path.isdir(probe):
        for f in os.listdir(probe):
            os.remove(os.path.join(probe, f))
        os.rmdir(probe)

    total = sum(
        os.path.getsize(os.path.join(r, f))
        for r, _, files in os.walk(os.path.join(ROOT, "assets"))
        for f in files
    )
    print(f"\nToplam assets: {total // 1024} KB (yalnızca CNC görselleri)")


if __name__ == "__main__":
    main()
