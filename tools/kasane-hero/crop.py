#!/usr/bin/env python3
"""かさね日記の紹介ページの「気温でさがす」(気温ごとに並ぶ、その日の服)の写真を切り出す。

写真は koyomi.py と同じ Adobe Stock の takke_mei さん(通常ライセンス、2026-12-25)。20℃ から 12℃ は、日付と気温もこよみとそろえる。
選んだ 1 枚は横に広がるので、体をまん中に置いて左右に余白を残す。
使い方: python3 tools/kasane-hero/crop.py <AdobeStock_番号.jpeg のフォルダ>
"""
import sys
from pathlib import Path

from koyomi import face

OUT = Path(__file__).resolve().parents[2] / "kasane-diary" / "img"
# 気温: (写真, 中心の横, 中心の縦, 幅)。どれも元の写真に対する割合
PHOTOS = {
    31: ("84456833", .45, .5, .5),
    27: ("87659910", .6, .52, .5),
    23: ("85181392", .62, .5, .5),
    20: ("86582216", .33, .62, .46),
    18: ("83990212", .51, .52, .46),
    16: ("84262019", .41, .47, .52),
    13: ("86583570", .51, .5, .55),
    12: ("85543247", .51, .5, .55),
    6: ("83655045", .66, .55, .5),
    1: ("87088161", .545, .62, .5),
}


def main() -> None:
    src = Path(sys.argv[1])
    for temp, (name, *cut) in PHOTOS.items():
        face(src / f"AdobeStock_{name}.jpeg", *cut, (1000, 1200)).save(OUT / f"kion-{temp:02d}.webp", "WEBP", quality=78, method=6)


if __name__ == "__main__":
    main()
