# 事実の正本(facts/plugins.json)

値段・ストアの ID・決まった言い方を、ページごとに手で書くと、変えたときに抜ける(2026-12-14: 「通常 100,000 円」「税込」「開かなければ、その場で」が LP・ストア・llms.txt に別々に残っていた)。ここを 1 か所の正本にして、ページはここから作る。

## 値段や言い方を変えるとき
1. `facts/plugins.json` を直す
2. `python3 tools/build-noremamo.py` でページを作り直す
3. `python3 tools/check-facts.py` で、道具が作らないファイル(利用規約・特商法・llms.txt・トップ)に古い値段や言い方が残っていないかを見る。コミットのときにも走る
4. ストアの本文、プラグインのプランの画面、Stripe の値段は、このリポジトリの外。別に直す

## 中身
- `price`: 円の数字。原稿では `{{price.first|yen}}` → 50,000、`{{price.first}}` → 50000(構造化データ用)
- `store`: オーナーズストアの product_id
- `say`: 何度も出る、決まった文
- `never`: 書かない言い方と、その理由。`tools/check-facts.py` が探す
- `maker.plugins`: オーナーズストアの一覧を「全バージョン」(`ecversion=all`)で開いたときの「全 ◯ 件」を、個人(`partner_id=690`)と法人(`partner_id=3060`)で足した数

## まだつないでいないもの
- のれまも以外のプラグイン(`ec-cube/` の LP、`ec-cube/plugin-links.json`)。1 つずつ足す
- ストアの本文(公開中の文の元が、このリポジトリに無い)
- WordPress のページ、英語のページ(`en/shisa/`)
