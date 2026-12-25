#!/usr/bin/env python3
"""紹介ページの最初の画面(写真で埋まるこよみ)の写真を、小さく切り出す。

- 今年(6〜15 日): Adobe Stock の takke_mei さんの写真 10 枚(通常ライセンス、2026-12-25)。元の大きい写真は git に入れない
- 去年の土日(半透明): Unsplash(Unsplash License)。出典は kasane-diary の store-assets/screenshots/kids/credits.md
並ぶ順と気温は kasane-diary/index.html の PAST・NEXT に書いてある。
使い方: python3 tools/kasane-hero/koyomi.py <AdobeStock_番号.jpeg のフォルダ> <stock-kids のフォルダ>
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps

OUT = Path(__file__).resolve().parents[2] / "kasane-diary" / "img" / "koyomi"
SIZE = (300, 345)
# 顔と表情が見える所を大きく切る: (中心の横, 中心の縦, 幅)。どれも元の写真に対する割合
ADOBE = {
    "86872157": (.55, .6, .5), "85969796": (.45, .5, .58), "86583570": (.55, .5, .58),
    "82864968": (.45, .5, .58), "83771729": (.5, .55, .52), "85543247": (.48, .5, .58),
    "86893913": (.5, .5, .58), "81835116": (.5, .5, .58), "87384050": (.5, .5, .58),
}
LAST_YEAR = {"h-11": (.5, .55, .7), "h-07": (.45, .38, .85), "h-08": (.5, .36, .8), "h-04": (.4, .4, .8), "h-14": (.5, .47, .6)}
TODAY = ("86893917", .5, .5, .58)  # きょうのマスに入る 1 枚。大きく出るので大きく切る


def face(file: Path, cx: float, cy: float, width: float, size: tuple[int, int]) -> Image.Image:
    im = ImageOps.exif_transpose(Image.open(file)).convert("RGB")
    w = min(width * im.width, im.height * size[0] / size[1])
    h = w * size[1] / size[0]
    x = min(max(cx * im.width - w / 2, 0), im.width - w)
    y = min(max(cy * im.height - h / 2, 0), im.height - h)
    return im.crop((round(x), round(y), round(x + w), round(y + h))).resize(size, Image.LANCZOS)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    adobe, kids = Path(sys.argv[1]), Path(sys.argv[2])
    for name, cut in ADOBE.items():
        face(adobe / f"AdobeStock_{name}.jpeg", *cut, SIZE).save(OUT / f"{name}.webp", "WEBP", quality=78, method=6)
    for name, cut in LAST_YEAR.items():
        face(kids / f"{name}.jpg", *cut, SIZE).save(OUT / f"{name}.webp", "WEBP", quality=74, method=6)
    face(adobe / f"AdobeStock_{TODAY[0]}.jpeg", *TODAY[1:], (520, 598)).save(OUT / "today.webp", "WEBP", quality=82, method=6)


if __name__ == "__main__":
    main()
