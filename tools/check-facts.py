#!/usr/bin/env python3
"""facts/plugins.json(事実の正本)と、道具が作らないファイルを突き合わせる。コミットのときに走る(.githooks/pre-commit)。

見るもの:
- 書かないと決めた言い方(never)が残っていないか
- サイトの全ページに、全ページで書かないと決めた言い方(site.never)が残っていないか(外すページは site.skip)
- 日本語のページに、英語のページへ飛ぶリンク(site.never_href)が無いか
- sitemap.xml に載っている日本語のページに、ほかのページからの入口(リンク)が 1 本以上あるか
- 頭・パンくず・足が、parts/ の型から作ったものと同じか(tools/build-parts.py の作り直し忘れ)。型を使うページに、手書きの頭や足が無いか
- 読むページ(記事・規約)の HTML と Markdown 版、llms.txt の「記事と規約」の節、トップの「読みもの」の自分の記事が、content/ の Markdown から作ったものと同じか(tools/build-pages.py の作り直し忘れ、手での直し)
- 見えるパンくずと、構造化データのパンくずが同じか
- のれまもの値段として、正本に無い金額が書かれていないか
- noremamo/ のページが、いまの原稿と正本から作ったものと同じか(作り直し忘れ)
直すのは正本か、そのファイル。使い方: python3 tools/check-facts.py
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FACTS = json.loads((ROOT / "facts" / "plugins.json").read_text(encoding="utf-8"))
F = FACTS["noremamo"]
SITE = FACTS["site"]
# 全ページを見るときに入らない所(道具・ひな形・公開しないもの)
NOT_PAGES = (".git/", "node_modules/", "tools/", "facts/", ".wrangler/", ".tmp/")

# (ファイル, 見る範囲の始まりの行, 値段も見るか, 見逃す言い方)。範囲は、その行から次の同じ深さの見出しまで。None はファイル全体
# トップと llms.txt は、ほかの製品(買い切りで税込のプラグインなど)も載っているので、のれまもの所だけを見る
TARGETS = [
    ("noremamo/index.html", None, True, ()),
    ("noremamo/ec-cube-php/index.html", None, False, ()),
    # 利用規約 2 条の「開かなければ、その場でバックアップに戻します」は、前の文で主語が分かるので残す(規約の文は、規約のバージョンを進めずに変えない)
    ("noremamo/terms.html", None, False, ("開かなければ、その場で",)),
    ("tokushoho.html", None, False, ()),
    ("llms.txt", "## のれまも", True, ()),
    ("index.html", 'id="security"', False, ()),
]
# WordPress のページ(noremamo/wordpress/)と英語のページ(en/shisa/)の、のれまもの言い方と値段は、まだここに入れていない


# 手書きの HTML のまま、頭・パンくず・足だけを parts/ の型から入れるページ(紹介ページなど)。読むページ(記事・規約)は content/ の Markdown から丸ごと作るので、ここには入れない
KATA = ["index.html", "kasane-diary/index.html", "tabiehon/index.html", "ec-cube/index.html", "ec-cube/aio/index.html", "ec-cube/ai-assistant/index.html",
        "ec-cube/accounting-link/index.html", "ec-cube/guest/index.html", "ec-cube/refund-request/index.html",
        "en/index.html", "en/kasane-diary/index.html", "en/shisa/index.html", "404.html"]


def part(text: str, start):
    if start is None:
        return text
    i = text.find(start)
    if i < 0:
        return None
    if start.startswith("## "):
        j = text.find("\n## ", i + 1)
    else:
        j = text.find("</article>", i)
    return text[i:j if j > 0 else len(text)]


def orphans() -> list:
    """sitemap.xml の日本語のページのうち、ほかのページからリンクされていないもの(2027-01-01。記事を出したのに入口がトップの 1 か所だけだった)。"""
    base = "https://umiushi-lab.com"
    locs = re.findall(r"<loc>" + re.escape(base) + r"(/[^<]*)</loc>", (ROOT / "sitemap.xml").read_text(encoding="utf-8"))
    want = {p for p in locs if p != "/" and not p.startswith("/en/")}
    linked = {}
    for f in ROOT.rglob("*.html"):
        name = f.relative_to(ROOT).as_posix()
        if name.startswith(NOT_PAGES) or name.startswith("en/") or "/_src/" in name:
            continue
        here = "/" + name
        folder = here.rsplit("/", 1)[0] + "/"
        for h in re.findall(r'<a\b[^>]*\bhref="([^"#?]+)', f.read_text(encoding="utf-8")):
            if h.startswith(base):
                t = h[len(base):] or "/"
            elif "://" in h or h.startswith(("mailto:", "tel:")):
                continue
            else:
                parts = []
                for seg in ((h if h.startswith("/") else folder + h).split("/")):
                    if seg == "..":
                        if parts:
                            parts.pop()
                    elif seg not in ("", "."):
                        parts.append(seg)
                t = "/" + "/".join(parts) + ("/" if h.endswith("/") and parts else "")
            for w in (t, t.rstrip("/") + "/", t + "index.html"):
                linked.setdefault(w, set()).add(here)
    out = []
    for p in sorted(want):
        me = {p, p + "index.html", p.rstrip("/") + "/index.html"}
        if not (linked.get(p, set()) - me):
            out.append(f"{p.lstrip('/')}: ほかのページからの入口(リンク)が無い。トップの「読みもの」か、関係する製品のページから指す")
    return out


def crumbs() -> list:
    """見えるパンくずと、構造化データのパンくず(BreadcrumbList)が同じか(2027-01-01。8 枚で、構造化データにだけパンくずがあった)。
    Google は、読者に表示されない内容をマークアップしないように書いている。"""
    out = []
    for f in sorted(ROOT.rglob("*.html")):
        name = f.relative_to(ROOT).as_posix()
        if name.startswith(NOT_PAGES) or name.startswith("parts/") or "/_src/" in name:
            continue
        s = f.read_text(encoding="utf-8")
        m = re.search(r'<nav class="ul-crumbs".*?</nav>', s, re.S)
        seen = [re.sub(r"<[^>]+>", "", li).strip() for li in re.findall(r"<li[^>]*>(.*?)</li>", m.group(0), re.S)] if m else None
        data = None
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
            d = json.loads(block)
            for n in (d.get("@graph", [d]) if isinstance(d, dict) else d):
                if n.get("@type") == "BreadcrumbList":
                    data = [i.get("name") for i in n["itemListElement"]]
                    if len(data) < 2:
                        out.append(f"{name}: パンくずの構造化データは、項目が 2 つ以上要る")
        if seen != data:
            out.append(f"{name}: 見えるパンくず {seen} と、構造化データのパンくず {data} が違う")
    return out


def main() -> int:
    bad = []
    ok_yen = {f"{v:,}" for v in F["price"].values()}
    if F.get("offer"):
        ok_yen.add(f'{F["offer"]["price"]:,}')
    for name, start, prices, skip in TARGETS:
        f = ROOT / name
        body = part(f.read_text(encoding="utf-8"), start)
        if body is None:
            bad.append(f"{name}: 「{start}」が見つからない(見る範囲を tools/check-facts.py で直す)")
            continue
        for n in F["never"]:
            if n["text"] not in skip and n["text"] in body:
                bad.append(f"{name}: 「{n['text']}」が残っている。{n['why']}")
        if prices:
            for m in re.finditer(r"([0-9]{1,3}(?:,[0-9]{3})+|[0-9]+) ?円", body):
                if m.group(1) not in ok_yen:
                    bad.append(f"{name}: 正本に無い金額「{m.group(0)}」")
    # サイトの全ページ。上の TARGETS は「選んだページ」だけなので、決めた言い方がほかのページに残る(2026-12-30)。ここは「外すページ」を書く形
    pages = sorted(list(ROOT.rglob("*.html")) + list(ROOT.rglob("*.tpl")) + [ROOT / "llms.txt"])
    for f in pages:
        name = f.relative_to(ROOT).as_posix()
        if name.startswith(NOT_PAGES) or any(name.startswith(k) for k in SITE["skip"]):
            continue
        body = f.read_text(encoding="utf-8")
        for n in SITE["never"]:
            if n["text"] in body:
                bad.append(f"{name}: 「{n['text']}」が残っている。{n['why']}")
        for h in re.findall(r'<a\b[^>]*\bhref="([^"]+)"', body):
            for n in SITE.get("never_href", []):
                if n["text"] in h:
                    bad.append(f"{name}: リンク先「{h}」。{n['why']}")
    bad += orphans()
    bad += crumbs()
    # 頭・パンくず・足は parts/ の 1 つの型から(2027-01-01)。ページの側で手を入れたら、ここで落ちる
    import importlib.util
    spec = importlib.util.spec_from_file_location("build_parts", ROOT / "tools" / "build-parts.py")
    bp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bp)
    for p in bp.pages():
        name = p.relative_to(ROOT).as_posix()
        now = p.read_text(encoding="utf-8")
        if bp.build(p) != now:
            bad.append(f"{name}: 頭・パンくず・足が parts/ の型と違う。python3 tools/build-parts.py を回して git add する(直すのは parts/ の中)")
        outside = bp.MARK.sub("", now)
        for tag in ("<header", "<footer", 'class="crumbs"', 'class="ul-crumbs"'):
            if tag in outside:
                bad.append(f"{name}: 型の外に手書きの「{tag}」がある。頭・パンくず・足は parts/ から入れる")
    for name in KATA:
        if "<!-- part:" not in (ROOT / name).read_text(encoding="utf-8"):
            bad.append(f"{name}: 頭と足の印(<!-- part:… -->)が無い。このページは parts/ の型から作る")
    # 読むページ(記事・規約)は content/ の Markdown から作る(2027-01-01)。HTML を手で直したら、ここで落ちる
    spec = importlib.util.spec_from_file_location("build_pages", ROOT / "tools" / "build-pages.py")
    pg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pg)
    for page, out in pg.outputs().items():
        if not page.exists() or page.read_text(encoding="utf-8") != out:
            bad.append(f"{page.relative_to(ROOT).as_posix()}: content/ の Markdown から作ったものと違う。python3 tools/build-pages.py を回して git add する(直すのは content/ の Markdown。llms.txt の「記事と規約」の節と、トップの「読みもの」の印の中も、ここから作る)")
    before = {p: p.read_bytes() for p in (ROOT / "noremamo").rglob("index.html")}
    subprocess.run([sys.executable, str(ROOT / "tools" / "build-noremamo.py")], check=True, capture_output=True)
    for p, old in before.items():
        if p.read_bytes() != old:
            bad.append(f"{p.relative_to(ROOT)}: 原稿か正本が変わっていたので作り直した。git add してからもう一度コミットする")
    for b in bad:
        print("facts: " + b, file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
