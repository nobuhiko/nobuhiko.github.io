#!/usr/bin/env python3
"""ページの頭・パンくず・足を、parts/ の 1 つの型から入れる(2027-01-01)。

かさね日記の紹介ページ・記事・プライバシーポリシー・データの削除で、頭と足と色がばらばらだった(本人 2027-01-01
「見た目バラバラがもうダメ」「1 本正しい形があって、そこからズレない」)。ページの側には頭と足を書かない。

ページには印だけを置く。印と印のあいだは、この道具が毎回書き直す(手で直しても消える):
    <!-- part:kasane-header opt en=../en/kasane-diary/ -->…<!-- /part -->
    <!-- part:kasane-crumbs title=プライバシーポリシー -->…<!-- /part -->
    <!-- part:kasane-footer -->…<!-- /part -->
- opt: そのページの中を移動するリンク(できること・よくある質問)を出す。紹介ページだけ
- en=: 英語のページがあるときだけ、その場所
直すのは parts/ の中。使い方: python3 tools/build-parts.py   (tools/check-facts.py が、作り直し忘れを落とす)
"""
import datetime
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "parts"
MARK = re.compile(r"<!-- part:([a-z-]+)((?: [^>]*?)?) -->.*?<!-- /part -->", re.S)
# 製品ごとの置き場。頭と足の {k} は、ここへの相対の場所になる
HOME = {"kasane": "kasane-diary"}
OPT = {"kasane": '<a class="opt" href="#features">できること</a><a class="opt" href="#faq">よくある質問</a>'}


def rel(page: Path, target: str) -> str:
    r = os.path.relpath(ROOT / target, page.parent).replace(os.sep, "/")
    return "./" if r == "." else r + "/"


def render(page: Path, name: str, args: str) -> str:
    product = name.split("-")[0]
    opts = dict(a.split("=", 1) if "=" in a else (a, "") for a in args.split())
    text = (PARTS / f"{name}.html").read_text(encoding="utf-8").rstrip("\n")
    en = f'<a href="{opts["en"]}" hreflang="en" lang="en">English</a>' if "en" in opts else ""
    return (text.replace("{k}", rel(page, HOME[product])).replace("{root}", rel(page, "."))
            .replace("{opt}", OPT[product] if "opt" in opts else "").replace("{en}", en)
            .replace("{title}", opts.get("title", "")).replace("{year}", str(datetime.date.today().year)))


def build(page: Path) -> str:
    src = page.read_text(encoding="utf-8")
    return MARK.sub(lambda m: f"<!-- part:{m.group(1)}{m.group(2)} -->\n{render(page, m.group(1), m.group(2))}\n<!-- /part -->", src)


def pages() -> list:
    return sorted(p for p in ROOT.rglob("*.html") if "<!-- part:" in p.read_text(encoding="utf-8", errors="ignore")
                  and not p.relative_to(ROOT).as_posix().startswith(("tools/", "node_modules/", ".git/", "parts/")))


def main() -> int:
    changed = []
    for p in pages():
        new = build(p)
        if new != p.read_text(encoding="utf-8"):
            p.write_text(new, encoding="utf-8")
            changed.append(p.relative_to(ROOT).as_posix())
    for c in changed:
        print("parts: 書き直した " + c)
    return 0


if __name__ == "__main__":
    sys.exit(main())
