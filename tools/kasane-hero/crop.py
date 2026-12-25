#!/usr/bin/env python3
"""かさね日記の紹介ページの「気温でさがす」(気温ごとに並ぶ子ども。顔の見えるもの)の写真を切り出す。

元の写真は Unsplash(Unsplash License)。git には入れていない。置き場は Mac の photo-app/.tmp/stock-kids/、
出典は kasane-diary の store-assets/screenshots/kids/credits.md と、下の PHOTOS。
どの子も同じ大きさ・同じ足元の高さで、まん中に来るように切る。
使い方: python3 tools/kasane-hero/crop.py <stock-kids のフォルダ>
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps

OUT = Path(__file__).resolve().parents[2] / "kasane-diary" / "img"
W, H = 720, 1200
# 気温: (ファイル, 体のまん中の x, 頭の上の y, 足元の y)。どれも元の写真に対する割合
PHOTOS = {
    31: ("d-07", .45, .25, .75),  # unsplash.com/photos/sABlta5ZPHA omid armin
    27: ("a-01", .51, .23, .97),  # SS9xo2JMNLM Rameez Remy
    23: ("bd-03", .50, .24, 1),  # hJhtO8DKcpQ Suresh Chavan
    17: ("a-16", .56, .29, .93),  # hfE0uj1mOnA Kyle Nieber
    13: ("h-10", .50, .32, .79),  # ld8Thc2ryuQ Alessandro Rossi
    10: ("k-04", .36, .17, .80),  # R_NhXpEPoqc Jerry Wang
    6: ("h-14", .50, .25, .80),  # Qk3PajKjhls Christopher Luther
    0: ("h-05", .50, .35, .98),  # kikyJd2KtPo Jerry Wang
}
BODY, FOOT = .74, .93  # 体の高さと足元の位置(切り出した画像に対する割合)


def main() -> None:
    src = Path(sys.argv[1])
    for temp, (name, cx, top, foot) in PHOTOS.items():
        im = ImageOps.exif_transpose(Image.open(src / f"{name}.jpg")).convert("RGB")
        w, h = im.size
        half = min(cx, 1 - cx) * w
        ch = min((foot - top) * h / BODY, h, half * 2 * H / W)
        cw = ch * W / H
        x = cx * w - cw / 2
        y = min(max(foot * h - ch * FOOT, 0), h - ch)
        cut = im.crop((round(x), round(y), round(x + cw), round(y + ch))).resize((W, H), Image.LANCZOS)
        cut.save(OUT / f"kion-{temp:02d}.webp", "WEBP", quality=78, method=6)


if __name__ == "__main__":
    main()
