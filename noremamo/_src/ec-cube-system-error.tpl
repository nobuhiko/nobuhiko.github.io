<!--meta
{
 "path": "ec-cube-system-error/",
 "type": "doc",
 "crumb": "EC-CUBE のシステムエラーの調べ方",
 "title": "EC-CUBE「システムエラーが発生しました。」の原因の調べ方と直し方(2 系・3 系・4 系) | うみうしラボ",
 "description": "EC-CUBE で「システムエラーが発生しました。」と出たときの、原因の調べ方と直し方。原因は画面には出ず、ログに残ります。2 系・3.0 系・4 系のログの場所、エラーの行の読み方、キャッシュ・プラグイン・テンプレート・データベースの直し方をまとめました。",
 "jsonld": [
  {
   "@type": "TechArticle",
   "headline": "EC-CUBE「システムエラーが発生しました。」の原因の調べ方と直し方",
   "description": "EC-CUBE で「システムエラーが発生しました。」と出たときの、原因の調べ方と直し方。原因は画面には出ず、ログに残ります。2 系・3.0 系・4 系のログの場所、エラーの行の読み方、キャッシュ・プラグイン・テンプレート・データベースの直し方をまとめました。",
   "inLanguage": "ja",
   "datePublished": "2026-12-31",
   "dateModified": "2026-12-31",
   "mainEntityOfPage": "https://umiushi-lab.com/noremamo/ec-cube-system-error/",
   "author": {
    "@type": "Organization",
    "@id": "https://umiushi-lab.com/#organization",
    "name": "合同会社うみうしラボ",
    "url": "https://umiushi-lab.com/"
   },
   "publisher": {
    "@type": "Organization",
    "@id": "https://umiushi-lab.com/#organization",
    "name": "合同会社うみうしラボ",
    "url": "https://umiushi-lab.com/"
   },
   "image": "https://umiushi-lab.com/noremamo/og.png"
  },
  {
   "@type": "FAQPage",
   "mainEntity": [
    {
     "@type": "Question",
     "name": "EC-CUBE のシステムエラーのログは、どこにありますか?",
     "acceptedAnswer": {
      "@type": "Answer",
      "text": "EC-CUBE 4 系は var/log/prod/ の site-日付.log、3.0 系は app/log/ の site_日付.log、2 系は data/logs/error.log です。管理画面に入れるときは、システム設定の中のログ表示でも読めます。"
     }
    },
    {
     "@type": "Question",
     "name": "キャッシュを削除しても大丈夫ですか?",
     "acceptedAnswer": {
      "@type": "Answer",
      "text": "4 系の var/cache の中身は、消しても次にページを開いたときに作り直されます。商品や注文のデータは入っていません。消すのは var/cache の中だけにして、var をまるごと消さないでください。ログやセッションも var の中にあります。"
     }
    },
    {
     "@type": "Question",
     "name": "管理画面にも入れないときは、どうすればいいですか?",
     "acceptedAnswer": {
      "@type": "Answer",
      "text": "FTP か SSH でサーバーに入り、ログのファイルを直接読みます。4 系でプラグインを入れた直後なら、var/cache の中を消します。それでも開かなければ、サーバーで bin/console eccube:plugin:disable --code=プラグインのコード を実行して、そのプラグインを無効にします。"
     }
    },
    {
     "@type": "Question",
     "name": "「システムエラーが発生しました。」と「ページがみつかりません。」は違うものですか?",
     "acceptedAnswer": {
      "@type": "Answer",
      "text": "違います。「ページがみつかりません。」は URL の間違いか、ページが無いとき(404)、「アクセスできません。」は権限が無いときなど(403)に出ます。「システムエラーが発生しました。」は、プログラムが途中で止まったとき(500)に出ます。"
     }
    }
   ]
  }
 ]
}
-->
<h1>EC-CUBE で「システムエラーが発生しました。」と出たときの、原因の調べ方と直し方</h1>
  <p class="lead">「システムエラーが発生しました。大変お手数ですが、サイト管理者までご連絡ください。」の画面には、原因が出ません。原因は、サーバーの中のログに 1 行で残っています。先にログを読むと、直す所が決まります。</p>
  <p class="asof">2026 年 12 月 31 日に、EC-CUBE のソースコード(2.13.1・3.0.18・4.0.6-p5・4.1.2-p5・4.2.3-p2・4.3.1-p1)で確かめました。4 系のエラーは、試しのお店(4.3.1-p1、PHP 8.3)で実際に起こして確かめました(Unknown column と Access denied を除く)。</p>

  <h2>1. ログを開く</h2>
  <div class="glass">
    <div class="scroll"><table>
      <thead><tr><th>EC-CUBE</th><th>サーバーの中の場所</th><th>管理画面で読むとき</th></tr></thead>
      <tbody>
        <tr><th>4 系</th><td><code>var/log/prod/site-2026-12-31.log</code><br>(日付ごとに 1 つ)</td><td>設定 → システム設定 → ログ表示</td></tr>
        <tr><th>3.0 系</th><td><code>app/log/site_2026-12-31.log</code><br>(日付ごとに 1 つ)</td><td>設定 → システム情報設定 → EC-CUBE ログ表示</td></tr>
        <tr><th>2 系</th><td><code>data/logs/error.log</code></td><td>システム設定 → EC-CUBE ログ表示</td></tr>
      </tbody>
    </table></div>
    <p>4 系のログ表示は、開いただけでは空のままです。「site-日付.log」を選んで「読み込む」を押すと、新しい行から順に出ます。</p>
    <p>管理画面にも入れないときは、レンタルサーバーのファイルマネージャーか FTP で、上の場所のファイルを開きます。</p>
  </div>

  <h2>2. エラーの行を読む</h2>
  <div class="glass">
    <p>4 系では、エラーが出た時刻の近くで「システムエラーが発生しました。」を探します。見つからなければ「CRITICAL」で探します。</p>
    <pre>[2026-12-31T07:20:19.714992+09:00] front.ERROR … システムエラーが発生しました。
["Call to a member function getName() on null",
"/(お店の場所)/app/Customize/Controller/BadController.php",8, …</pre>
    <p>読むのは 3 つです。最初の <code>" "</code> が起きたこと、次がファイルの場所、その次の数字が行の番号です。上の例は、カスタマイズのプログラムの 8 行目で止まっています。</p>
    <p>ファイルの場所で、だれに聞くかが決まります。</p>
    <ul>
      <li><code>app/Customize/</code> か <code>app/template/</code>: お店のカスタマイズ。作った制作会社に聞きます。</li>
      <li><code>app/Plugin/(名前)/</code>: その名前のプラグイン。プラグインの作者に聞きます。</li>
      <li><code>src/</code> か <code>vendor/</code>: EC-CUBE 本体か部品。原因は別の所にあることもあるので、同じ行の続きに <code>app/Plugin/</code> や <code>app/Customize/</code> が無いかを見ます。</li>
    </ul>
    <p>時刻の終わりが <code>+00:00</code> の行は、日本時間より 9 時間前の時刻で書かれています。</p>
  </div>

  <h2>3. ログの言葉から、原因と直し方を決める(4 系)</h2>
  <div class="glass">
    <div class="scroll"><table>
      <thead><tr><th>ログにある言葉</th><th>原因</th><th>直し方</th></tr></thead>
      <tbody>
        <tr><td><code>Class "Plugin\…" not found</code></td><td>プラグインのファイルが無いのに、古いキャッシュが残っている</td><td>キャッシュを消す(下の 4)</td></tr>
        <tr><td><code>Unable to create the cache directory</code></td><td><code>var/cache</code> に書き込めない。サーバーの引っ越しや、別のユーザーでコマンドを動かしたあとに起きる</td><td><code>var</code> の持ち主と書き込みの権限を直す。公式の<a href="https://doc4.ec-cube.net/quickstart/permission">パーミッションの設定</a></td></tr>
        <tr><td><code>no such column</code><br><code>Unknown column</code></td><td>データベースに、プログラムが使う項目が無い。バージョンアップやプラグインの更新の途中で起きる</td><td>バージョンアップなら、「スキーマ更新」と「マイグレーション」が済んでいるかを見る。公式の<a href="https://doc4.ec-cube.net/update43x">手順(4.3 系)</a></td></tr>
        <tr><td><code>Connection refused</code><br><code>Access denied</code></td><td>データベースにつながらない</td><td>サーバー会社の障害のお知らせを見る。次に <code>.env</code> の <code>DATABASE_URL</code> を見る</td></tr>
        <tr><td><code>….twig</code> と<br><code>Unexpected token</code></td><td>テンプレート(Twig)の書き間違い</td><td>ログにある行を、編集する前の内容に戻す</td></tr>
        <tr><td><code>Call to a member function … on null</code></td><td>あるはずのデータが無いまま、プログラムが進んだ。カスタマイズやプラグインの不具合で起きる</td><td>ファイルの場所から、作った人に行の番号ごと伝える</td></tr>
      </tbody>
    </table></div>
  </div>

  <h2>4. プラグインを入れた・更新した直後なら、キャッシュを消す(4 系)</h2>
  <div class="glass">
    <p>公式の資料は、プラグインのエラーでもっとも多い原因に、途中で終わって壊れたキャッシュを挙げています。次の順に試します。</p>
    <ol>
      <li>管理画面に入れるなら、コンテンツ管理 → キャッシュ管理 で「キャッシュ削除」を押します。</li>
      <li>入れなければ、FTP で <code>var/cache/</code> の中のフォルダーを消します。次にページを開いたときに作り直されます。<code>var</code> はまるごと消しません。</li>
      <li>まだ出るなら、そのプラグインを止めます。管理画面のプラグイン一覧で無効にするか、サーバーで次のコマンドを動かします。</li>
    </ol>
    <pre>bin/console eccube:plugin:disable --code=(プラグインのコード)</pre>
    <p>次に入れるときは、コンテンツ管理 → メンテナンス管理 でメンテナンスモードにしてから入れます。</p>
    <p>3.0 系のキャッシュも、コンテンツ管理 → キャッシュ管理 から消せます。</p>
    <p class="src">出典: <a href="https://doc4.ec-cube.net/plugin_error">EC-CUBE 4 開発者向けドキュメント(プラグインのエラー)</a></p>
  </div>

  <h2>5. 画面が真っ白なとき、文字だけのとき(4 系)</h2>
  <div class="glass">
    <ul>
      <li><b>真っ白か、サーバーの 500 エラーの画面</b>: EC-CUBE が動き出す前に止まっています。EC-CUBE のログには残らないことがあるので、レンタルサーバーの管理画面で「エラーログ」を見ます。試しのお店では、PHP の書き間違いと、<code>var/cache</code> に書き込めないときに、こうなりました。</li>
      <li><b>「システムエラーが発生しました。」の文字だけ</b>: エラーの画面も作れていません。試しのお店では、<code>var/cache</code> の中のテンプレートの置き場に書き込めないときに、こうなりました。</li>
    </ul>
  </div>

  <h2>6. 公開中のお店で、してはいけないこと</h2>
  <div class="glass">
    <ul>
      <li><b><code>.env</code> を <code>APP_DEBUG=1</code> にする。</b>画面にくわしい原因が出ますが、お店に来た人にも見えます。公式の資料も、公開するサイトでは必ず無効にするよう書いています。ログを読めば、同じ原因が分かります。</li>
      <li><b>ログをそのまま公開の場所に貼る。</b>お店に来た人の IP アドレスなどが入っています。質問するときは、エラーの行から、起きたこと・ファイルの場所・行の番号だけを写します。</li>
    </ul>
    <p>注文の途中で出ていたときは、受注管理と決済会社の管理画面を見比べて、お金だけ払われた注文が無いかも確かめます。</p>
    <p class="src">出典: <a href="https://doc4.ec-cube.net/debug_mode">EC-CUBE 4 開発者向けドキュメント「デバッグモード」</a></p>
  </div>

  <h2>7. 制作会社やプラグインの作者に、そのまま送れる文</h2>
  <div class="glass">
    <pre>EC-CUBE で「システムエラーが発生しました。」と出ています。原因を調べてください。
出るページ: (URL)
最初に気づいた日時: (日時)
出る条件: (いつも / ログインしたときだけ / 注文のときだけ)
直前に変えたもの: (プラグイン・テンプレート・PHP のバージョン・サーバー / なし)
EC-CUBE と PHP のバージョン: (管理画面の「システム情報」にあります)
ログの行: (起きたこと、ファイルの場所、行の番号)</pre>
    <p>PHP のバージョンを変えた直後なら、<a href="../ec-cube-php/">EC-CUBE と PHP のバージョン対応表</a>で、お店の EC-CUBE が動く PHP かを先に見ます。</p>
  </div>

  <h2>よくある質問</h2>
  <div class="glass">
    <p><b>EC-CUBE のシステムエラーのログは、どこにありますか?</b><br>EC-CUBE 4 系は var/log/prod/ の site-日付.log、3.0 系は app/log/ の site_日付.log、2 系は data/logs/error.log です。管理画面に入れるときは、システム設定の中のログ表示でも読めます。</p>
    <p><b>キャッシュを削除しても大丈夫ですか?</b><br>4 系の var/cache の中身は、消しても次にページを開いたときに作り直されます。商品や注文のデータは入っていません。消すのは var/cache の中だけにして、var をまるごと消さないでください。ログやセッションも var の中にあります。</p>
    <p><b>管理画面にも入れないときは、どうすればいいですか?</b><br>FTP か SSH でサーバーに入り、ログのファイルを直接読みます。4 系でプラグインを入れた直後なら、var/cache の中を消します。それでも開かなければ、サーバーで bin/console eccube:plugin:disable --code=プラグインのコード を実行して、そのプラグインを無効にします。</p>
    <p><b>「システムエラーが発生しました。」と「ページがみつかりません。」は違うものですか?</b><br>違います。「ページがみつかりません。」は URL の間違いか、ページが無いとき(404)、「アクセスできません。」は権限が無いときなど(403)に出ます。「システムエラーが発生しました。」は、プログラムが途中で止まったとき(500)に出ます。</p>
  </div>

  <h2>ログを読んでも、原因が分からないとき</h2>
  <div class="glass">
    <p>うみうしラボの「のれまも」(EC-CUBE 3.0 系・4.0 系〜4.3 系のプラグイン)は、有料の点検で、システムエラーのログを AI が読んで原因を探します。原因がカスタマイズの中にあれば、直す案を作り、承認をもらってから直します。無料のかんたん点検では、ログは読みません。2 系では使えません。</p>
    <p>プラグインなので、管理画面に入れるお店で使います。入れないときは、先に上の 4 を試してください。</p>
    <p class="cta"><a class="btn" href="../">のれまもをくわしく見る</a></p>
  </div>
