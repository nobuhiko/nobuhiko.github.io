#!/usr/bin/env python3
"""ページの頭・パンくず・足を、parts/ の 1 つの型から入れる(2027-01-01)。

かさね日記の紹介ページ・記事・プライバシーポリシー・データの削除で、頭と足と色がばらばらだった(本人 2027-01-01
「見た目バラバラがもうダメ」「1 本正しい形があって、そこからズレない」)。ページの側には頭と足を書かない。

ページには印だけを置く。印と印のあいだは、この道具が毎回書き直す(手で直しても消える):
    <!-- part:header product=kasane en=../en/kasane-diary/ -->…<!-- /part -->
    <!-- part:crumbs product=eccube title="AIO プラグイン" -->…<!-- /part -->   (空白の入る名前は " " で囲む)
    <!-- part:footer product=kasane -->…<!-- /part -->
- product=: どの製品のページか(tools/build-parts.py の PRODUCTS の名前)。トップや特商法には付けない
- en=: 英語のページがあるときだけ、その場所
頭と足の見た目は assets/chrome.css。ページの CSS からは変えられないように、字も色も幅もそこで決めてある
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
# 製品: 名前、置き場、その製品の規約類(足の 3 行目に出る)。足の 1 行目は、この順で全製品
PRODUCTS = {
    "kasane": ("かさね日記", "kasane-diary/", [("プライバシーポリシー", "kasane-diary/privacy.html"), ("データの削除について", "kasane-diary/delete.html")]),
    "tabiehon": ("たびえほん", "tabiehon/", [("プライバシーポリシー", "tabiehon/privacy.html"), ("データの削除について", "tabiehon/delete.html")]),
    "kirerumae": ("きれるまえ", "https://kirerumae.com/", []),
    "noremamo": ("のれまも", "noremamo/", [("利用規約", "noremamo/terms.html")]),
    "eccube": ("EC-CUBE プラグイン", "ec-cube/", []),
    "seaslug": ("世界のウミウシ", "https://seaslug.world/", []),
}
LEGAL = [("特定商取引法に基づく表記", "tokushoho.html")]


def rel(page: Path, target: str) -> str:
    """そのページから見た場所。外のサイトはそのまま。"""
    if "://" in target:
        return target
    r = os.path.relpath(ROOT / target, page.parent).replace(os.sep, "/")
    if target == "" or target.endswith("/"):
        return "./" if r == "." else r + "/"
    return r if r.startswith(".") else "./" + r


def render(page: Path, name: str, args: str) -> str:
    """印に書いた文字(product=… en=… title=…)から作る。"""
    return render_opts(page, name, {k: v.strip('"') for k, v in re.findall(r'(\w+)(?:=("[^"]*"|\S+))?', args)})


def render_opts(page: Path, name: str, opts: dict) -> str:
    prod = PRODUCTS.get(opts.get("product", ""))
    text = (PARTS / f"{name}.html").read_text(encoding="utf-8").rstrip("\n")
    link = lambda pairs: "".join(f'<a href="{rel(page, u)}">{n}</a>' for n, u in pairs)
    if name == "header":
        product = f'<span class="sep" aria-hidden="true">›</span><a href="{rel(page, prod[1])}">{prod[0]}</a>' if prod else ""
    elif name == "crumbs":
        product = f'<li><a href="{rel(page, prod[1])}">{prod[0]}</a></li>' if prod else ""
    else:
        product = ""
    en = f'<a href="{opts["en"]}" hreflang="en" lang="en">English</a>' if "en" in opts else ""
    return (text.replace("{root}", rel(page, "")).replace("{product}", product).replace("{en}", en)
            .replace("{products}", link((n, u) for n, u, _ in PRODUCTS.values()))
            .replace("{legal}", link(LEGAL + (prod[2] if prod else [])))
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
