# umiushi-lab.com(会社のサイト)

静的なファイルをそのまま出す。組み立ては無い(`noremamo/` だけ `tools/build-noremamo.py` で作る)。

## 頭・パンくず・足は、型から入れる(2027-01-01 から)

かさね日記の紹介ページ・記事・プライバシーポリシー・データの削除で、頭も足も色も字もばらばらだった(本人 2027-01-01「見た目バラバラがもうダメ」「1 本正しい形があって、そこからズレないならいい。毎回全部見直させなきゃいけない今の状態はすごく良くない」)。サイト全体では、頭が 9 種類、足が 10 種類あった。

- 頭・パンくず・足は、全ページ共通の型が 1 つずつ(`parts/header.html`・`crumbs.html`・`footer.html`)。ページには印(`<!-- part:header product=kasane -->…<!-- /part -->`)だけを置き、`python3 tools/build-parts.py` が中身を入れる。印のあいだを手で直しても、次に回したとき消える。直すのは `parts/` と、`tools/build-parts.py` の `PRODUCTS`(製品の名前・置き場・規約類)
- 頭と足の見た目は `assets/chrome.css` だけで決まる(字・色・幅・高さ)。ページの CSS から `.ul-*` を上書きしない。1 回目は、同じ HTML を入れたのにページごとの CSS で幅と高さが変わり、そろわなかった
- かさね日記のページの地と字は `assets/kasane.css`。読むページ(記事・規約)は `<body class="light kasane doc">`。本文は 1 行 40 字まで、17px(スマホ 16px)、行間 1.95、字間 2%。見出しには幅をかけない
- 型に移したページは `tools/check-facts.py` の `KATA` に足す。手書きの頭や足が残っていると、PR の検査で落ちる
- **いま型に入っているのは、かさね日記の 4 枚**。トップ・たびえほん・のれまも・EC-CUBE・特商法は、まだ手書き。移すときは、ページに印を置いて `KATA` に足すだけ(型は同じものを使う)


## 出し方(2026-11-24〜、Cloudflare Workers)

- 置き場は Cloudflare Workers `umiushi-lab-site`(`wrangler.jsonc`、`worker/index.js`)。ファイルはリポジトリの直下をそのまま出す。出さないものは `.assetsignore`
- **main に入ると、Cloudflare の自動ビルドが本番へ出す**(`npx wrangler deploy`。1 分ほど)。main へは PR で入れる
- 2026-11-24 に GitHub Pages から切り替えた。GitHub Pages の設定は残してあり、古い `nobuhiko.github.io/…` の URL を umiushi-lab.com へ転送する役だけをしている(`CNAME` のファイルはそのために置いてある。消さない)
- 仮の URL: https://umiushi-lab-site.redsnow-kissmark.workers.dev (検索に載らないよう noindex を付けてある)
- URL の形は GitHub Pages のときと同じ(`/noremamo` → `/noremamo/` へ 301、`/tokushoho.html` も `/tokushoho` も 200、無ければ `404.html`)。`worker/index.js` の `serve` がやっている。ストアの審査に出した URL(プライバシーポリシー、特商法)を変えないため、ここは崩さない
- 診断プラグインのページは 2026-12-13 に `/shisa/` から `/noremamo/`(のれまも)へ移した。`/shisa/...` は `worker/index.js` が `/noremamo/...` へ 301 で送る。数える画像(`/shisa/explain-thumb.jpg`・`/shisa/lift-thumb.jpg`)だけは `/shisa/` に残してある。動かさない
- 戻すとき: `wrangler.jsonc` の `routes` を消して出し、DNS に A を 4 つ(185.199.108.153〜111.153)と、www の CNAME(nobuhiko.github.io)を戻す

## 外に貼った画像を数える

オーナーズストアのプラグインのページは、見られた回数が分からない。説明文に貼った自分の画像が取りに来られた回数を、その目安にする(本人 2026-11-24)。

- いま貼ってあるもの(2026-11-24):
  - `/shisa/explain-thumb.jpg` = 診断プラグイン 4.2/4.3 系のページ(product_id=3703)
  - `/shisa/lift-thumb.jpg` = 診断プラグイン 4.0/4.1 系のページ(product_id=3706)
  - `/os/data-migration.png` = データ移行プラグイン 4.2/4.3 のページ(product_id=3189。貼るのは本人)
  - `/os/shisa-flow.jpg` = 診断プラグイン 4.2/4.3 系のページ(product_id=3703)の「入れたあと、すること」の縦長の絵(2026-11-26〜。元は self-harden の docs/submit/os-page)
  - `/os/shisa-flow-41.jpg` = 同じ絵の 4.0/4.1 系のページ(product_id=3706)用。中身は shisa-flow.jpg と同じで、数えるために名前を分けた(2026-11-26〜)
  - `/os/shisa-flow-3.jpg` = 3.0 系のページ(product_id=3715)の「入れたあと、すること」の絵。3.0 のお店の画面(2026-11-26〜)
- この 2 枚の jpg は、ストアのページごとに 1 枚ずつしか使わない(同じ絵を 2 つのページに貼ると、どちらが見られたか分からなくなる)
- 数える画像は `worker/index.js` の `COUNTED`(と `/os/` の下ぜんぶ)。プラグインごとに別の画像を貼る(ストアからは「どのページから来たか」が届かないので、画像のパスで見分ける)
- 数えるのは、参照元が ec-cube.net か wordpress.org のときだけ。ロボットは外す
- 置き場は D1 `umiushi-lab-site` の `hits`(日付・パス・参照元・回数)。IP や端末の情報は残さない
- 見る: `npx wrangler d1 execute umiushi-lab-site --remote --command "SELECT * FROM hits ORDER BY day DESC LIMIT 30"`

## プラグインの「つながるプラグイン」の一覧

`/ec-cube/plugin-links.json` は、umiushi-lab の EC-CUBE プラグインが設定画面を開いたときに 1 日 1 回取りに来る(取れなければ各プラグインに同梱の一覧で出す)。形と決まりは umiushi-lab/eccube-plugin-ci の `links/README.md`。新しいプラグインが公開されたら、ここに足す。`store` はストアの product_id(公開されたものだけ)。

## 文章を書く・直すとき(2026-12-30 から)

頼まれたページだけを直して、同じ言い方がほかのページに残ることが続いた(本人 2026-12-30「言っても結局全体を見ない」)。アクセスも 0 だった。

- 書く前に、そのページが答える検索の言葉を 1 つ決めて、PR の本文に書く。手順は corp の `methods/seo-aio.md`(1 語 1 ページ、言い換えは根拠を取ってから)
- 言い方を 1 か所で決めたら、`grep -rn` で全ページを探して、同じ言い方を全部直す。残すページは、理由を PR の本文に書く。決めた言い方は `facts/plugins.json` の `site.never`(全ページ)か `noremamo.never` に足す。コミットのときに `tools/check-facts.py` が全ページを見る
- やさしい言葉に言い換えても、題名・h1・h2 のどれかに、探される言葉(脆弱性・バージョンアップ・監視 など)を 1 回入れる
- 出す前に、初めて来た人の役で、トップと直したページを頭から通して読む。頼まれた所だけを読まない
- 足すだけにしない。1 段落が 5 文を超えたら、くわしいページへ移す

## 記事を足すとき・リンクを貼るとき(2027-01-01 から)

記事を出したのに入口がトップの 1 か所だけ、日本語の記事から英語のページへ飛ぶ、note の記事がサイトのどこにも無い、が 1 日で 3 つ見つかった(本人 2027-01-01「仕組み化しないとすぐおかしくなりそう」)。文の決まりではなく、機械で落とす。

- `tools/check-facts.py` が、PR のたびに GitHub の上で走る(`.github/workflows/check.yml`)。赤いままマージしない。見るのは: 決めた言い方、英語へ飛ぶリンク(`facts/plugins.json` の `site.never_href`)、`sitemap.xml` にあるのに入口の無い日本語のページ、のれまもの作り直し忘れ
- サイトに記事を足したら、トップの「読みもの」の、その製品の行に足す。関係する製品のページからも 1 本指す
- note・Zenn の記事は、corp の朝の `/asa` が `tools/check-yomimono.py` で見る。並べない記事は、`site.yomimono_skip` に理由つきで書く
- 日本語のページのリンク先は、日本語のページにする。日本語のページが無ければ、リンクを貼らずに本文に出典の名前を書く

## 違和感を聞いたとき(2026-12-30 から)

本人が「なんかおかしい」「雑」「ずれてる」と言ったとき、Claude が原因を見当で決めて、そのまま作って外すことが続いた(本人 2026-12-30「違和感を伝えてもズレる」。2026-11-24 にも「全体設計せずに進めていたらどんどんズレていた」。記録は corp の `methods/writer-kiroku.md`)。

- 作る前に、実物(画面・ページ・コード)を見て、「何がおかしいと受け取ったか」を 1〜2 行で返す。本人の言葉はそのまま使い、Claude が作った呼び名に言い換えない
- 見当が 2 つ以上あるときは、絞らずに全部並べる(選ぶのは本人)
- 直したあとの形を、いちばん小さい見本(見出し 1 行、絵 1 枚)で見せる。本人の「そう」をもらってから作る
- 「分からない」と言う前に、corp の記録(`decisions.md`、`methods/writer-kiroku.md`、close 済みの Issue)と過去の会話を当てる

## 決めたことは corp に戻す(2026-12-14 から)

やること・決まったことの置き場は `nobuhiko/corp`(Issues と `decisions.md`)。このリポジトリで動く Claude は corp の CLAUDE.md を読まないので、ここに書いておく。

- 作業を始める前に、corp の `decisions.md` のこの製品の節と、関係する open の Issue を読む
- 本人が「〜にする」「〜はやらない」と決めたら、その回のうちに corp の当てはまる Issue にコメント 1 行(「MM/DD 決定: …」)。済んだなら close、要らなくなった作業(やめた A/B など)も close。当てはまる Issue が無ければ、`decisions.md` に 1 行足す PR を corp に出す
- PR の本文に「決まったこと: …」の行と、関係する `nobuhiko/corp#N` を書く(書き忘れても、朝の `/asa` がマージされた PR から拾う)
- ストアの版・スクショ・アイコン・名前・説明文の公開、紹介ページや画面の大きな改修のあとは、corp に `watch` ラベルの Issue を立てる(形は corp の `.claude/skills/suuji/SKILL.md` の 3。判定は `/suuji` がする)

## 名前・立ち位置を変えるとき(2026-12-14 から)

製品の名前や「誰に何を約束するか」を変えるときは、手を入れる前に corp の Issue に次を出して本人の OK をもらう(のれまもは名前と URL だけ替わり、題名・説明文・h1・構造化データは前のままだった)。
1. 変わるものの一覧: 題名・説明文・h1・構造化データ・ストアの名前と本文・検索の言葉・URL・画像・アプリの画面
2. それぞれの新しい文の案(名前の意味がどう中身に出るか)
3. 変えないもの(数える画像、ストアに出した URL など)

URL とファイルの場所は、名前が決まりきってから動かす。
