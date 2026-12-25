#!/usr/bin/env python3
"""紹介ページの最初の画面(写真で埋まるこよみ)の写真を、小さく切り出す。

写真はどれも Adobe Stock の takke_mei さん(通常ライセンス、2026-12-25)。元の大きい写真は git に入れない。
並ぶ順と気温は kasane-diary/index.html の PAST・NEXT に書いてある。
使い方: python3 tools/kasane-hero/koyomi.py <AdobeStock_番号.jpeg のフォルダ>
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps

OUT = Path(__file__).resolve().parents[2] / "kasane-diary" / "img" / "koyomi"
SIZE = (300, 345)
# 顔と表情が見える所を大きく切る: (中心の横, 中心の縦, 幅)。どれも元の写真に対する割合
THIS_YEAR = {
    "84262019": (.41, .36, .44), "85876052": (.55, .55, .45), "84261165": (.36, .55, .5),
    "85969796": (.45, .5, .58), "86583570": (.55, .5, .58),
    "82864968": (.45, .5, .58), "83771729": (.5, .55, .52), "85543247": (.48, .5, .58),
    "87384050": (.5, .5, .58),
    "83655045": (.7, .55, .42), "85874638": (.38, .45, .42), "81835116": (.5, .5, .58), "81932151": (.38, .5, .58),
    "83596642": (.62, .5, .58), "83677435": (.625, .5, .45), "84456856": (.66, .5, .5), "87276396": (.64, .5, .58),
}
LAST_YEAR = {"86582216": (.33, .62, .45), "83990212": (.51, .5, .45), "83677682": (.7, .5, .58), "83505436": (.48, .6, .5), "84456706": (.49, .6, .42)}
TODAY = ("86872157", .54, .6, .5)  # きょうのマスに入る 1 枚。大きく出るので大きく切る


def face(file: Path, cx: float, cy: float, width: float, size: tuple[int, int]) -> Image.Image:
    im = ImageOps.exif_transpose(Image.open(file)).convert("RGB")
    w = min(width * im.width, im.height * size[0] / size[1])
    h = w * size[1] / size[0]
    x = min(max(cx * im.width - w / 2, 0), im.width - w)
    y = min(max(cy * im.height - h / 2, 0), im.height - h)
    return im.crop((round(x), round(y), round(x + w), round(y + h))).resize(size, Image.LANCZOS)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    src = Path(sys.argv[1])
    for name, cut in {**THIS_YEAR, **LAST_YEAR}.items():
        face(src / f"AdobeStock_{name}.jpeg", *cut, SIZE).save(OUT / f"{name}.webp", "WEBP", quality=78, method=6)
    face(src / f"AdobeStock_{TODAY[0]}.jpeg", *TODAY[1:], (520, 598)).save(OUT / "today.webp", "WEBP", quality=82, method=6)


if __name__ == "__main__":
    main()
