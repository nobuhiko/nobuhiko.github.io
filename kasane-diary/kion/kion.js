// 「去年の今日は何°C?」の道具(日本語 /kasane-diary/kion/ と英語 /en/kasane-diary/last-year-today/ で共通)。
// 気温は Open-Meteo(アプリと同じ)。位置は小数第 1 位(約 10km)に丸めてから問い合わせる。サーバーには何も残さない。
(() => {
  const root = document.getElementById('kion');
  if (!root) return;
  const LANG = document.documentElement.lang === 'ja' ? 'ja' : 'en';

  const T = {
    ja: {
      defaultPlace: { name: '東京', lat: 35.69, lon: 139.69 },
      today: 'きょう', thisDay: 'この日', yearsAgo: (n) => (n === 1 ? '去年' : n === 2 ? '一昨年' : `${n} 年前`),
      md: (m, d) => `${m}月${d}日`, ymd: (y, m, d) => `${y}年${m}月${d}日`,
      loading: '気温を調べています…', notFound: '見つかりませんでした。市区町村名で試してください(例: 世田谷区、釧路市)。',
      geoDenied: '現在地を使えませんでした。地名で探してください。', failed: '気温を取れませんでした。少し待ってからもう一度お試しください。',
      pick: 'どれですか?', noData: 'データなし',
      headline: (p, label, tMax, prev, diff) => prev == null
        ? `${p}の${label}の最高気温は ${tMax}°C。`
        : `${p}の${label}の最高気温は ${tMax}°C。去年の同じ日(${prev}°C)より ${diffWord(diff)}。`,
      forecast: '予報', max: '最高', min: '最低',
      share: (p, label, tMax, prev, diff) => prev == null
        ? `${p}、${label}の最高気温は${tMax}°C。去年の同じ日は?`
        : `${p}、${label}の最高気温は${tMax}°C。去年の同じ日は${prev}°Cで、${diffWord(diff)}。`,
      hashtag: '去年の今日',
      copied: 'リンクをコピーしました',
    },
    en: {
      defaultPlace: { name: 'London', lat: 51.51, lon: -0.13 },
      today: 'today', thisDay: 'this day', yearsAgo: (n) => (n === 1 ? 'Last year' : `${n} years ago`),
      md: (m, d) => new Date(2000, m - 1, d).toLocaleDateString('en', { month: 'short', day: 'numeric' }),
      ymd: (y, m, d) => new Date(y, m - 1, d).toLocaleDateString('en', { year: 'numeric', month: 'short', day: 'numeric' }),
      loading: 'Looking up temperatures…', notFound: 'No place found. Try a city name.',
      geoDenied: 'Could not use your location. Search by place name instead.', failed: 'Could not get the temperatures. Please try again in a moment.',
      pick: 'Which one?', noData: 'No data',
      headline: (p, label, tMax, prev, diff) => prev == null
        ? `High ${label} in ${p}: ${tMax}°C.`
        : `High ${label} in ${p}: ${tMax}°C, ${diffWord(diff)} the same day last year (${prev}°C).`,
      forecast: 'forecast', max: 'High', min: 'Low',
      share: (p, label, tMax, prev, diff) => prev == null
        ? `${p}: high of ${tMax}°C ${label}. What was it last year?`
        : `${p}: high of ${tMax}°C ${label}, ${diffWord(diff)} the same day last year (${prev}°C).`,
      hashtag: 'ThisDayLastYear',
      copied: 'Link copied',
    },
  }[LANG];

  function diffWord(d) {
    const a = Math.abs(d).toFixed(1).replace(/\.0$/, '');
    if (LANG === 'ja') return Math.abs(d) < 0.5 ? 'ほぼ同じ' : d > 0 ? `${a}°C 高い` : `${a}°C 低い`;
    return Math.abs(d) < 0.5 ? 'about the same as' : d > 0 ? `${a}°C warmer than` : `${a}°C colder than`;
  }

  // 天気(WMO コード)→ 絵と言葉
  function weather(code) {
    const c = code ?? -1;
    const w = c === 0 ? ['☀️', '快晴', 'Clear'] : c <= 2 ? ['🌤️', '晴れ', 'Mostly sunny'] : c === 3 ? ['☁️', 'くもり', 'Cloudy']
      : c <= 48 ? ['🌫️', '霧', 'Fog'] : c <= 57 ? ['🌦️', '霧雨', 'Drizzle'] : c <= 67 ? ['🌧️', '雨', 'Rain']
      : c <= 77 ? ['❄️', '雪', 'Snow'] : c <= 82 ? ['🌦️', 'にわか雨', 'Showers'] : c <= 86 ? ['🌨️', 'にわか雪', 'Snow showers']
      : c <= 99 ? ['⛈️', '雷雨', 'Thunderstorm'] : ['', '', ''];
    return { icon: w[0], label: LANG === 'ja' ? w[1] : w[2] };
  }

  const $ = (s) => root.querySelector(s);
  const form = $('#kion-form'), input = $('#kion-q'), dateIn = $('#kion-date'), status = $('#kion-status'),
    picks = $('#kion-picks'), out = $('#kion-out');
  const track = (name, params) => { try { window.gtag && gtag('event', name, params || {}); } catch (e) {} };

  // ---- Open-Meteo ----
  const FORECAST = 'https://api.open-meteo.com/v1/forecast';
  const FORECAST_FALLBACK = 'https://historical-forecast-api.open-meteo.com/v1/forecast'; // api.open-meteo.com が日本から返事をしない日があった(アプリと同じ控え)
  const ARCHIVE = 'https://archive-api.open-meteo.com/v1/archive';
  const GEOCODE = 'https://geocoding-api.open-meteo.com/v1/search';
  const DAILY = 'temperature_2m_max,temperature_2m_min,weather_code';
  const r1 = (x) => Math.round(x * 10) / 10;

  async function getJson(url, ms = 12000) {
    const ac = new AbortController();
    const t = setTimeout(() => ac.abort(), ms);
    try {
      const res = await fetch(url, { signal: ac.signal });
      const j = await res.json();
      if (!res.ok || j.error) throw new Error(j.reason || `HTTP ${res.status}`);
      return j;
    } finally { clearTimeout(t); }
  }
  const qs = (o) => new URLSearchParams(o).toString();

  async function daily(kind, lat, lon, start, end) {
    const q = qs({ latitude: r1(lat), longitude: r1(lon), start_date: start, end_date: end, daily: DAILY, timezone: 'auto' });
    if (kind === 'archive') return getJson(`${ARCHIVE}?${q}`);
    try { return await getJson(`${FORECAST}?${q}`, 8000); } catch (e) { return getJson(`${FORECAST_FALLBACK}?${q}`); }
  }

  // 地名の言い換え(アプリの geocodeQueries と同じ考え。Open-Meteo の地名検索は「釧路」は 0 件で「釧路市」なら当たる、のようにまちまち)
  function queries(s) {
    const base = s.trim().replace(/\s+/g, LANG === 'ja' ? '' : ' ');
    if (LANG !== 'ja') return [base];
    const noPref = base.replace(/^(北海道|東京都|大阪府|京都府|.{2,3}?県)(?=.)/, '');
    const out = [base, noPref];
    for (const b of [base, noPref]) if (/[市区町村]$/.test(b) && b.length > 2) out.push(b.slice(0, -1));
    const stem = noPref.replace(/[市区町村]$/, '');
    for (const suf of ['市', '区', '町', '村']) out.push(stem + suf);
    return [...new Set(out.filter(Boolean))];
  }
  async function geocode(s) {
    for (const name of queries(s)) {
      const j = await getJson(`${GEOCODE}?${qs({ name, count: 6, language: LANG, format: 'json' })}`);
      if (j.results && j.results.length) return j.results;
    }
    return [];
  }

  // ---- 日付 ----
  const pad = (n) => String(n).padStart(2, '0');
  const iso = (y, m, d) => `${y}-${pad(m)}-${pad(d)}`;
  // 2/29 は、うるう年でない年は 2/28 にする
  const sameDay = (y, m, d) => (m === 2 && d === 29 && !(y % 4 === 0 && (y % 100 !== 0 || y % 400 === 0)) ? iso(y, 2, 28) : iso(y, m, d));
  const localToday = () => { const n = new Date(); return iso(n.getFullYear(), n.getMonth() + 1, n.getDate()); };
  const addDays = (s, k) => { const d = new Date(s + 'T00:00:00Z'); d.setUTCDate(d.getUTCDate() + k); return d.toISOString().slice(0, 10); };
  dateIn.max = addDays(localToday(), 14);
  dateIn.min = '1945-01-01';

  // ---- 状態 ----
  let place = null; // { name, lat, lon }
  const YEARS = 3;

  function setStatus(msg) { status.textContent = msg || ''; }

  function readUrl() {
    const p = new URLSearchParams(location.search);
    const lat = parseFloat(p.get('lat')), lon = parseFloat(p.get('lon'));
    if (p.get('date') && /^\d{4}-\d\d-\d\d$/.test(p.get('date'))) dateIn.value = p.get('date');
    if (isFinite(lat) && isFinite(lon)) return { name: p.get('name') || `${lat}, ${lon}`, lat, lon };
    try { const s = JSON.parse(localStorage.getItem('kion-place') || 'null'); if (s && isFinite(s.lat)) return s; } catch (e) {}
    return null;
  }
  function shareUrl() {
    const u = new URL(location.href.split('?')[0]);
    u.search = qs({ name: place.name, lat: r1(place.lat), lon: r1(place.lon), ...(dateIn.value && dateIn.value !== localToday() ? { date: dateIn.value } : {}) });
    return u.toString();
  }

  async function lookup(p, why) {
    place = { name: p.name, lat: r1(p.lat), lon: r1(p.lon) };
    try { localStorage.setItem('kion-place', JSON.stringify(place)); } catch (e) {}
    picks.innerHTML = '';
    setStatus(T.loading);
    out.setAttribute('aria-busy', 'true');
    const isToday = !dateIn.value || dateIn.value === localToday();
    try {
      // まず「この日」の、その土地の日付を決める(きょうなら現地のきょう)
      let target = dateIn.value || localToday();
      const now = await daily('forecast', place.lat, place.lon, target, target).catch(() => null);
      let cur = now && now.daily ? now.daily : null;
      if (!cur || cur.temperature_2m_max[0] == null) {
        const a = await daily('archive', place.lat, place.lon, target, target).catch(() => null);
        cur = a && a.daily ? a.daily : cur;
      }
      const [y, m, d] = target.split('-').map(Number);
      const past = await Promise.all(Array.from({ length: YEARS }, (_, i) => {
        const day = sameDay(y - i - 1, m, d);
        return daily('archive', place.lat, place.lon, day, day).then((j) => ({ year: y - i - 1, j })).catch(() => ({ year: y - i - 1, j: null }));
      }));
      const rows = [{ year: y, n: 0, d: cur }].concat(past.map((p, i) => ({ year: p.year, n: i + 1, d: p.j && p.j.daily })))
        .map((r) => ({
          year: r.year, n: r.n,
          max: r.d && r.d.temperature_2m_max[0] != null ? r1(r.d.temperature_2m_max[0]) : null,
          min: r.d && r.d.temperature_2m_min[0] != null ? r1(r.d.temperature_2m_min[0]) : null,
          code: r.d ? r.d.weather_code[0] : null,
        }));
      if (rows.every((r) => r.max == null)) throw new Error('no data');
      render(rows, { y, m, d, isToday, forecast: target >= localToday() });
      setStatus('');
      track('kion_lookup', { how: why, years: rows.filter((r) => r.max != null).length, is_today: isToday });
    } catch (e) {
      setStatus(T.failed);
      track('kion_error', { message: String(e && e.message).slice(0, 80) });
    } finally {
      out.removeAttribute('aria-busy');
    }
  }

  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const deg = (v) => (v == null ? '–' : `${v.toFixed(1).replace(/\.0$/, '')}°`);

  function render(rows, { y, m, d, isToday, forecast }) {
    const label = isToday ? T.today : (LANG === 'ja' ? T.md(m, d) : `on ${T.md(m, d)}`);
    const now = rows[0], last = rows[1];
    const diff = now.max != null && last.max != null ? r1(now.max - last.max) : null;
    const head = now.max != null ? T.headline(esc(place.name), label, deg(now.max).slice(0, -1), last.max != null ? deg(last.max).slice(0, -1) : null, diff) : '';

    // 最低〜最高の帯を、4 年分おなじ目盛りで並べる
    const vals = rows.flatMap((r) => [r.max, r.min]).filter((v) => v != null);
    const lo = Math.floor(Math.min(...vals) / 5) * 5, hi = Math.ceil(Math.max(...vals) / 5) * 5 || lo + 5;
    const pos = (v) => ((v - lo) / (hi - lo || 1)) * 100;
    const ticks = []; for (let t = lo; t <= hi; t += 5) ticks.push(t);

    const rowHtml = rows.map((r) => {
      const w = weather(r.code);
      const name = r.n === 0 ? (isToday ? (LANG === 'ja' ? 'きょう' : 'Today') : String(r.year)) : T.yearsAgo(r.n);
      const [, sm, sd] = sameDay(r.year, m, d).split('-').map(Number);
      const sub = T.ymd(r.year, sm, sd) + (r.n === 0 && forecast ? ` · ${T.forecast}` : '');
      const bar = r.max == null || r.min == null
        ? `<span class="nodata">${T.noData}</span>`
        : `<span class="range${r.n === 0 ? ' now' : ''}" style="left:${pos(r.min)}%;width:${Math.max(pos(r.max) - pos(r.min), 1.5)}%"></span>
           <span class="v vmin" style="right:${100 - pos(r.min)}%">${deg(r.min)}</span>
           <span class="v vmax" style="left:${pos(r.max)}%">${deg(r.max)}</span>`;
      return `<li class="row${r.n === 0 ? ' is-now' : ''}">
        <div class="who"><b>${name}</b><small>${sub}</small></div>
        <div class="wx" title="${esc(w.label)}"><span aria-hidden="true">${w.icon}</span><small>${esc(w.label)}</small></div>
        <div class="track" role="img" aria-label="${esc(name)} ${T.min} ${deg(r.min)} ${T.max} ${deg(r.max)}">${bar}</div>
      </li>`;
    }).join('');

    out.innerHTML = `
      <p class="kion-head">${head}</p>
      <ol class="kion-rows">${rowHtml}</ol>
      <div class="kion-axisrow" aria-hidden="true"><div class="kion-axis">${ticks.map((t) => `<span style="left:${pos(t)}%">${t}°</span>`).join('')}</div></div>
      <table class="kion-table"><caption>${esc(place.name)}</caption>
        <thead><tr><th></th><th>${T.max}</th><th>${T.min}</th></tr></thead>
        <tbody>${rows.map((r) => `<tr><th>${r.year}</th><td>${deg(r.max)}</td><td>${deg(r.min)}</td></tr>`).join('')}</tbody></table>
      <div class="kion-share">
        <a class="sbtn" data-to="x" target="_blank" rel="noopener">X</a>
        <a class="sbtn" data-to="threads" target="_blank" rel="noopener">Threads</a>
        <a class="sbtn" data-to="line" target="_blank" rel="noopener">LINE</a>
        <button class="sbtn" type="button" data-to="copy">${LANG === 'ja' ? 'リンクをコピー' : 'Copy link'}</button>
      </div>`;

    const url = shareUrl();
    const text = now.max != null ? T.share(place.name, label, deg(now.max).slice(0, -1), last.max != null ? deg(last.max).slice(0, -1) : null, diff) : '';
    const enc = encodeURIComponent;
    const links = {
      x: `https://x.com/intent/post?text=${enc(text)}&url=${enc(url)}&hashtags=${enc(T.hashtag)}`,
      threads: `https://www.threads.net/intent/post?text=${enc(`${text} #${T.hashtag}\n${url}`)}`,
      line: `https://social-plugins.line.me/lineit/share?url=${enc(url)}&text=${enc(text)}`,
    };
    out.querySelectorAll('.sbtn').forEach((b) => {
      const to = b.dataset.to;
      if (links[to]) b.href = links[to];
      b.addEventListener('click', () => {
        track('kion_share', { to });
        if (to === 'copy') {
          (navigator.clipboard ? navigator.clipboard.writeText(url) : Promise.reject()).then(() => setStatus(T.copied), () => prompt('URL', url));
        }
      });
    });
    history.replaceState(null, '', url);
  }

  // ---- 操作 ----
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const s = input.value.trim();
    if (!s) { if (place) lookup(place, 'date'); return; }
    setStatus(T.loading);
    try {
      const rs = await geocode(s);
      if (!rs.length) { setStatus(T.notFound); track('kion_notfound'); return; }
      const toPlace = (r) => ({ name: r.name, lat: r.latitude, lon: r.longitude });
      if (rs.length === 1 || rs[0].name === s && rs.filter((r) => r.name === s).length === 1) { lookup(toPlace(rs[0]), 'search'); return; }
      setStatus(T.pick);
      picks.innerHTML = rs.map((r, i) => `<button type="button" data-i="${i}">${esc(r.name)}<small>${esc([r.admin1, r.country].filter(Boolean).join(', '))}</small></button>`).join('');
      picks.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => lookup(toPlace(rs[Number(b.dataset.i)]), 'search')));
    } catch (err) { setStatus(T.failed); }
  });

  $('#kion-here').addEventListener('click', () => {
    if (!navigator.geolocation) { setStatus(T.geoDenied); return; }
    setStatus(T.loading);
    navigator.geolocation.getCurrentPosition(
      (p) => lookup({ name: LANG === 'ja' ? '現在地' : 'your location', lat: p.coords.latitude, lon: p.coords.longitude }, 'here'),
      () => setStatus(T.geoDenied),
      { enableHighAccuracy: false, timeout: 10000, maximumAge: 600000 },
    );
  });

  dateIn.addEventListener('change', () => { if (place) lookup(place, 'date'); });

  root.querySelectorAll('[data-city]').forEach((b) => b.addEventListener('click', () => {
    const [name, lat, lon] = b.dataset.city.split(',');
    input.value = '';
    lookup({ name, lat: Number(lat), lon: Number(lon) }, 'chip');
  }));

  // アプリへの導線のクリック
  document.querySelectorAll('[data-cta]').forEach((a) => a.addEventListener('click', () => track('kion_cta', { store: a.dataset.cta })));

  if (!dateIn.value) dateIn.value = localToday();
  lookup(readUrl() || T.defaultPlace, 'first');
})();
