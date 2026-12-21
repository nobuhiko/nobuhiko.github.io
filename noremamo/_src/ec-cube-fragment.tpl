<!--meta
{
 "path": "ec-cube-fragment/",
 "type": "doc",
 "crumb": "EC-CUBE の /_fragment の確かめ方",
 "title": "EC-CUBE の /_fragment、自分のお店が当たるかの確かめ方(2026 年 12 月) | うみうしラボ",
 "description": "EC-CUBE 公式が 2026 年 11〜12 月に知らせた /_fragment の問題に、自分のお店が当たるかを外から確かめる方法。3.0 系は認証回避の脆弱性(危険度 高)で修正ファイルを当てる。4.0〜4.3 系は fragments 機能が初期で有効で、ECCUBE_AUTH_MAGIC が初期値のままだと悪用のおそれがある。バージョンごとの塞ぎ方と、やってはいけないことをまとめました。",
 "jsonld": [
  {
   "@type": "TechArticle",
   "headline": "EC-CUBE の /_fragment、自分のお店が当たるかの確かめ方(2026 年 12 月)",
   "description": "EC-CUBE 公式が 2026 年 11〜12 月に知らせた /_fragment の問題に、自分のお店が当たるかを外から確かめる方法。3.0 系は認証回避の脆弱性(危険度 高)で修正ファイルを当てる。4.0〜4.3 系は fragments 機能が初期で有効で、ECCUBE_AUTH_MAGIC が初期値のままだと悪用のおそれがある。バージョンごとの塞ぎ方と、やってはいけないことをまとめました。",
   "inLanguage": "ja",
   "datePublished": "2026-12-21",
   "dateModified": "2026-12-21",
   "mainEntityOfPage": "https://umiushi-lab.com/noremamo/ec-cube-fragment/",
   "author": {
    "@type": "Organization",
    "name": "うみうしラボ",
    "url": "https://umiushi-lab.com/"
   },
   "publisher": {
    "@type": "Organization",
    "name": "うみうしラボ",
    "url": "https://umiushi-lab.com/"
   },
   "image": "https://umiushi-lab.com/noremamo/og.png"
  },
  {
   "@type": "FAQPage",
   "mainEntity": [
    {
     "@type": "Question",
     "name": "EC-CUBE の最新版にしていれば、/_fragment は大丈夫ですか?",
     "acceptedAnswer": {
      "@type": "Answer",
      "text": "4.0〜4.3 は、初期の設定で fragments 機能が有効です。最新版にしても、設定を変えるか、Web サーバーで /_fragment を遮断しないと開いたままです。外から開くかは、このページの 4 つの URL で確かめられます。"
     }
    },
    {
     "@type": "Question",
     "name": "ECCUBE_AUTH_MAGIC を新しい値に変えれば解決しますか?",
     "acceptedAnswer": {
      "@type": "Answer",
      "text": "動いているお店では変えないでください。パスワードのハッシュ化に使われている値が変わり、会員と管理者がログインできなくなることがあります(4.0〜4.2 ではすべての会員・管理者)。まず fragments 機能を無効にします。"
     }
    },
    {
     "@type": "Question",
     "name": "3.0 系のお店は何をすればいいですか?",
     "acceptedAnswer": {
      "@type": "Answer",
      "text": "3.0.2〜3.0.18-p7 は、認証を経ずに管理画面の機能まで動かされる脆弱性(危険度 高)に当たります。公式の修正ファイル(3.0.18-p8 用)を当てます。本体をカスタマイズしているお店は、差分を見て手で当てます。"
     }
    }
   ]
  }
 ]
}
-->
<h1>EC-CUBE の /_fragment、自分のお店が当たるかの確かめ方</h1>
  <p class="lead">EC-CUBE 公式が、2026 年 11 月から 12 月にかけて /_fragment という URL の問題を知らせました。3.0 系は認証を経ずに管理画面の機能まで動かされる脆弱性で、危険度は「高」です。4.0〜4.3 系は、初期の設定のままだと同じ入口が開いています。</p>
  <p class="lead">自分のお店が当たるかは、ブラウザで URL を 4 つ開けば分かります。このページでは、その確かめ方と、バージョンごとの塞ぎ方をまとめます。</p>
  <p class="asof">2026 年 12 月 21 日に、下の出典で確かめた内容です。</p>

  <h2>バージョンごとの、何が起きているか</h2>
  <div class="glass">
    <div class="scroll"><table class="ver">
      <thead><tr><th>EC-CUBE</th><th>何が起きているか</th><th>塞ぎ方</th></tr></thead>
      <tbody>
        <tr><th>3.0.2 〜 3.0.18-p7</th><td>/_fragment の署名の鍵が、設置先のフォルダの場所から決まる値のまま。場所を推測した人が正しい署名を作れて、認証なしで管理画面の機能まで動かせる(危険度 高)</td><td>公式の修正ファイル(3.0.18-p8 用)を当てる。一部の環境では設定の追加も要る</td></tr>
        <tr><th>4.0 〜 4.3</th><td>初期の設定で fragments 機能が有効で、/_fragment が外から開く。ECCUBE_AUTH_MAGIC の値を推測・取得されると悪用されるおそれがある。インストーラーを使わずに作ったお店は、初期値(&lt;change.me&gt;)のままのことがある</td><td>fragments 機能を無効にする。すぐできなければ、Web サーバーで /_fragment を遮断する</td></tr>
      </tbody>
    </table></div>
    <p class="src">出典: <a href="https://www.ec-cube.net/info/weakness/20261130/index.php">EC-CUBE 3.0系における認証回避が可能な脆弱性</a>、<a href="https://doc4.ec-cube.net/quickstart/disable_fragments">EC-CUBE 4 開発者向けドキュメント「fragments(ESI)機能の無効化」</a></p>
  </div>

  <h2>外から確かめる</h2>
  <div class="glass">
    <p>お店のドメインに置き換えて、次の 4 つをブラウザで開きます。</p>
    <ul>
      <li><code>https://お店のドメイン/_fragment</code></li>
      <li><code>https://お店のドメイン/index.php/_fragment</code></li>
      <li><code>https://お店のドメイン/%5Ffragment</code></li>
      <li><code>https://お店のドメイン/index.php/%5Ffragment</code></li>
    </ul>
    <p>4 つとも「403 Forbidden」などのエラーになり、<b>お店の画面(EC-CUBE のエラー画面を含む)が出なければ</b>、塞がっています。お店の見た目のページが 1 つでも出たら、その URL は EC-CUBE まで届いています。サブフォルダに置いているお店は、<code>/shop/_fragment</code> のようにフォルダの名前を入れて確かめます。</p>
    <p>あわせて、トップページや商品の一覧が今までどおり出ることも確かめます。</p>
  </div>

  <h2>4.0〜4.3 の塞ぎ方</h2>
  <div class="glass">
    <p><b>1. fragments 機能を無効にする。</b><code>app/config/eccube/packages/framework.yaml</code> の <code>esi</code> と <code>fragments</code> を <code>enabled: false</code> にして、キャッシュを消します。EC-CUBE 本体はこの機能を使っていないので、ブロックの表示などは今までどおり動きます。</p>
    <p>ただし、カスタマイズやプラグインで <code>render_esi()</code> や <code>render_hinclude()</code> を使っているお店、HTTP キャッシュの ESI と組み合わせているお店は、無効にしてはいけません。次の 2 で塞ぎます。</p>
    <p><b>2. Web サーバーで遮断する。</b>Apache なら、同梱の .htaccess の <code>RewriteEngine On</code> の直後に、次の 2 行を足します。</p>
    <pre><code>RewriteCond %{REQUEST_URI} /_fragment
RewriteRule ^ - [F]</code></pre>
    <p>WAF や CDN で遮断するときは、URL をデコードしてから照合する設定か確かめます。<code>%5Ffragment</code> のように文字をエンコードした URL がすり抜けるためです。</p>
    <p><b>やってはいけないこと。</b>動いているお店の ECCUBE_AUTH_MAGIC を変えないでください。パスワードのハッシュ化に使われている値が変わり、会員と管理者がログインできなくなることがあります(4.0〜4.2 ではすべての会員・管理者)。</p>
  </div>

  <h2>あわせて確かめたい、公式の脆弱性</h2>
  <div class="glass">
    <div class="scroll"><table class="ver">
      <thead><tr><th>公開日</th><th>内容</th><th>当たるバージョン</th></tr></thead>
      <tbody>
        <tr><th>2026-03-04</th><td>二要素認証を回避して管理画面に入れる(危険度 中)。管理者の ID とパスワードが漏れていると、二要素認証が効かない</td><td>4.1.0〜4.1.2-p4、4.2.0〜4.2.3-p1、4.3.0〜4.3.1</td></tr>
        <tr><th>2024-07-29</th><td>プラグインを入れるときの入力値チェックの不備(危険度 低)</td><td>4.0.0〜4.0.6-p4、4.1.0〜4.1.2-p3、4.2.0〜4.2.3</td></tr>
        <tr><th>2023-11-06</th><td>サーバーの上でプログラムを動かされる(RCE、危険度 低)</td><td>3.0.0〜3.0.18-p6、4.0.0〜4.0.6-p3、4.1.0〜4.1.2-p2、4.2.0〜4.2.2</td></tr>
      </tbody>
    </table></div>
    <p>どれも、修正ファイルを当てるか、修正の入ったバージョンに上げると直ります。本体をカスタマイズしているお店は、修正ファイルをそのまま上書きできないので、差分を見て手で当てます。</p>
    <p class="src">出典: <a href="https://www.ec-cube.net/info/weakness/">EC-CUBE 公式の脆弱性情報</a></p>
  </div>

  <h2>のれまもで確かめるとき</h2>
  <div class="glass">
    <p>のれまもの「1 回の点検と直し」と「毎日の見張り」では、/_fragment と /index.php/_fragment が外から開くか、ECCUBE_AUTH_MAGIC が初期値や空のままかを確かめます。開いていれば、承認をもらって塞ぎます。動いているお店の鍵は変えません。3.0 のお店は、開発用の index_dev.php も見ます。無料のかんたん点検では、ここは見ていません。</p>
    <p><a href="../">のれまも(カスタマイズした EC-CUBE を、承認ひとつで最新に)</a></p>
  </div>

  <h2>よくある質問</h2>
  <div class="glass faq">
    <details><summary>EC-CUBE の最新版にしていれば、/_fragment は大丈夫ですか?</summary><p>4.0〜4.3 は、初期の設定で fragments 機能が有効です。最新版にしても、設定を変えるか、Web サーバーで /_fragment を遮断しないと開いたままです。外から開くかは、このページの 4 つの URL で確かめられます。</p></details>
    <details><summary>ECCUBE_AUTH_MAGIC を新しい値に変えれば解決しますか?</summary><p>動いているお店では変えないでください。パスワードのハッシュ化に使われている値が変わり、会員と管理者がログインできなくなることがあります(4.0〜4.2 ではすべての会員・管理者)。まず fragments 機能を無効にします。</p></details>
    <details><summary>3.0 系のお店は何をすればいいですか?</summary><p>3.0.2〜3.0.18-p7 は、認証を経ずに管理画面の機能まで動かされる脆弱性(危険度 高)に当たります。公式の修正ファイル(3.0.18-p8 用)を当てます。本体をカスタマイズしているお店は、差分を見て手で当てます。</p></details>
  </div>
