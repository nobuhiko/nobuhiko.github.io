<!--meta
{
 "path": "ec-cube-system-error/",
 "type": "doc",
 "crumb": "EC-CUBE のシステムエラーの調べ方",
 "title": "EC-CUBE「システムエラーが発生しました。」の原因の調べ方と直し方(2 系・3 系・4 系) | うみうしラボ",
 "description": "EC-CUBE で「システムエラーが発生しました。」と出たときの、原因の調べ方と直し方。原因は画面には出ず、ログに残ります。管理画面には入れるときと、管理画面にも入れないときに分けて、ログの場所と読み方、キャッシュやプラグインの直し方をまとめました。",
 "jsonld": [
  {
   "@type": "TechArticle",
   "headline": "EC-CUBE「システムエラーが発生しました。」の原因の調べ方と直し方",
   "description": "EC-CUBE で「システムエラーが発生しました。」と出たときの、原因の調べ方と直し方。原因は画面には出ず、ログに残ります。管理画面には入れるときと、管理画面にも入れないときに分けて、ログの場所と読み方、キャッシュやプラグインの直し方をまとめました。",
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
      "text": "EC-CUBE 4 系は var/log/prod/ の site-日付.log、3.0 系は app/log/ の site_日付.log、2 系は data/logs/error.log です。管理画面では、システム設定の中のログ表示で読めます。"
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
  <p class="lead">「システムエラーが発生しました。大変お手数ですが、サイト管理者までご連絡ください。」の画面には、原因が出ません。原因は、サーバーの中のログに残っています。管理画面を開いてみて、当てはまるほうへ進んでください。</p>
  <ul>
    <li><a href="#admin-ok">管理画面には入れるとき</a>: お店のページや、管理画面の一部がエラーになる</li>
    <li><a href="#admin-ng">管理画面にも入れないとき</a>: ログイン画面も、真っ白かエラーになる</li>
  </ul>
  <p class="asof">2026 年 12 月 31 日に、EC-CUBE 2 系・3.0 系・4 系のソースコードと、検証用のデモ店舗(EC-CUBE 4.3.1-p1、PHP 8.3)で確かめました。</p>

  <h2 id="admin-ok">管理画面には入れるとき</h2>
  <div class="glass">
    <h3>1. 管理画面でログを開く</h3>
    <div class="scroll"><table>
      <thead><tr><th>EC-CUBE</th><th>開く場所</th><th>選ぶファイル</th></tr></thead>
      <tbody>
        <tr><th>4 系</th><td>設定 → システム設定 → ログ表示</td><td><code>site-2026-12-31.log</code>(エラーが出た日)</td></tr>
        <tr><th>3.0 系</th><td>設定 → システム情報設定 → EC-CUBE ログ表示</td><td><code>site_2026-12-31.log</code>(エラーが出た日)</td></tr>
        <tr><th>2 系</th><td>システム設定 → EC-CUBE ログ表示</td><td>エラーログファイル</td></tr>
      </tbody>
    </table></div>
    <p>4 系のログ表示は、開いただけでは空のままです。ファイルを選んで「読み込む」を押すと、新しい行から順に出ます。</p>

    <h3>2. エラーの行を読む</h3>
    <p>4 系では、エラーが出た時刻の近くで「システムエラーが発生しました。」を探します。</p>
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

    <h3>3. ログの言葉から、直し方を決める(4 系)</h3>
    <div class="scroll"><table>
      <thead><tr><th>ログにある言葉</th><th>原因</th><th>直し方</th></tr></thead>
      <tbody>
        <tr><td><code>Class "Plugin\…" not found</code></td><td>プラグインのファイルが無いのに、古いキャッシュが残っている</td><td>キャッシュを消す(下の 4)</td></tr>
        <tr><td><code>Unknown column</code><br><code>no such column</code></td><td>データベースに、プログラムが使う項目が無い。バージョンアップやプラグインの更新の途中で起きる</td><td>バージョンアップなら、「スキーマ更新」と「マイグレーション」が済んでいるかを見る。公式の<a href="https://doc4.ec-cube.net/update43x">手順(4.3 系)</a></td></tr>
        <tr><td><code>….twig</code> と<br><code>Unexpected token</code></td><td>テンプレート(Twig)の書き間違い</td><td>ログにある行を、編集する前の内容に戻す</td></tr>
        <tr><td><code>Call to a member function … on null</code></td><td>あるはずのデータが無いまま、プログラムが進んだ。カスタマイズやプラグインの不具合で起きる</td><td>ファイルの場所から、作った人に行の番号ごと伝える</td></tr>
      </tbody>
    </table></div>

    <h3>4. プラグインを入れた直後なら、キャッシュを消す</h3>
    <p>コンテンツ管理 → キャッシュ管理 で、キャッシュを消します(4 系・3.0 系)。まだ出るなら、プラグイン一覧で、入れたプラグインを無効にします。</p>
    <p>次に入れるときは、コンテンツ管理 → メンテナンス管理 でメンテナンスモードにしてから入れます(4 系)。</p>
  </div>

  <h2 id="admin-ng">管理画面にも入れないとき</h2>
  <div class="glass">
    <p>ログイン画面が真っ白になる、「システムエラーが発生しました。」と出る、サーバーの 500 エラーが出る、のどれかのときです。ここからは、レンタルサーバーのファイルマネージャーか FTP を使います。触ったことが無ければ、下の<a href="#send">そのまま送れる文</a>で制作会社に頼んでください。</p>

    <h3>1. サーバーの中のログを開く</h3>
    <div class="scroll"><table>
      <thead><tr><th>EC-CUBE</th><th>ログのファイル</th></tr></thead>
      <tbody>
        <tr><th>4 系</th><td><code>var/log/prod/site-2026-12-31.log</code>(日付ごと)</td></tr>
        <tr><th>3.0 系</th><td><code>app/log/site_2026-12-31.log</code>(日付ごと)</td></tr>
        <tr><th>2 系</th><td><code>data/logs/error.log</code></td></tr>
      </tbody>
    </table></div>
    <p>4 系では「システムエラーが発生しました。」か「CRITICAL」の行を探します。読み方は、<a href="#admin-ok">管理画面には入れるとき</a>の 2 と同じです。</p>
    <p>それらしい行が無ければ、EC-CUBE が動き出す前に止まっていることがあります。レンタルサーバーの管理画面で「エラーログ」を見ます。</p>

    <h3>2. ログの言葉から、直し方を決める(4 系)</h3>
    <div class="scroll"><table>
      <thead><tr><th>ログにある言葉</th><th>原因</th><th>直し方</th></tr></thead>
      <tbody>
        <tr><td><code>Parse error</code></td><td>プログラムの書き間違い。カスタマイズやプラグインのファイルを替えた直後に起きる</td><td>ログにあるファイルを、替える前のものに戻す</td></tr>
        <tr><td><code>Unable to create the</code> … <code>directory</code></td><td><code>var/cache</code> に書き込めない</td><td><code>var</code> の持ち主と書き込みの権限を直す。公式の<a href="https://doc4.ec-cube.net/quickstart/permission">パーミッションの設定</a></td></tr>
        <tr><td><code>Connection refused</code><br><code>Access denied</code></td><td>データベースにつながらない</td><td>サーバー会社の障害のお知らせを見る。次に <code>.env</code> の <code>DATABASE_URL</code> を見る</td></tr>
      </tbody>
    </table></div>

    <h3>3. プラグインを入れた直後なら、キャッシュを消す(4 系)</h3>
    <p><code>var/cache/</code> の中のフォルダーを消します。次にページを開いたときに作り直されます。<code>var</code> はまるごと消しません。</p>
    <p>まだ開かなければ、入れたプラグインを無効にします。SSH でサーバーに入り、EC-CUBE の場所で次のコマンドを動かします。</p>
    <pre>bin/console eccube:plugin:disable --code=(プラグインのコード)</pre>
    <p class="src">出典: <a href="https://doc4.ec-cube.net/plugin_error">EC-CUBE 4 開発者向けドキュメント(プラグインのエラー)</a></p>
  </div>

  <h2>公開中のお店で、してはいけないこと</h2>
  <div class="glass">
    <ul>
      <li><b><code>.env</code> を <code>APP_DEBUG=1</code> にする。</b>画面にくわしい原因が出ますが、お店に来た人にも見えます。公式の資料も、公開するサイトでは必ず無効にするよう書いています。</li>
      <li><b>ログをそのまま公開の場所に貼る。</b>お店に来た人の IP アドレスなどが入っています。質問するときは、起きたこと・ファイルの場所・行の番号だけを写します。</li>
    </ul>
    <p>注文の途中で出ていたときは、受注管理と決済会社の管理画面を見比べて、お金だけ払われた注文が無いかも確かめます。</p>
    <p class="src">出典: <a href="https://doc4.ec-cube.net/debug_mode">EC-CUBE 4 開発者向けドキュメント「デバッグモード」</a></p>
  </div>

  <h2 id="send">制作会社やプラグインの作者に、そのまま送れる文</h2>
  <div class="glass">
    <pre>EC-CUBE で「システムエラーが発生しました。」と出ています。原因を調べてください。
出るページ: (URL)
管理画面: (入れる / 真っ白かエラーで入れない)
最初に気づいた日時: (日時)
出る条件: (いつも / ログインしたときだけ / 注文のときだけ)
直前に変えたもの: (プラグイン・テンプレート・PHP のバージョン・サーバー / なし)
EC-CUBE と PHP のバージョン: (分かれば)
ログの行: (起きたこと、ファイルの場所、行の番号。分かれば)</pre>
    <p>PHP のバージョンを変えた直後なら、<a href="../ec-cube-php/">EC-CUBE と PHP のバージョン対応表</a>で、お店の EC-CUBE が動く PHP かを先に見ます。</p>
  </div>

  <h2>よくある質問</h2>
  <div class="glass">
    <p><b>EC-CUBE のシステムエラーのログは、どこにありますか?</b><br>EC-CUBE 4 系は var/log/prod/ の site-日付.log、3.0 系は app/log/ の site_日付.log、2 系は data/logs/error.log です。管理画面では、システム設定の中のログ表示で読めます。</p>
    <p><b>キャッシュを削除しても大丈夫ですか?</b><br>4 系の var/cache の中身は、消しても次にページを開いたときに作り直されます。商品や注文のデータは入っていません。消すのは var/cache の中だけにして、var をまるごと消さないでください。ログやセッションも var の中にあります。</p>
    <p><b>「システムエラーが発生しました。」と「ページがみつかりません。」は違うものですか?</b><br>違います。「ページがみつかりません。」は URL の間違いか、ページが無いとき(404)、「アクセスできません。」は権限が無いときなど(403)に出ます。「システムエラーが発生しました。」は、プログラムが途中で止まったとき(500)に出ます。</p>
  </div>

  <h2>ログを読んでも、原因が分からないとき</h2>
  <div class="glass">
    <p>うみうしラボの「のれまも」は、EC-CUBE の管理画面から使うプラグインです(3.0 系・4.0 系〜4.3 系)。有料の点検で、システムエラーのログを AI が読んで原因を探します。原因がカスタマイズの中にあれば、直す案を作り、承認をもらってから直します。無料のかんたん点検では、ログは読みません。</p>
    <p>管理画面も真っ白やシステムエラーになっているあいだは、使えません。</p>
    <p class="cta"><a class="btn" href="../">のれまもをくわしく見る</a></p>
  </div>
