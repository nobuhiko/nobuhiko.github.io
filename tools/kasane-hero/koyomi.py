#!/usr/bin/env python3
"""紹介ページの最初の画面(写真で埋まるこよみ)の写真を、小さく切り出す。

元の写真は Unsplash(Unsplash License)。置き場は crop.py と同じ stock-kids、出典は kasane-diary の
store-assets/screenshots/kids/credits.md。並ぶ順と気温は kasane-diary/index.html の PAST・NEXT に書いてある。
使い方: python3 tools/kasane-hero/koyomi.py <stock-kids のフォルダ>
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps

OUT = Path(__file__).resolve().parents[2] / "kasane-diary" / "img" / "koyomi"
SIZE = (300, 345)
# ファイル: 切るときに残す中心の位置(横, 縦)。人は頭から足まで入る所に合わせる
PHOTOS = {
    "q-06": (.5, .5), "c-03": (.5, .6), "p-02": (.5, .6), "q-01": (.5, .5),
    "q-21": (.5, .6), "q-12": (.5, .5), "p-01": (.5, .5),
    "c-10": (.5, .8), "q-05": (.5, .8), "q-09": (.5, .5),
    "q-04": (.5, .5), "q-13": (.5, .7), "q-02": (.5, .5), "c-04": (.5, .5),
    "q-14": (.5, .7), "q-08": (.5, 1), "c-02": (.5, .5),
    "p-07": (.5, .6), "q-22": (.5, .7), "q-23": (.5, .5), "c-01": (.5, .5),
}
# 子ども。顔と表情が見える所を大きく切る: (中心の横, 中心の縦, 幅)。どれも元の写真に対する割合
FACES = {
    "k-02": (.5, .38, .8), "k-03": (.5, .66, .8), "a-16": (.57, .47, .62), "a-20": (.53, .5, .75),
    "h-03": (.52, .42, .8), "k-08": (.5, .75, .75), "h-10": (.5, .5, .6), "h-07": (.45, .38, .85),
    "h-11": (.5, .55, .7), "h-04": (.4, .4, .8), "h-08": (.5, .36, .8), "g-07": (.5, .5, .9), "h-14": (.5, .47, .6),
}
TODAY = ("bd-02", .54, .435, .7)  # きょうのマスに入る 1 枚。大きく出るので大きく切る


def face(src: Path, name: str, cx: float, cy: float, width: float, size: tuple[int, int]) -> Image.Image:
    im = ImageOps.exif_transpose(Image.open(src / f"{name}.jpg")).convert("RGB")
    w = width * im.width
    h = w * size[1] / size[0]
    x = min(max(cx * im.width - w / 2, 0), im.width - w)
    y = min(max(cy * im.height - h / 2, 0), im.height - h)
    return im.crop((round(x), round(y), round(x + w), round(y + h))).resize(size, Image.LANCZOS)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, center in PHOTOS.items():
        im = ImageOps.exif_transpose(Image.open(Path(sys.argv[1]) / f"{name}.jpg")).convert("RGB")
        ImageOps.fit(im, SIZE, Image.LANCZOS, centering=center).save(OUT / f"{name}.webp", "WEBP", quality=74, method=6)
    src = Path(sys.argv[1])
    for name, (cx, cy, width) in FACES.items():
        face(src, name, cx, cy, width, SIZE).save(OUT / f"{name}.webp", "WEBP", quality=74, method=6)
    face(src, *TODAY, (520, 598)).save(OUT / "today.webp", "WEBP", quality=78, method=6)


if __name__ == "__main__":
    main()
