// umiushi-lab.com。静的なファイルを出すだけの Worker。
// 1 つだけ仕事がある: 外のページに貼ってある画像が取りに来られた回数を数える (オーナーズストアのページが何回見られたかの目安)。
// 本人 2026-11-24「オーナーズストアのプラグインのページが PV わからん。なんか埋め込めんかな」

// 数える画像。外のページに貼るのは、ここにあるものだけ。足すときはここに 1 行 (/os/ の下は全部数える)
const COUNTED = new Set(['/shisa/explain-thumb.jpg', '/shisa/lift-thumb.jpg']);
const COUNTED_PREFIX = '/os/';
// 数える参照元 (ここ以外から来た分は数えない。自分のサイトの中で表示された分を除くため)
const SOURCES = ['ec-cube.net', 'wordpress.org'];
// 消したページと、その送り先
const GONE = [['/kasane-diary/kion', '/kasane-diary/'], ['/en/kasane-diary/last-year-today', '/en/kasane-diary/']];
const BOT = /bot|crawl|spider|slurp|preview|monitor|curl|wget|python|headless/i;

function today() {
  return new Date(Date.now() + 9 * 3600 * 1000).toISOString().slice(0, 10);
}

function sourceOf(request) {
  let host = '';
  try { host = new URL(request.headers.get('referer') || '').hostname; } catch { return null; }
  return SOURCES.some((s) => host === s || host.endsWith('.' + s)) ? host : null;
}

// URL の形は GitHub Pages のときと同じにする (ストアの審査に出した URL や、外から張られたリンクを変えないため):
//   /noremamo/ → /noremamo/index.html、/noremamo → /noremamo/ へ 301、/tokushoho.html も /tokushoho も 200、無ければ 404.html
async function serve(request, env, url) {
  const at = (p) => env.ASSETS.fetch(new Request(new URL(p, url), request));
  const path = url.pathname;
  if (path.endsWith('/')) {
    const r = await at(path + 'index.html');
    if (r.status !== 404) return r;
  } else {
    const r = await at(path);
    if (r.status !== 404) return r;
    const last = path.slice(path.lastIndexOf('/') + 1);
    if (!last.includes('.')) {
      const h = await at(path + '.html');
      if (h.status !== 404) return h;
      const d = await at(path + '/index.html');
      if (d.status !== 404) return Response.redirect(new URL(path + '/' + url.search, url).toString(), 301);
    }
  }
  const nf = await at('/404.html');
  return new Response(nf.body, { status: 404, headers: nf.headers });
}

// 動画を途中から返す。iPhone の Safari は、頼んだ範囲だけ (206) を返さないサーバーの動画を再生しない。ASSETS は範囲の頼みを無視して 200 で全部返すので、ここで切り出す
async function videoRange(request, res) {
  const m = /^bytes=(\d*)-(\d*)$/.exec(request.headers.get('range') || '');
  if (request.method !== 'GET' || res.status !== 200 || !m || (!m[1] && !m[2])) {
    const all = new Response(res.body, res);
    all.headers.set('accept-ranges', 'bytes');
    return all;
  }
  const buf = await res.arrayBuffer();
  const size = buf.byteLength;
  const start = m[1] ? Number(m[1]) : Math.max(0, size - Number(m[2]));
  const end = m[1] && m[2] ? Math.min(Number(m[2]), size - 1) : size - 1;
  const headers = new Headers(res.headers);
  headers.set('accept-ranges', 'bytes');
  if (start > end) {
    headers.delete('content-length');
    headers.set('content-range', `bytes */${size}`);
    return new Response(null, { status: 416, headers });
  }
  headers.set('content-range', `bytes ${start}-${end}/${size}`);
  headers.set('content-length', String(end - start + 1));
  return new Response(buf.slice(start, end + 1), { status: 206, headers });
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const path = url.pathname;

    // www は付けない形にそろえ、http は https へ (GitHub Pages のときと同じ)。
    // GitHub Pages は http を https へ 301 で送っていたが、Workers に移した 11/24 からは http も 200 で出ていた (2026-11-30 本人が気づいた)
    // 手元の wrangler dev (localhost) は http のまま
    const local = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(url.hostname);
    if (url.hostname === 'www.umiushi-lab.com' || (url.protocol === 'http:' && !local)) {
      url.hostname = 'umiushi-lab.com';
      url.protocol = 'https:';
      url.port = '';
      return Response.redirect(url.toString(), 301);
    }

    // 診断プラグインのページは 2026-12-13 に /shisa/ から /noremamo/ (のれんまもり) へ移した。数える画像 (COUNTED) だけは /shisa/ に残す
    if ((path === '/shisa' || path.startsWith('/shisa/')) && !COUNTED.has(path)) {
      return Response.redirect(new URL('/noremamo' + path.slice('/shisa'.length) + url.search, url).toString(), 301);
    }

    // 「去年の今日は何℃?」の道具は 2026-12-30 に消した(本人「作る必要がない」)。検索や共有で残った URL は、紹介ページへ送る
    for (const [from, to] of GONE) {
      if (path === from || path.startsWith(from + '/')) return Response.redirect(new URL(to, url).toString(), 301);
    }

    const counted = COUNTED.has(path) || path.startsWith(COUNTED_PREFIX);
    if (!counted) {
      const found = await serve(request, env, url);
      let r = path.endsWith('.mp4') ? await videoRange(request, found) : found;
      // 記事と規約の Markdown 版 (AI が読む用。tools/build-pages.py が HTML と一緒に作る)。字の種類を言い、検索には HTML のページのほうを載せてもらう
      if (path.endsWith('.md') && r.status === 200) {
        const base = path.slice(0, -'.md'.length);
        const dir = await env.ASSETS.fetch(new Request(new URL(base + '/index.html', url), { method: 'HEAD' })).catch(() => null);
        r = new Response(r.body, r);
        r.headers.set('content-type', 'text/markdown; charset=utf-8');
        r.headers.set('link', `<https://umiushi-lab.com${base}${dir && dir.status === 200 ? '/' : '.html'}>; rel="canonical"`);
      }
      // 仮の URL (workers.dev) は検索に載せない。本番と同じ中身が 2 か所に出るのを避ける
      if (url.hostname === 'umiushi-lab.com' || r.status >= 300) return r;
      const o = new Response(r.body, r);
      o.headers.set('x-robots-tag', 'noindex');
      return o;
    }

    const res = await env.ASSETS.fetch(request);
    const src = sourceOf(request);
    if (src && request.method === 'GET' && (res.status === 200 || res.status === 304) && !BOT.test(request.headers.get('user-agent') || '')) {
      ctx.waitUntil(
        env.DB.prepare('INSERT INTO hits (day, path, src, n) VALUES (?1, ?2, ?3, 1) ON CONFLICT (day, path, src) DO UPDATE SET n = n + 1')
          .bind(today(), path, src).run().catch(() => {}),
      );
    }
    // 開くたびに確かめに来てもらう (ブラウザに持たれたままだと数えられない)。中身が同じなら 304 で、通信は小さい
    const out = new Response(res.body, res);
    out.headers.set('cache-control', 'no-cache');
    return out;
  },
};
