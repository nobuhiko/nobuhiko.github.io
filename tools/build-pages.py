#!/usr/bin/env python3
"""読むページ(記事・規約)を、content/ の Markdown から作る(2027-01-01)。

ページ 1 枚を丸ごと HTML で書くと、直すたびに頭・足・字・題名がずれて、どこまで直すかも毎回あいまいになった
(本人 2027-01-01「世界のウミウシは、ブログを markdown にしてビューワーで統一してるからズレない」)。
書くのは本文だけ。頭・パンくず・足・題名まわり・構造化データは、ここ(ビューワー)が付ける。

content/<どこか>.md の形:
    ---
    path: kasane-diary/photo-storage/index.html   出す場所(URL は変えない)
    kind: article | page                          article は記事(公開日が要る)。page は規約など
    schema: TechArticle(記事の構造化データの種類。無ければ Article)   headline: …(構造化データの題名。無ければ title と sub)
    og_title: …(無ければ title と sub)
    product: kasane                               tools/build-parts.py の PRODUCTS の名前。無ければ会社のページ
    title: …        sub: …(題名の 2 行目)      crumb: …(パンくずの短い名前)
    head_title: …(<title>。無ければ title)      description: …
    search: …(このページが答える検索の言葉)    image: …(OGP の絵)
    published: 2026-12-31    modified: 2027-01-01  en: en/…(英語のページがあるとき)
    lang: en(英語のページ。原稿は content/en/ に置く。頭・足・パンくず・構造化データの文字が英語になる)  ja: …(日本語のページがあるとき)
    ---
    本文(Markdown)。サイトの中へのリンクは / から書く(ページからの相対の場所に直して出す)

本文で使える形: 見出し(##・###。`## 見出し {#id}` で場所の名前)、段落、箇条書き、番号つき、表、リンク、強調、`コード`、``` で囲んだ枠、ボタン(`[文字](場所){.btn}`)、<br>、<time>。部品は下の BLOCKS。
部品を足すときは、BLOCKS と assets/doc.css に足す(ページの側に HTML や CSS を書かない)。
    yomimono: EC-CUBE(記事だけ。トップの「読みもの」で並ぶ行の名前。無ければ製品の名前)

1 枚の Markdown から出るもの(2027-01-01。本人「構造化と AI が読みやすい、が一番大事」):
- 人が見るページ(HTML)。path の場所
- AI が読むページ(Markdown)。同じ場所の .md(…/photo-storage/index.html → …/photo-storage.md、…/privacy.html → …/privacy.md)。
  頭に題名・説明・元のページの URL・日付を付け、部品(:::app など)はふつうの Markdown に直す。HTML の頭から <link rel="alternate" type="text/markdown"> で指す
- llms.txt の「記事と規約」の節(見出しから次の ## まで)
- トップの「読みもの」の、自分のサイトの記事(index.html の <!-- yomi:行の名前 --> … <!-- /yomi --> の中。note・Zenn の記事は、印の外に手で書く)。英語の記事は en/index.html の Guides

使い方: python3 tools/build-pages.py   (tools/check-facts.py が、作り直し忘れと手での直しを落とす)
"""
import html
import importlib.util
import json
import re
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
BASE = "https://umiushi-lab.com"
V = "20270101g"  # CSS の版。assets/doc.css か chrome.css を変えたら進める
_spec = importlib.util.spec_from_file_location("build_parts", ROOT / "tools" / "build-parts.py")
bp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bp)

# 製品ごとに、アプリの紹介の枠(:::app)に出す絵とボタン
APP = {
    "kasane": ("assets/kasane-today.webp", 600, 1304, "かさね日記のきょうの画面。きょうの気温と、同じくらいの気温だった日の写真、去年の同じ日の写真が並ぶ", "かさね日記を見る"),
}
APP_EN = {
    "kasane": ("en/kasane-diary/img/app-01.webp", 640, 1390, "Kasane after importing, with photos from the same day last year and 2 years ago", "See Kasane"),
}
ICON = {"kasane": "kasane-diary/img/icon.png", "tabiehon": "tabiehon/img/icon.png"}  # 無い製品と会社のページは favicon-32.png


def load(path: Path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        raise SystemExit(f"{path}: 頭の --- … --- が無い")
    meta = dict((k.strip(), v.strip()) for k, v in (line.split(":", 1) for line in m.group(1).splitlines() if line.strip()))
    for need in ("path", "kind", "title", "description"):
        if not meta.get(need):
            raise SystemExit(f"{path}: {need} が無い")
    if meta["kind"] == "article" and not (meta.get("published") and meta.get("search")):
        raise SystemExit(f"{path}: 記事には published と search(答える検索の言葉)が要る")
    return meta, m.group(2)


def block_app(page: Path, meta: dict, inner: str) -> str:
    """:::app … ::: = 製品の紹介の枠。文は本文、絵とボタンは製品ごとに決まっている。"""
    lang = meta.get("lang", "ja")
    img, w, h, alt, label = (APP_EN if lang == "en" else APP)[meta["product"]]
    home = bp.rel(page, bp.LANG[lang]["products"][meta["product"]][1])
    return (f'<div class="app">\n<div>\n{md(inner)}\n<p><a class="btn" href="{home}">{label}</a></p>\n</div>\n'
            f'<img src="{bp.rel(page, img)}" width="{w}" height="{h}" alt="{alt}" loading="lazy">\n</div>')


def block_kv(page: Path, meta: dict, inner: str) -> str:
    """:::kv … ::: = 「項目 | 中身」を 1 行ずつ。見出しの行が無い表(特商法の事業者の表など)。"""
    rows = []
    for line in inner.splitlines():
        if line.strip():
            k, v = line.split("|", 1)
            rows.append(f'<tr><th scope="row">{html.escape(k.strip())}</th><td>{md(v.strip())[len("<p>"):-len("</p>")]}</td></tr>')
    return '<div class="scroll"><table class="kv"><tbody>\n' + "\n".join(rows) + "\n</tbody></table></div>"


def plain(text: str) -> str:
    """Markdown の文から、記号を外した字だけ(構造化データ用)。"""
    return html.unescape(re.sub(r"<[^>]+>", "", md(text))).strip()


def block_faq(page: Path, meta: dict, inner: str) -> str:
    """:::faq … ::: = よくある質問。「Q: 」「A: 」を 1 組ずつ。見える形と、構造化データ(FAQPage)の両方を、同じ文から作る。"""
    out = []
    for qa in re.split(r"\n\s*\n", inner.strip()):
        m = re.match(r"Q: (.*)\nA: (.*)", qa.strip(), re.S)
        if not m:
            raise SystemExit(f"{meta['path']}: :::faq の中は「Q: …」の次の行に「A: …」")
        q, a = m.group(1).strip(), m.group(2).strip()
        meta.setdefault("_faq", []).append((plain(q), plain(a)))
        out.append(f'<p class="qa"><strong>{md(q)[len("<p>"):-len("</p>")]}</strong><br>{md(a)[len("<p>"):-len("</p>")]}</p>')
    return "\n".join(out)


BLOCKS = {"app": block_app, "kv": block_kv, "faq": block_faq}


def md(text: str) -> str:
    return markdown.markdown(text, extensions=["tables", "attr_list", "fenced_code"], output_format="html")


def body_html(page: Path, meta: dict, text: str) -> str:
    parts = re.split(r"^:::(\w+)\n(.*?)\n:::$", text, flags=re.S | re.M)
    out = []
    for i in range(0, len(parts), 3):
        if parts[i].strip():
            out.append(md(parts[i]))
        if i + 2 < len(parts):
            out.append(BLOCKS[parts[i + 1]](page, meta, parts[i + 2]))
    h = "\n".join(out)
    # 表: 横に送れる枠に入れ、1 列目を行の見出しにする。左上が空の表は、1 列目が左に残る形(cmp)
    label = ""

    def table(m):
        t = m.group(0)
        t = re.sub(r"<th>", '<th scope="col">', t)
        cmp_ = bool(re.search(r"<thead>\s*<tr>\s*<th scope=\"col\"></th>", t))
        if cmp_:
            t = re.sub(r'(<thead>\s*<tr>\s*)<th scope="col"></th>', r"\1<td></td>", t)
        head, tail = t.split("<tbody>", 1)
        # 1 列目が短い字だけ(コードやリンクが無い)の表は、1 列目を行の見出しにする
        first = re.findall(r"<tr>\s*<td>(.*?)</td>", tail, flags=re.S)
        if first and all("<" not in c and len(c) <= 16 for c in first):
            tail = re.sub(r"(<tr>\s*)<td>(.*?)</td>", r'\1<th scope="row">\2</th>', tail, flags=re.S)
        t = head + "<tbody>" + tail
        return f'<div class="scroll" tabindex="0" role="region" aria-label="{html.escape(m.group("label"))}"><table{" class=\"cmp\"" if cmp_ else ""}>' + t[len("<table>"):] + "</div>"

    h = re.sub(r"(?P<pre><h2[^>]*>(?P<label>[^<]*)</h2>(?:(?!<h2>).)*?)(?P<t><table>.*?</table>)", lambda m: m.group("pre") + table(_T(m)), h, flags=re.S)
    # 「出典: 」で始まる段落と、ボタンだけの段落
    h = h.replace("<p>出典:", '<p class="src">出典:')
    h = re.sub(r'<p>(<a class="btn"[^>]*>[^<]*</a>)</p>', r'<p class="cta">\1</p>', h)
    # 「確かめたページ」の下の箇条書きは、出典の一覧の形
    h = re.sub(r"(<h2>確かめたページ</h2>(?:(?!<h2>).)*?)<ul>", r'\1<ul class="src">', h, flags=re.S)
    # サイトの中へのリンクを、このページからの相対の場所に
    h = re.sub(r'href="(/[^"]*)"', lambda m: f'href="{bp.rel(page, m.group(1).lstrip("/"))}"', h)
    return h


class _T:
    """表の 1 つ分(見出しの文字を aria-label に渡すための入れ物)。"""
    def __init__(self, m):
        self.m = m
    def group(self, k):
        return self.m.group("t") if k == 0 else self.m.group(k)


def render(src: Path) -> tuple:
    meta, text = load(src)
    page = ROOT / meta["path"]
    prod = meta.get("product", "")
    url = page_url(meta)
    lang = meta.get("lang", "ja")
    L = bp.LANG[lang]
    other = L["other"][0]  # もう片方の言葉(ja のページなら en)
    opts = dict(([("lang", lang)] if lang != "ja" else []) + ([("product", prod)] if prod else []) + ([(other, bp.rel(page, meta[other]))] if meta.get(other) else []))
    crumb = meta.get("crumb", meta["title"])
    crumbs = [(L["site"], BASE + "/" + L["top"])] + ([(L["products"][prod][0], BASE + "/" + L["products"][prod][1])] if prod else []) + [(crumb, url)]
    org = {"@type": "Organization", "@id": BASE + "/#organization", "name": L["copy"], "url": BASE + "/" + L["top"]}
    graph = []
    full = full_title(meta)
    if meta["kind"] == "article":
        art = {"@type": meta.get("schema", "Article"), "headline": meta.get("headline", full), "description": meta["description"], "inLanguage": lang,
               "datePublished": meta["published"], "dateModified": meta.get("modified", meta["published"]), "mainEntityOfPage": url}
        if meta.get("image"):
            art["image"] = BASE + "/" + meta["image"]
        art["author"] = org
        art["publisher"] = org
        graph.append(art)
    body = body_html(page, meta, text)
    if meta.get("_faq"):
        graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in meta["_faq"]]})
    graph.append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]})
    e = html.escape
    og_image = (f'<meta property="og:image" content="{BASE}/{meta["image"]}">\n<meta property="og:image:width" content="1200">\n'
                f'<meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">\n') if meta.get("image") else ""
    pair = {lang: url, other: f"{BASE}/{meta[other]}"} if meta.get(other) else {}
    alternates = (f'<link rel="alternate" hreflang="ja" href="{pair["ja"]}">\n<link rel="alternate" hreflang="en" href="{pair["en"]}">\n'
                  f'<link rel="alternate" hreflang="x-default" href="{pair["en"]}">\n') if pair else ""
    alternates = f'<link rel="alternate" type="text/markdown" href="{BASE}/{md_path(meta)}">\n' + alternates
    h1 = f"<span>{e(meta['title'])}</span> <span>{e(meta['sub'])}</span>" if meta.get("sub") else e(meta["title"])
    fill = {
        "source": src.relative_to(ROOT).as_posix(), "head_title": e(meta.get("head_title", meta["title"])), "description": e(meta["description"]),
        "og_title": e(meta.get("og_title", full)), "og_type": "article" if meta["kind"] == "article" else "website", "url": url, "og_image": og_image,
        "alternates": alternates, "jsonld": json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1),
        "icon": bp.rel(page, ICON.get(prod, "favicon-32.png")), "root": bp.rel(page, ""), "v": V,
        "header": bp.render_opts(page, "header", opts), "crumbs": bp.render_opts(page, "crumbs", {**opts, "title": crumb}),
        "lang": lang, "site": L["site"], "locale": {"ja": "ja_JP", "en": "en_US"}[lang],
        "h1": h1, "body": body, "footer": bp.render_opts(page, "footer", opts),
    }
    out = (ROOT / "parts" / "page.html").read_text(encoding="utf-8")
    for k, v in fill.items():
        out = out.replace("{" + k + "}", v)
    return page, out


def sources() -> list:
    return sorted(CONTENT.rglob("*.md"))


def page_url(meta: dict) -> str:
    return BASE + "/" + (meta["path"][: -len("index.html")] if meta["path"].endswith("index.html") else meta["path"])


def md_path(meta: dict) -> str:
    """AI が読むページ(Markdown)の場所。"""
    p = meta["path"]
    return (p[: -len("/index.html")] if p.endswith("/index.html") else p[: -len(".html")]) + ".md"


def full_title(meta: dict) -> str:
    return meta["title"] + (" " + meta["sub"] if meta.get("sub") else "")


def named_title(meta: dict) -> str:
    """一覧や Markdown 版で、題名だけで何のページか分かる形。規約の題名に製品の名前が無ければ、頭に付ける(「利用規約」→「のれまも 利用規約」)。"""
    name = bp.LANG[meta.get("lang", "ja")]["products"][meta["product"]][0] if meta.get("product") else ""
    return (name + " " if meta["kind"] == "page" and name and name not in meta["title"] else "") + full_title(meta)


def markdown_page(src: Path) -> str:
    """AI が読むページ。本文は原稿のまま。部品と、HTML のための印だけを、ふつうの Markdown に直す。"""
    meta, text = load(src)
    prod = meta.get("product", "")

    def block(m):
        kind, inner = m.group(1), m.group(2)
        if kind == "app":
            en = meta.get("lang") == "en"
            return f"{inner.strip()}\n\n[{(APP_EN if en else APP)[prod][4]}](/{bp.LANG['en' if en else 'ja']['products'][prod][1]})"
        if kind == "kv":
            rows = [line.split("|", 1) for line in inner.splitlines() if line.strip()]
            return "| 項目 | 内容 |\n|---|---|\n" + "\n".join(f"| {k.strip()} | {v.strip()} |" for k, v in rows)
        if kind == "faq":
            out = []
            for qa in re.split(r"\n\s*\n", inner.strip()):
                q, a = re.match(r"Q: (.*)\nA: (.*)", qa.strip(), re.S).groups()
                out.append(f"### {q.strip()}\n\n{a.strip()}")
            return "\n\n".join(out)
        raise SystemExit(f"{meta['path']}: :::{kind} を Markdown 版にする形が、tools/build-pages.py の markdown_page に無い")

    body = re.sub(r"^:::(\w+)\n(.*?)\n:::$", block, text, flags=re.S | re.M)
    body = re.sub(r"\{[.#][^}\n]*\}", "", body)                       # {.btn} {#id}
    body = re.sub(r"</?time[^>]*>", "", body)
    body = re.sub(r"\]\(/([^)]*)\)", lambda m: f"]({BASE}/{m.group(1)})", body)  # サイトの中へのリンクは、URL を全部書く
    body = "\n".join(line.rstrip() for line in body.strip().splitlines())
    L = bp.LANG[meta.get("lang", "ja")]
    w = {"ja": ("ページ", "公開日", "更新日", "製品", "発行"), "en": ("Page", "Published", "Updated", "Product", "Publisher")}[meta.get("lang", "ja")]
    head = [f"# {named_title(meta)}", "", f"> {meta['description']}", "", f"- {w[0]}: {page_url(meta)}"]
    if meta.get("published"):
        head.append(f"- {w[1]}: {meta['published']}" + (f" / {w[2]}: {meta['modified']}" if meta.get("modified") else ""))
    if prod:
        home = L["products"][prod][1]
        head.append(f"- {w[3]}: {L['products'][prod][0]} ({home if '://' in home else BASE + '/' + home})")
    head.append(f"- {w[4]}: {L['copy']} ({BASE}/{L['top']})")
    return "\n".join(head) + "\n\n" + body + "\n"


LLMS_HEAD = "## 記事と規約 (本文の Markdown 版)"
YOMI = re.compile(r"(<!-- yomi:(\S+) -->).*?(<!-- /yomi -->)", re.S)


def listed() -> list:
    """(meta, 原稿) を、記事(新しい順)、規約などの順で。"""
    metas = [load(src)[0] for src in sources()]
    arts = sorted((m for m in metas if m["kind"] == "article"), key=lambda m: (m["published"], m["path"]), reverse=True)
    return arts + [m for m in metas if m["kind"] != "article"]


def llms_txt() -> str:
    """llms.txt の「記事と規約」の節を、content/ から作り直す。ほかの節(製品の説明)は手書きのまま。"""
    f = ROOT / "llms.txt"
    s = f.read_text(encoding="utf-8")
    lines = [LLMS_HEAD, "", "このサイトの記事と規約は、同じ本文の Markdown 版があります。ページの URL は、各ファイルの頭に書いてあります。", ""]
    for m in listed():
        day = f" ({m['published']} 公開" + (f"、{m['modified']} 更新" if m.get("modified") and m["modified"] != m["published"] else "") + ")" if m.get("published") else ""
        lines.append(f"- [{named_title(m)}]({BASE}/{md_path(m)}): {m['description']}{day}")
    sec = "\n".join(lines) + "\n"
    i = s.find(LLMS_HEAD)
    if i < 0:
        return s.rstrip("\n") + "\n\n" + sec
    j = s.find("\n## ", i + 1)
    return s[:i] + sec + ("\n" + s[j + 1:] if j > 0 else "")


def top_page(lang: str = "ja") -> str:
    """トップの「読みもの」(英語は Guides)の、自分のサイトの記事を、content/ から入れ直す。"""
    L = bp.LANG[lang]
    name = L["top"] + "index.html"
    s = (ROOT / name).read_text(encoding="utf-8")
    rows = {}
    for m in listed():
        if m["kind"] == "article" and m.get("lang", "ja") == lang:
            row = m.get("yomimono") or L["products"][m["product"]][0]
            href = "./" + (m["path"][: -len("index.html")] if m["path"].endswith("index.html") else m["path"])[len(L["top"]):]
            rows.setdefault(row, []).append(f'<li><a href="{href}">{html.escape(m["title"])}</a></li>')
    have = {m.group(2) for m in YOMI.finditer(s)}
    for row in rows:
        if row not in have:
            raise SystemExit(f"{name}: 記事の一覧に「{row}」の行(<!-- yomi:{row} --><!-- /yomi -->)が無い。行を足すか、記事の頭の yomimono を直す")
    return YOMI.sub(lambda m: m.group(1) + "".join(rows.get(m.group(2), [])) + m.group(3), s)


def outputs() -> dict:
    """この道具が作るファイルと、その中身。"""
    out = {}
    for src in sources():
        page, text = render(src)
        out[page] = text
        out[ROOT / md_path(load(src)[0])] = markdown_page(src)
    out[ROOT / "llms.txt"] = llms_txt()
    out[ROOT / "index.html"] = top_page()
    out[ROOT / "en" / "index.html"] = top_page("en")
    return out


def main() -> int:
    for page, out in outputs().items():
        if not page.exists() or page.read_text(encoding="utf-8") != out:
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_text(out, encoding="utf-8")
            print("pages: 作り直した " + page.relative_to(ROOT).as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main())
