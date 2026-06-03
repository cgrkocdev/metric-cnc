# Medya dosyalarını ekleme

Site yalnızca **CNC / torna / freze / lazer kesim** konulu stok fotoğraflar (Unsplash + Pexels) ve bunlardan üretilmiş videolar kullanıyor.

```bash
python3 scripts/download-media.py   # fotoğraf + videoları yeniden indirir/üretir
python3 scripts/generate-media.py   # yalnızca yerel gradyan yedek (internetsiz)
```

Kendi atölye görselleriniz için aynı dosya adlarının üzerine yazmanız yeterli.

## Fotoğraflar (`assets/images/`)

| Dosya | Önerilen boyut | Kullanım |
|-------|----------------|----------|
| `hero-poster.webp` | 1920×1080 | Hero arka plan poster |
| `sektor-*.webp` (4 adet) | 500×340 | Sektör kartları |
| `galeri-01` … `06.webp` | 600×400 | Galeri |
| `hakkimizda.webp` | 560×420 | Hakkımızda |
| `uretim-poster.webp` | 1280×800 | Üretim videosu poster |

**İpucu:** [Squoosh](https://squoosh.app) ile WebP, kalite ~75 — dosya başına genelde 40–120 KB.

## Videolar (`assets/videos/`)

| Dosya | Önerilen | Not |
|-------|----------|-----|
| `hero.mp4` | 8–15 sn, sessiz, ≤3 MB, 1280px genişlik | Otomatik döngü |
| `uretim.mp4` | 15–60 sn, ≤5 MB | Kontrollü oynatma |

```bash
# Örnek sıkıştırma (ffmpeg)
ffmpeg -i ham.mp4 -t 10 -an -vf scale=1280:-2 -c:v libx264 -crf 28 hero.mp4
```

## Toplu indirme (isteğe bağlı)

İnternet erişimi olan ortamda: `bash scripts/fetch-media.sh`
