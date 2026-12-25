#!/usr/bin/env python3
"""かさね日記の紹介ページの最初の画面(気温ごとに並ぶ後ろ姿)の写真を切り出す。

元の写真は Unsplash(Unsplash License)。git には入れていない。置き場は Mac の photo-app/.tmp/stock-kids/、
出典は kasane-diary の store-assets/screenshots/kids/credits.md と、下の PHOTOS。
どの子も同じ大きさ・同じ足元の高さで、まん中に来るように切る。
使い方: python3 tools/kasane-hero/crop.py <stock-kids のフォルダ>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

OUT = Path(__file__).resolve().parents[2] / "kasane-diary" / "img"
W, H = 720, 1200
# 気温: (ファイル, 体のまん中の x, 頭の上の y, 足元の y)。どれも元の写真に対する割合
PHOTOS = {
    31: ("e-05", .47, .23, .97),  # unsplash.com/photos/VGFAyCIK4PM Ricardo IV Tamayo
    27: ("e-02", .47, .16, .905),  # Hx_10GEu-40 Darwin Boaventura
    23: ("e-03", .50, .15, .90),  # WuW6Ho9ZsDM Palle Knudsen
    17: ("a-11", .49, .30, .99),  # EGYCFaITIyg Vitalii Khodzinskyi
    13: ("f-07", .61, .17, .93),  # 317TbKYRmEc Duc Van
    10: ("a-12", .44, .40, .94),  # JZ51o_-UOY8 Daiga Ellaby
    6: ("h-15", .41, .295, .89),  # 4qeOeR-zQxg Gabriel Tovar
    0: ("a-25", .42, .28, .90),  # JBWBOZf716Y Maciej Karoń
}
LOGO = {"f-07": [(446, 545), (540, 520), (528, 742), (446, 748)]}  # 切り出したあとの座標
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
        if name in LOGO:  # かばんのブランド名をぼかして消す(よその商標を最初の画面に出さない)
            mask = Image.new("L", cut.size, 0)
            ImageDraw.Draw(mask).polygon(LOGO[name], fill=255)
            cut.paste(cut.filter(ImageFilter.GaussianBlur(26)), (0, 0), mask.filter(ImageFilter.GaussianBlur(4)))
        cut.save(OUT / f"kion-{temp:02d}.webp", "WEBP", quality=78, method=6)


if __name__ == "__main__":
    main()
