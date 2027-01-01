#!/usr/bin/env python3
"""note と Zenn に出した記事が、トップの「読みもの」に並んでいるかを見る(2027-01-01)。

記事を出すたびに手で足すと、抜ける(12/17〜12/24 の note 5 本が抜けていた)。
- 並んでいない記事を 1 行ずつ出す。並べないと決めた記事は facts/plugins.json の site.yomimono_skip に理由つきで書く
- ネットに出るので、コミットのときには走らせない。corp の朝の /asa が走らせる
使い方: python3 tools/check-yomimono.py    (抜けがあれば終了コード 1、取れなければ 2)
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FEEDS = {"note": "https://note.com/umiushi_lab/rss", "Zenn": "https://zenn.dev/nobuhiko/feed"}


def items(xml: str) -> list:
    out = []
    for it in re.findall(r"<item>(.*?)</item>", xml, re.S):
        t = re.search(r"<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", it, re.S)
        l = re.search(r"<link>(.*?)</link>", it, re.S)
        if t and l:
            out.append((l.group(1).strip().split("?")[0], t.group(1).strip()))
    return out


def main() -> int:
    top = (ROOT / "index.html").read_text(encoding="utf-8")
    skip = json.loads((ROOT / "facts" / "plugins.json").read_text(encoding="utf-8"))["site"].get("yomimono_skip", {})
    missing, failed = [], []
    for name, url in FEEDS.items():
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "umiushi-lab-site-check"})
            xml = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            failed.append(f"{name}: 一覧が取れなかった({e})")
            continue
        for link, title in items(xml):
            if link not in top and link not in skip:
                missing.append(f"{name}: {title} {link}")
    for m in missing:
        print("読みものに無い: " + m)
    for f in failed:
        print("取れなかった: " + f, file=sys.stderr)
    return 1 if missing else (2 if failed else 0)


if __name__ == "__main__":
    sys.exit(main())
