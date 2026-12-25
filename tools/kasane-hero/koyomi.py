#!/usr/bin/env python3
"""紹介ページの最初の画面(1 日 1 枚の写真)の写真を、小さく切り出す。

元の写真は Unsplash(Unsplash License)。置き場は crop.py と同じ stock-kids、出典は kasane-diary の
store-assets/screenshots/kids/credits.md。並ぶ順と気温は kasane-diary/index.html の PAST に書いてある。
使い方: python3 tools/kasane-hero/koyomi.py <stock-kids のフォルダ>
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps

OUT = Path(__file__).resolve().parents[2] / "kasane-diary" / "img" / "koyomi"
SIZE = (300, 345)
TODAY = "f-06"  # きょうの 1 枚。4 マスぶんに出すので大きく切る
# ファイル: 切るときに残す中心の位置(横, 縦)。人は頭から足まで入る所に合わせる
PHOTOS = {
    "q-06": (.5, .5), "c-03": (.5, .6), "p-02": (.5, .6), "a-12": (.44, .9), "q-01": (.5, .5),
    "q-21": (.5, .6), "h-15": (.41, .7), "q-12": (.5, .5), "q-03": (.5, .5), "a-15": (.5, .7), "p-01": (.5, .5),
    "q-07": (.5, .8), "c-10": (.5, .8), "k-07": (.5, .5), "q-05": (.5, .8), "a-11": (.5, .9), "q-09": (.5, .5),
    "q-04": (.5, .5), "a-18": (.5, .9), "q-13": (.5, .7), "a-13": (.7, .6), "q-02": (.5, .5), "c-04": (.5, .5),
    "f-07": (.6, .5), "q-14": (.5, .7), "a-19": (.6, .5), "q-08": (.5, 1), "f-03": (.55, .6), "c-02": (.5, .5),
    "q-15": (.5, .6), "k-01": (.5, .4),
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, center in PHOTOS.items():
        im = ImageOps.exif_transpose(Image.open(Path(sys.argv[1]) / f"{name}.jpg")).convert("RGB")
        ImageOps.fit(im, SIZE, Image.LANCZOS, centering=center).save(OUT / f"{name}.webp", "WEBP", quality=74, method=6)
    im = ImageOps.exif_transpose(Image.open(Path(sys.argv[1]) / f"{TODAY}.jpg")).convert("RGB")
    ImageOps.fit(im, (600, 690), Image.LANCZOS).save(OUT / "today.webp", "WEBP", quality=78, method=6)


if __name__ == "__main__":
    main()
