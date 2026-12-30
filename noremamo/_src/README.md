# noremamo/ の日本語のページの直し方

`noremamo/index.html`・`noremamo/wordpress/index.html`・`noremamo/ec-cube-php/index.html`・`noremamo/ec-cube-system-error/index.html` は、ここにある原稿から道具が作る。**作られた index.html は手で直さない。**

0. 値段・ストアの ID・決まった文(請求・解約・返金など)は、原稿ではなく `facts/plugins.json` を直す(原稿には `{{price.first|yen}}` のような穴が入っている。`facts/README.md`)
1. 原稿を直す: `noremamo/_src/index.tpl`(EC-CUBE の LP)、`wordpress.tpl`(WordPress の LP)、`ec-cube-php.tpl`(対応表)、`ec-cube-system-error.tpl`(システムエラーの調べ方)。中身は HTML の断片。先頭の `<!--meta ... -->` に、題・説明・構造化データが入っている
2. ページを作り直す: `python3 tools/build-noremamo.py`
3. `git add noremamo tools && git commit`(sitemap.xml の日付は、コミットのときに自動で変わる)。main に push すると公開される

- 見た目は `noremamo/noremamo.css`(藍・生成り・金茶。色と字はロゴに合わせる。朱は「承認」にだけ使い、動くのは、のれんだけ。先頭の 1 万円の案内の箱だけは、ストアの箱と同じ赤にしている)。WordPress のページだけ、前の `noremamo/shisa.css` のまま。変えたら `tools/build-noremamo.py` の `CSS_VER` を進める(古い CSS が残らないように)
- 上の帯・フッター・head は `tools/build-noremamo.py` が付ける
- 共有用の画像(og.png)の元は `tools/og/`(EC-CUBE のページは `noremamo.html`)。Chrome で 1200x630 に撮る
- よくある質問を足したら、meta の FAQPage にも同じ文を入れる(画面に無い質問をデータにだけ入れない)
- `llms.txt` にも、対応バージョン・料金・URL が書いてある。変えたらそろえる
- 決まり: 不要なラベルや説明を避け、レイアウトに説明させる。時事の話(PHP の脆弱性など)は対応表のページに書き、LP には事例の 1 つとして 1 行だけ
- 利用規約(`noremamo/terms.html`)と英語版(`en/shisa/`)は、この道具の外。直接直す
- 「2012 年からプラグイン ◯ 本」の数は、オーナーズストアの一覧を「全バージョン」(`ecversion=all`)で開いたときの「全 ◯ 件」。個人(`partner_id=690`)とうみうしラボ(`partner_id=3060`)を足す。2026-12-14 は 79 + 16 = 95
