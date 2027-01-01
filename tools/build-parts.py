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
- abs: リンクを / から書く(404.html。どの深さの URL でも出るので、相対では書けない)
- lang=en: 英語のページ。型は同じで、文字と製品の一覧だけ英語のもの(下の LANG と PRODUCTS_EN)になる。日本語のページがあれば ja= でその場所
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


# 英語のページに出す製品(英語のページがあるものだけ)
PRODUCTS_EN = {
    "kasane": ("Kasane", "en/kasane-diary/", [("Privacy policy", "en/kasane-diary/privacy.html"), ("Deleting your data", "en/kasane-diary/delete.html")]),
    "noremamo": ("Noremamo", "en/shisa/", [("Terms of service (Japanese)", "noremamo/terms.html")]),
    "seaslug": ("SEASLUG.WORLD", "https://en.seaslug.world/", []),
}
# 言葉ごとの文字。nav と footnav は、その言葉のトップの中の場所
LANG = {
    "ja": dict(top="", site="うみうしラボ", navlabel="サイト", crumbslabel="パンくず", productslabel="プロダクト", copy="合同会社うみうしラボ",
               nav=[("プロダクト", "#products"), ("読みもの", "#yomimono"), ("会社", "#company")], footnav=[("読みもの", "#yomimono"), ("会社", "#company")],
               products=PRODUCTS, legal=LEGAL, other=("en", "English")),
    "en": dict(top="en/", site="Umiushi Lab", navlabel="Site", crumbslabel="Breadcrumb", productslabel="Products", copy="Umiushi Lab LLC",
               nav=[("Products", "#products"), ("Guides", "#guides"), ("Company", "#company")], footnav=[("Guides", "#guides"), ("Company", "#company")],
               products=PRODUCTS_EN, legal=[("Legal notice (Japanese)", "tokushoho.html")], other=("ja", "日本語")),
}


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
    L = LANG[opts.get("lang", "ja")]
    # abs: どの深さの URL でも出るページ(404.html)用。リンクを / から書く
    rel = (lambda _page, t: t if "://" in t else "/" + t) if "abs" in opts else globals()["rel"]
    prod = L["products"].get(opts.get("product", ""))
    text = (PARTS / f"{name}.html").read_text(encoding="utf-8").rstrip("\n")
    root = rel(page, L["top"])
    link = lambda pairs: "".join(f'<a href="{rel(page, u)}">{n}</a>' for n, u in pairs)
    here = lambda pairs: "".join(f'<a href="{root}{u}">{n}</a>' for n, u in pairs)
    if name == "header":
        product = f'<span class="sep" aria-hidden="true">›</span><a href="{rel(page, prod[1])}">{prod[0]}</a>' if prod else ""
    elif name == "crumbs":
        product = f'<li><a href="{rel(page, prod[1])}">{prod[0]}</a></li>' if prod else ""
    else:
        product = ""
    code, word = L["other"]
    other = f'<a href="{opts[code]}" hreflang="{code}" lang="{code}">{word}</a>' if code in opts else ""
    return (text.replace("{root}", root).replace("{top}", rel(page, "")).replace("{product}", product).replace("{other}", other)
            .replace("{site}", L["site"]).replace("{navlabel}", L["navlabel"]).replace("{crumbslabel}", L["crumbslabel"])
            .replace("{productslabel}", L["productslabel"]).replace("{copy}", L["copy"])
            .replace("{nav}", here(L["nav"])).replace("{footnav}", here(L["footnav"]))
            .replace("{products}", link((n, u) for n, u, _ in L["products"].values()))
            .replace("{legal}", link(L["legal"] + (prod[2] if prod else [])))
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
