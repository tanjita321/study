/* 題目圖示、手寫畫布、語音朗讀、音效 */
(function () {
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  function clockSVG(h, m, size = 130) {
    h = +h; m = +m;
    let s = `<svg class="clock" width="${size}" height="${size}" viewBox="0 0 100 100"><circle cx="50" cy="50" r="46" fill="#fff" stroke="#555" stroke-width="3"/>`;
    for (let i = 1; i <= 12; i++) {
      const t = (i * 30 - 90) * Math.PI / 180;
      s += `<text x="${50 + 36 * Math.cos(t)}" y="${50 + 36 * Math.sin(t) + 4.5}" font-size="12" text-anchor="middle" fill="#333" font-weight="700">${i}</text>`;
    }
    for (let i = 0; i < 60; i++) {
      const t = (i * 6) * Math.PI / 180, r1 = i % 5 ? 44 : 42;
      s += `<line x1="${50 + r1 * Math.cos(t)}" y1="${50 + r1 * Math.sin(t)}" x2="${50 + 46 * Math.cos(t)}" y2="${50 + 46 * Math.sin(t)}" stroke="#999" stroke-width="${i % 5 ? .6 : 1.4}"/>`;
    }
    const ha = ((h % 12) * 30 + m * 0.5 - 90) * Math.PI / 180, ma = (m * 6 - 90) * Math.PI / 180;
    s += `<line x1="50" y1="50" x2="${50 + 22 * Math.cos(ha)}" y2="${50 + 22 * Math.sin(ha)}" stroke="#e8710a" stroke-width="5" stroke-linecap="round"/>`;
    s += `<line x1="50" y1="50" x2="${50 + 34 * Math.cos(ma)}" y2="${50 + 34 * Math.sin(ma)}" stroke="#1a73e8" stroke-width="3" stroke-linecap="round"/>`;
    s += `<circle cx="50" cy="50" r="3.5" fill="#333"/></svg>`;
    return s;
  }
  function shapeSVG(k, size = 80) {
    const c = { triangle: '#f28b82', circle: '#8ab4f8', square: '#81c995', rect: '#fdd663' }[k] || '#ccc';
    const inner = {
      triangle: `<polygon points="50,8 94,88 6,88" fill="${c}" stroke="#555" stroke-width="3"/>`,
      circle: `<circle cx="50" cy="50" r="42" fill="${c}" stroke="#555" stroke-width="3"/>`,
      square: `<rect x="12" y="12" width="76" height="76" fill="${c}" stroke="#555" stroke-width="3"/>`,
      rect: `<rect x="4" y="26" width="92" height="48" fill="${c}" stroke="#555" stroke-width="3"/>`,
    }[k] || '';
    return `<svg class="shape" width="${size}" height="${size}" viewBox="0 0 100 100">${inner}</svg>`;
  }
  function barSVG(len, color) {
    const u = 26, w = len * u + 30;
    return `<svg class="bar" width="${w}" height="34" viewBox="0 0 ${w} 34"><line x1="2" y1="0" x2="2" y2="34" stroke="#999" stroke-dasharray="3 3"/><rect x="2" y="7" width="${len * u}" height="20" rx="4" fill="${esc(color)}" stroke="#555" stroke-width="1.5"/><polygon points="${len * u + 2},7 ${len * u + 26},17 ${len * u + 2},27" fill="#f7d7a8" stroke="#555" stroke-width="1.5"/></svg>`;
  }
  function measureSVG(n) {
    const u = 34, w = n * u + 40;
    let s = `<svg class="measure" width="${w}" height="70" viewBox="0 0 ${w} 70">`;
    s += `<rect x="2" y="6" width="${n * u - 18}" height="18" rx="3" fill="#fdd663" stroke="#555"/><polygon points="${n * u - 16},6 ${n * u + 2},15 ${n * u - 16},24" fill="#f7d7a8" stroke="#555"/>`;
    for (let i = 0; i < n; i++) s += `<rect x="${2 + i * u + 2}" y="38" width="${u - 4}" height="16" rx="8" fill="none" stroke="#5f6368" stroke-width="2.5"/><rect x="${2 + i * u + 7}" y="42" width="${u - 14}" height="8" rx="4" fill="none" stroke="#5f6368" stroke-width="2"/>`;
    return s + '</svg>';
  }
  function tensSVG(t, o) {
    t = +t; o = +o;
    const W = t * 34 + o * 26 + 10;
    let s = `<svg class="tens" width="${W}" height="190" viewBox="0 0 ${W} 190">`;
    for (let i = 0; i < t; i++) for (let j = 0; j < 10; j++) s += `<rect x="${4 + i * 34}" y="${4 + j * 18}" width="24" height="17" fill="#8ab4f8" stroke="#1a73e8"/>`;
    for (let k = 0; k < o; k++) s += `<rect x="${4 + t * 34 + k * 26}" y="${166}" width="20" height="17" fill="#f28b82" stroke="#c5221f"/>`;
    return s + '</svg>';
  }
  function pics(e, n) {
    n = +n;
    let s = '<span class="pics">';
    for (let i = 0; i < n; i++) s += `<span class="pic">${esc(e)}</span>` + ((i + 1) % 5 === 0 && i + 1 < n ? '<span class="gap"></span>' : '');
    return s + '</span>';
  }

  /* ---------- 一下新增的圖 ---------- */
  // 錢幣：{{coins:50,10,10,5,1}}，100 是紙鈔
  function coinsSVG(list) {
    const vals = list.split(',').map(Number).filter(Boolean);
    const R0 = { 1: 15, 5: 18, 10: 21, 50: 24 };
    const FILL = { 1: '#e3b26a', 5: '#d5d9df', 10: '#dfe3ea', 50: '#f3d05a' };
    let x = 4, s = '';
    for (const v of vals) {
      if (v >= 100) {
        s += `<g><rect x="${x}" y="8" width="96" height="48" rx="5" fill="${v >= 1000 ? '#a7c7f2' : '#f4a7a7'}" stroke="#8a4b4b" stroke-width="2"/><rect x="${x + 6}" y="14" width="84" height="36" rx="3" fill="none" stroke="#fff" stroke-width="1.5"/><text x="${x + 48}" y="40" font-size="20" font-weight="800" text-anchor="middle" fill="#6b2b2b">${v}</text></g>`;
        x += 104;
      } else {
        const r = R0[v] || 18;
        s += `<g><circle cx="${x + r}" cy="32" r="${r}" fill="${FILL[v] || '#ddd'}" stroke="#777" stroke-width="2"/><circle cx="${x + r}" cy="32" r="${r - 4}" fill="none" stroke="#fff" stroke-width="1.2"/><text x="${x + r}" y="${32 + r * 0.33}" font-size="${r * 0.95}" font-weight="800" text-anchor="middle" fill="#444">${v}</text></g>`;
        x += 2 * r + 6;
      }
    }
    return `<svg class="coins" width="${x}" height="64" viewBox="0 0 ${x} 64">${s}</svg>`;
  }
  // 十格框：{{tenframe:9:4}} 左框 9 個紅點、右框 4 個藍點
  function tenframeSVG(a, b) {
    a = +a; b = +b;
    const c = 30, frames = b > 0 || a > 10 ? 2 : 1, W = frames * (5 * c + 16);
    let s = `<svg class="tenframe" width="${W}" height="${2 * c + 8}" viewBox="0 0 ${W} ${2 * c + 8}">`;
    for (let f = 0; f < frames; f++) {
      const ox = 4 + f * (5 * c + 16), n = f === 0 ? Math.min(a, 10) : (a > 10 ? a - 10 : b), col = f === 0 ? '#e8453c' : (a > 10 ? '#e8453c' : '#1a73e8');
      for (let i = 0; i < 10; i++) {
        const x = ox + (i % 5) * c, y = 4 + Math.floor(i / 5) * c;
        s += `<rect x="${x}" y="${y}" width="${c}" height="${c}" fill="#fff" stroke="#555" stroke-width="1.5"/>`;
        if (i < n) s += `<circle cx="${x + c / 2}" cy="${y + c / 2}" r="${c / 2 - 5}" fill="${col}"/>`;
      }
    }
    return s + '</svg>';
  }
  // 積木：{{cubes:3,2,1}} 每一疊幾個，從左到右
  function cubesSVG(list) {
    const hs = list.split(',').map(Number), u = 30, d = 12;
    const W = hs.length * u + d + 8, H = Math.max(...hs) * u + d + 8;
    let s = `<svg class="cubes" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">`;
    hs.forEach((h, i) => {
      for (let k = 0; k < h; k++) {
        const x = 4 + i * u, y = H - 4 - (k + 1) * u;
        s += `<polygon points="${x + u},${y} ${x + u + d},${y - d} ${x + u + d},${y + u - d} ${x + u},${y + u}" fill="#e0a64c" stroke="#7a5216" stroke-width="1.2"/>`;
        s += `<polygon points="${x},${y} ${x + d},${y - d} ${x + u + d},${y - d} ${x + u},${y}" fill="#ffd98a" stroke="#7a5216" stroke-width="1.2"/>`;
        s += `<rect x="${x}" y="${y}" width="${u}" height="${u}" fill="#f6bd60" stroke="#7a5216" stroke-width="1.2"/>`;
      }
    });
    return s + '</svg>';
  }
  // 立體形體：{{solid:ball|cyl|cube|box}}
  function solidSVG(k, size = 90) {
    const inner = {
      ball: `<circle cx="50" cy="50" r="40" fill="#8ab4f8" stroke="#555" stroke-width="2.5"/><path d="M10,50 Q50,72 90,50" fill="none" stroke="#555" stroke-width="1.5" stroke-dasharray="4 3"/><ellipse cx="36" cy="34" rx="10" ry="6" fill="#fff" opacity=".6"/>`,
      cyl: `<path d="M22,22 L22,80 A28,10 0 0 0 78,80 L78,22" fill="#81c995" stroke="#555" stroke-width="2.5"/><ellipse cx="50" cy="22" rx="28" ry="10" fill="#b7e1c1" stroke="#555" stroke-width="2.5"/>`,
      cube: `<polygon points="18,34 34,18 82,18 66,34" fill="#ffd98a" stroke="#555" stroke-width="2.5"/><polygon points="66,34 82,18 82,66 66,82" fill="#e0a64c" stroke="#555" stroke-width="2.5"/><rect x="18" y="34" width="48" height="48" fill="#f6bd60" stroke="#555" stroke-width="2.5"/>`,
      box: `<polygon points="6,44 20,30 94,30 80,44" fill="#f8b4b0" stroke="#555" stroke-width="2.5"/><polygon points="80,44 94,30 94,62 80,76" fill="#d9776f" stroke="#555" stroke-width="2.5"/><rect x="6" y="44" width="74" height="32" fill="#f28b82" stroke="#555" stroke-width="2.5"/>`,
    }[k] || '';
    return `<svg class="solid" width="${size}" height="${size}" viewBox="0 0 100 100">${inner}</svg>`;
  }
  // 用圖形拼成的圖：{{fig:house|rocket|robot}}
  function figSVG(k) {
    const T = (p, c = '#f28b82') => `<polygon points="${p}" fill="${c}" stroke="#555" stroke-width="2.5"/>`;
    const Q = (x, y, w, h, c) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}" stroke="#555" stroke-width="2.5"/>`;
    const C = (x, y, r, c = '#8ab4f8') => `<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" stroke="#555" stroke-width="2.5"/>`;
    const f = {
      house: [160, 150, T('20,70 80,20 140,70') + Q(30, 70, 100, 70, '#81c995') + Q(45, 85, 30, 30, '#8ab4f8') + Q(90, 90, 26, 50, '#fdd663') + C(145, 25, 12, '#fdd663')],
      rocket: [140, 190, T('70,8 45,55 95,55') + Q(45, 55, 50, 90, '#fdd663') + C(70, 80, 10) + C(70, 112, 10) + T('45,110 20,150 45,145') + T('95,110 120,150 95,145')],
      robot: [170, 200, T('85,5 70,30 100,30', '#fdd663') + Q(60, 30, 50, 50, '#81c995') + C(75, 52, 7) + C(95, 52, 7) + Q(50, 85, 70, 44, '#8ab4f8') + Q(20, 90, 26, 14, '#fdd663') + Q(124, 90, 26, 14, '#fdd663') + Q(60, 132, 18, 60, '#f28b82') + Q(92, 132, 18, 60, '#f28b82')],
    }[k];
    if (!f) return '';
    return `<svg class="fig" width="${f[0]}" height="${f[1]}" viewBox="0 0 ${f[0]} ${f[1]}">${f[2]}</svg>`;
  }
  // 比高矮：{{talls:高:顏色,高:顏色}}（站在同一條地面上的柱子）；比厚薄：{{books:厚:顏色,厚:顏色}}（立著的書，寬度就是厚度）
  function tallsSVG(arg) {
    const it = arg.split(',').map(x => x.split(':')), u = 18, gap = 26, bw = 40;
    const H = Math.max(...it.map(x => +x[0])) * u + 14, W = it.length * (bw + gap) + gap;
    let s = `<svg class="talls" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">`;
    it.forEach(([h, c], i) => { const x = gap + i * (bw + gap); s += `<rect x="${x}" y="${H - 4 - h * u}" width="${bw}" height="${h * u}" rx="5" fill="${esc(c)}" stroke="#555" stroke-width="1.5"/>`; });
    return s + `<line x1="0" y1="${H - 3}" x2="${W}" y2="${H - 3}" stroke="#777" stroke-width="3"/></svg>`;
  }
  function booksSVG(arg) {
    const it = arg.split(',').map(x => x.split(':')), u = 9, gap = 30, H = 120;
    const W = it.reduce((a, x) => a + +x[0] * u + gap, gap);
    let s = `<svg class="books" width="${W}" height="${H + 6}" viewBox="0 0 ${W} ${H + 6}">`, x = gap;
    it.forEach(([t, c]) => { const w = t * u; s += `<rect x="${x}" y="4" width="${w}" height="${H}" rx="3" fill="${esc(c)}" stroke="#555" stroke-width="1.5"/><line x1="${x + 3}" y1="16" x2="${x + w - 3}" y2="16" stroke="#fff" stroke-width="2"/><line x1="${x + 3}" y1="${H - 8}" x2="${x + w - 3}" y2="${H - 8}" stroke="#fff" stroke-width="2"/>`; x += w + gap; });
    return s + '</svg>';
  }
  // 一張日曆：{{day:月:日:星期(0=日)}}
  function dayHTML(m, d, w) {
    return `<div class="daypage"><div class="dp-m">${txt(m + ' 月')}</div><div class="dp-d">${esc(d)}</div><div class="dp-w">${txt('星期' + '日一二三四五六'[+w])}</div></div>`;
  }
  // 方格紙條：{{gridbar:長度:顏色:總格數}}
  function gridbarSVG(n, color, total) {
    n = +n; total = +(total || n + 2);
    const u = 26, W = total * u + 4;
    let s = `<svg class="gridbar" width="${W}" height="${u + 4}" viewBox="0 0 ${W} ${u + 4}">`;
    for (let i = 0; i < total; i++) s += `<rect x="${2 + i * u}" y="2" width="${u}" height="${u}" fill="#fff" stroke="#c6d2e3"/>`;
    s += `<rect x="2" y="6" width="${n * u}" height="${u - 8}" rx="3" fill="${esc(color || '#f28b82')}" stroke="#555" stroke-width="1.5" opacity=".9"/>`;
    return s + '</svg>';
  }
  // 數線：{{nline:起點:終點:標數字間隔:A=34,B=40}}
  function nlineSVG(a, b, step, marks) {
    a = +a; b = +b; step = +step || 1;
    const n = b - a, u = Math.max(18, Math.min(40, 600 / n)), W = n * u + 40;
    let s = `<svg class="nline" width="${W}" height="78" viewBox="0 0 ${W} 78"><line x1="10" y1="44" x2="${W - 6}" y2="44" stroke="#333" stroke-width="2"/><polygon points="${W - 6},44 ${W - 14},39 ${W - 14},49" fill="#333"/>`;
    const mk = {};
    (marks || '').split(',').filter(Boolean).forEach(t => { const [k, v] = t.split('='); mk[v] = k; });
    for (let i = 0; i <= n; i++) {
      const x = 20 + i * u, v = a + i, big = (v - a) % step === 0;
      s += `<line x1="${x}" y1="${big ? 36 : 39}" x2="${x}" y2="${big ? 52 : 49}" stroke="#333" stroke-width="${big ? 2 : 1.2}"/>`;
      if (big && !mk[v]) s += `<text x="${x}" y="70" font-size="14" text-anchor="middle" fill="#333">${v}</text>`;
      if (mk[v]) s += `<polygon points="${x},34 ${x - 6},22 ${x + 6},22" fill="#e8710a"/><text x="${x}" y="17" font-size="17" font-weight="800" text-anchor="middle" fill="#e8710a">${esc(mk[v])}</text>`;
    }
    return s + '</svg>';
  }
  // 分合圖：{{split:8:3:□}}
  function splitSVG(t, l, r) {
    const node = (x, y, v) => `<circle cx="${x}" cy="${y}" r="22" fill="${v === '□' ? '#fff7e0' : '#fff'}" stroke="${v === '□' ? '#e8710a' : '#555'}" stroke-width="2.5"/><text x="${x}" y="${y + 9}" font-size="26" font-weight="800" text-anchor="middle" fill="${v === '□' ? '#e8710a' : '#333'}">${esc(v === '□' ? '?' : v)}</text>`;
    return `<svg class="split" width="150" height="130" viewBox="0 0 150 130"><line x1="75" y1="34" x2="35" y2="90" stroke="#555" stroke-width="2.5"/><line x1="75" y1="34" x2="115" y2="90" stroke="#555" stroke-width="2.5"/>${node(75, 28, t)}${node(35, 100, l)}${node(115, 100, r)}</svg>`;
  }
  // 一包 10 個：{{packs:🍬:3:4}} 3 包和 4 個
  function packs(e, t, o) {
    let s = '<span class="packs">';
    for (let i = 0; i < +t; i++) s += `<span class="pack"><span class="pk-e">${esc(e)}</span><b>10</b></span>`;
    if (+o) s += pics(e, o);
    return s + '</span>';
  }
  // 月曆：{{cal:2027:3:12,19}}（圈起來的日期）
  function calHTML(y, m, circ) {
    y = +y; m = +m;
    const first = new Date(y, m - 1, 1).getDay(), days = new Date(y, m, 0).getDate();
    const cs = (circ || '').split(',').map(Number);
    let h = `<table class="cal"><caption>${y} ${txt('年')} ${m} ${txt('月')}</caption><tr>${'日一二三四五六'.split('').map(d => `<th>${txt(d)}</th>`).join('')}</tr><tr>`;
    for (let i = 0; i < first; i++) h += '<td></td>';
    for (let d = 1; d <= days; d++) {
      h += `<td class="${cs.includes(d) ? 'circ' : ''}">${d}</td>`;
      if ((first + d) % 7 === 0 && d < days) h += '</tr><tr>';
    }
    return h + '</tr></table>';
  }
  // 表格：{{tbl:水果|🍎|🍌;人數|5|3}}（第一列是標題）
  function tblHTML(arg) {
    const rows = arg.split(';').map(r => r.split('|'));
    return `<table class="qtbl">${rows.map((r, i) => `<tr>${r.map((c, j) => i === 0 || j === 0 ? `<th>${txt(c)}</th>` : `<td>${txt(c)}</td>`).join('')}</tr>`).join('')}</table>`;
  }
  // 圖形統計圖：{{pgraph:🍎=5,🍌=3}}
  function pgraphHTML(arg) {
    const cols = arg.split(',').map(t => t.split('='));
    const max = Math.max(...cols.map(c => +c[1]));
    return `<div class="pgraph">${cols.map(([e, n]) => `<div class="pgc">${Array.from({ length: max }, (_, i) => `<span class="pgcell">${i < max - +n ? '' : '●'}</span>`).join('')}<span class="pglab">${esc(e)}</span></div>`).join('')}</div>`;
  }
  // 百數表的一部分：{{hgrid:41:3:45=A,58=B}} 從 41 開始 3 列
  function hgridHTML(start, rows, marks) {
    const mk = {};
    (marks || '').split(',').filter(Boolean).forEach(t => { const [v, k] = t.split('='); mk[v] = k; });
    let h = '<table class="hgrid">';
    for (let r = 0; r < +rows; r++) {
      h += '<tr>';
      for (let c = 0; c < 10; c++) { const v = +start + r * 10 + c; h += mk[v] ? `<td class="mk">${esc(mk[v])}</td>` : `<td>${v}</td>`; }
      h += '</tr>';
    }
    return h + '</table>';
  }
  // 架子：{{shelf:🍎,🍌,🍇;🐶,🐱,🐰}} 一層一列，第一列在最上面
  function shelfHTML(arg) {
    return `<div class="shelf">${arg.split(';').map(r => `<div class="shrow">${r.split(',').map(x => `<span class="pic">${esc(x)}</span>`).join('')}</div>`).join('')}</div>`;
  }

  /* ---------- 注音：國字右邊直排注音（課本樣式）。字典在 data/zhuyin.js ---------- */
  const zy = { on: false };
  let ZD = null;
  function zyDict() {
    if (ZD) return ZD;
    ZD = {};
    if (window.ZHUYIN) ZHUYIN.chars.split(' ').forEach(t => { const c = Array.from(t)[0]; ZD[c] = t.slice(c.length); });
    return ZD;
  }
  const isHan = c => /[\u4e00-\u9fff]/.test(c);
  function zyCell(c, r) {
    if (c === '\n') return '<br>';
    if (!r || !isHan(c)) return esc(c);
    const neutral = r[0] === '˙';
    const body = neutral ? r.slice(1) : r;
    const tone = /[ˊˇˋ]$/.test(body) ? body.slice(-1) : '';
    const syms = Array.from(tone ? body.slice(0, -1) : body);
    return `<span class="zy"><span class="zc">${c}</span><span class="zp">${neutral ? '<i class="zn">˙</i>' : ''}<span class="zs">${syms.map(x => `<b>${x}</b>`).join('')}${tone ? `<i class="zt">${tone}</i>` : ''}</span></span></span>`;
  }
  // 把一段文字加上注音（破音字依 phrases 詞語判斷，最長的詞優先）
  // 聲調：1～4；輕聲字用它原本的聲調（變調要看原調）
  const BASE = { '個': 4, '子': 3, '了': 3, '的': 1, '著': 2, '麼': 2, '嗎': 1, '們': 2 };
  function toneOf(c, r) {
    if (!r) return 0;
    if (r[0] === '˙') return BASE[c] || 1;
    return { 'ˊ': 2, 'ˇ': 3, 'ˋ': 4 }[r.slice(-1)] || 1;
  }
  // 讀音：先查詞語（破音字、輕聲），再查單字；最後處理「一」「不」的變調
  function zyReadings(cs, nextTone) {
    const D = zyDict(), P = (window.ZHUYIN && ZHUYIN.phrases) || {};
    const rd = new Array(cs.length), fixed = new Array(cs.length);
    for (let i = 0; i < cs.length;) {
      let used = 0;
      for (let L = Math.min(4, cs.length - i); L >= 2 && !used; L--) {
        const w = cs.slice(i, i + L).join('');
        if (P[w]) { const rs = P[w].split(' '); for (let k = 0; k < L; k++) { rd[i + k] = rs[k] || D[cs[i + k]]; fixed[i + k] = !!rs[k]; } used = L; }
      }
      if (!used) { rd[i] = D[cs[i]]; used = 1; }
      i += used;
    }
    // 冊別名稱「一上」「一下」單獨出現時，「一」唸本調 ㄧ（「點一下」的一下仍照變調）
    if (cs[0] === '一' && (cs[1] === '上' || cs[1] === '下') && (cs.length === 2 || cs.slice(2).join('') === '總複習')) { rd[0] = 'ㄧ'; fixed[0] = true; }   // 一上總複習也一樣
    for (let i = 0; i + 4 < cs.length; i++) if (cs[i] === '一' && (cs[i + 1] === '上' || cs[i + 1] === '下') && cs.slice(i + 2, i + 5).join('') === '總複習' && !isHan(cs[i - 1] || '')) { rd[i] = 'ㄧ'; fixed[i] = true; }   // 按鈕「📚 一上總複習（20 題）」
    const base = rd.slice();
    for (let i = 0; i < cs.length; i++) {
      if (fixed[i]) continue;   // 詞語裡有指定讀音的就不變調
      const next = cs[i + 1], prev = cs[i - 1];
      const nt = next && isHan(next) ? toneOf(next, base[i + 1]) : (i === cs.length - 1 && nextTone) || 0;   // 最後一個字看後面格子（{{nz:個}} 等）的聲調
      if (cs[i] === '一') {
        // 單獨唸、在詞尾、序數、數字裡（第一、十一、4個一）唸本調 ㄧ；一年級照變調唸 ㄧˋ
        if (!nt || prev === '第' || prev === '十' || next === '十' || prev === '個') rd[i] = 'ㄧ';
        else rd[i] = nt === 4 ? 'ㄧˊ' : 'ㄧˋ';   // 後面是四聲唸二聲，其他唸四聲
      } else if (cs[i] === '不') {
        rd[i] = nt === 4 ? 'ㄅㄨˊ' : 'ㄅㄨˋ';
      }
    }
    return rd;
  }
  // 把一段文字加上注音
  function zyText(text, nextTone, prevChar) {
    const cs = Array.from(String(text));
    if (prevChar) {   // 前面一格的字（例如 {{nz:尾}}巴）也一起查詞語，才唸得對（尾巴的巴唸輕聲）
      const rd = zyReadings([prevChar].concat(cs), nextTone).slice(1);
      return cs.map((c, i) => zyCell(c, rd[i])).join('');
    }
    const rd = zyReadings(cs, nextTone);
    return cs.map((c, i) => zyCell(c, rd[i])).join('');
  }
  // 前面那一格的字（跳過圈注音的格子）
  function charBehind(parts, pi) {
    for (let k = pi - 1; k >= 0; k--) {
      if (parts[k] === '') continue;
      const m = parts[k].match(/^\{\{([a-z]+):(.*)\}\}$/);
      if (!m) return '';
      if (m[1] === 'sel' && /^[ㄅ-ㄩˊˇˋ˙\/]+$/.test(m[2])) continue;
      if (['nz', 'hp', 'big'].includes(m[1])) { const c = Array.from(m[2]).pop(); return c && isHan(c) ? c : ''; }
      return '';
    }
    return '';
  }
  // 每個字一格（圈圈看的「圈出多餘的字」要一個字一個字點）
  function zyCells(text, nextTone) {
    const cs = Array.from(String(text));
    if (!zy.on) return cs.map(c => c === '\n' ? '<br>' : esc(c));
    const rd = zyReadings(cs, nextTone);
    return cs.map((c, i) => zyCell(c, rd[i]));
  }
  // 後面那一格的字（或注音）的聲調，給「一」「不」變調用
  function toneAhead(p) {
    const m = p && p.match(/^\{\{([a-z]+):(.*)\}\}$/);
    if (!m) return 0;
    if (m[1] === 'hz') { const r = m[2].trim(); return r[0] === '˙' ? 1 : ({ 'ˊ': 2, 'ˇ': 3, 'ˋ': 4 }[r.slice(-1)] || 1); }
    if (['nz', 'hp', 'big', 'tap'].includes(m[1])) { const c = Array.from(m[2])[0]; return c && isHan(c) ? toneOf(c, zyDict()[c]) : 0; }
    if (m[1] === 'sel') {   // 圈對的字：每個選項的聲調都一樣才用
      const ts = [...new Set(m[2].split('/').map(o => { if (/^[ㄅ-ㄩˊˇˋ˙]+$/.test(o)) return o[0] === '˙' ? 1 : ({ 'ˊ': 2, 'ˇ': 3, 'ˋ': 4 }[o.slice(-1)] || 1); const c = Array.from(o)[0]; return c && isHan(c) ? toneOf(c, zyDict()[c]) : 0; }))];
      return ts.length === 1 ? ts[0] : 0;
    }
    return 0;
  }
  // 純文字轉 HTML：有開注音就加注音
  const txt = (p, nt, pc) => zy.on ? zyText(p, nt, pc) : esc(p).replace(/\n/g, '<br>');

  // 把題目裡的 {{...}} 轉成圖；blankFn 用來產生填空格
  // 只有注音（直排）：給「看注音寫國字」的格子、看圖選注音的選項用
  function zyOnly(r, cls = '') {
    r = String(r).trim();
    const neutral = r[0] === '˙', body = neutral ? r.slice(1) : r;
    const tone = /[ˊˇˋ]$/.test(body) ? body.slice(-1) : '';
    const syms = Array.from(tone ? body.slice(0, -1) : body);
    return `<span class="zponly ${cls}">${neutral ? '<i class="zn">˙</i>' : ''}<span class="zs">${syms.map(x => `<b>${esc(x)}</b>`).join('')}${tone ? `<i class="zt">${tone}</i>` : ''}</span></span>`;
  }
  // 注音詞（多個音節用空白分開）：{{zy:ㄒㄧㄥ ㄒㄧㄥ}}
  const zyWord = arg => '<span class="zyword">' + String(arg).split(/\s+/).filter(Boolean).map(r => zyOnly(r)).join('') + '</span>';
  // 手寫格子（家長區、成績頁顯示用的靜態樣子；練習時由 handFn 換成可以寫的畫布）
  function handStatic(kind, arg) {
    if (kind === 'hz') return `<span class="hslot hz"><span class="hbox"></span>${zyOnly(arg, 'hzy')}</span>`;
    if (kind === 'hp') return `<span class="hslot hp"><span class="hgiven">${esc(arg)}</span><span class="hbox tall"></span></span>`;
    return `<span class="hslot hw"><span class="hbox wide" style="--n:${Math.min(+arg || 2, 8)}"></span></span>`;
  }
  function rich(text, blankFn, handFn) {
    let bi = 0, hi = 0;
    const parts = String(text).split(/(\{\{[^}]*\}\}|\{\})/);
    return parts.map((p, pi) => {
      if (p === '{}') return blankFn ? blankFn(bi++) : '（　）';
      const m = p.match(/^\{\{([a-z]+):?(.*)\}\}$/);
      if (!m) return txt(p, toneAhead(parts[pi + 1]), charBehind(parts, pi));
      const [, kind, arg] = m, a = arg.split(':');
      switch (kind) {
        case 'pics': return pics(a[0], a[1]);
        case 'clock': return clockSVG(a[0], a[1]);
        case 'bar': return `<div>${barSVG(+a[0], a[1] || '#8ab4f8')}</div>`;
        case 'shape': return shapeSVG(a[0]);
        case 'shapes': return '<div class="shapes">' + arg.split(',').map(k => shapeSVG(k, 56)).join('') + '</div>';
        case 'row': return `<div class="rowline"><span class="lr">${txt('左')}</span>` + arg.split(',').map(x => `<span class="pic">${esc(x)}</span>`).join('') + `<span class="lr">${txt('右')}</span></div>`;
        case 'tens': return `<div>${tensSVG(a[0], a[1])}</div>`;
        case 'measure': return `<div>${measureSVG(+a[0])}</div>`;
        case 'coins': return coinsSVG(arg);
        case 'tenframe': return `<div>${tenframeSVG(a[0], a[1])}</div>`;
        case 'cubes': return cubesSVG(arg);
        case 'solid': return solidSVG(a[0]);
        case 'solids': return '<div class="shapes">' + arg.split(',').map(k => solidSVG(k, 70)).join('') + '</div>';
        case 'fig': return `<div>${figSVG(a[0])}</div>`;
        case 'day': return dayHTML(a[0], a[1], a[2]);
        case 'talls': return `<div>${tallsSVG(arg)}</div>`;
        case 'books': return `<div>${booksSVG(arg)}</div>`;
        case 'gridbar': return `<div>${gridbarSVG(a[0], a[1], a[2])}</div>`;
        case 'nline': return `<div>${nlineSVG(a[0], a[1], a[2], a[3])}</div>`;
        case 'split': return splitSVG(a[0], a[1], a[2]);
        case 'packs': return packs(a[0], a[1], a[2]);
        case 'items': return '<span class="pics">' + arg.split(',').map(x => `<span class="pic">${esc(x)}</span>`).join('') + '</span>';
        case 'cal': return calHTML(a[0], a[1], a[2]);
        case 'tbl': return tblHTML(arg);
        case 'pgraph': return pgraphHTML(arg);
        case 'hgrid': return hgridHTML(a[0], a[1], a[2]);
        case 'shelf': return shelfHTML(arg);
        case 'hz': case 'hp': case 'hw': return handFn ? handFn(kind, arg, hi++) : handStatic(kind, arg);
        // 圈圈看：{{sel:張/脹}} 圈出對的字、{{tap:句子}} 圈出句子裡多餘的字
        case 'sel': return handFn ? handFn(kind, arg, hi++) : `<span class="selg">（${arg.split('/').map(o => /^[ㄅ-ㄩˊˇˋ˙]+$/.test(o) ? zyOnly(o) : esc(o)).join('／')}）</span>`;
        case 'tap': return handFn ? handFn(kind, arg, hi++) : `<span class="tapg">${zyCells(arg).join('')}</span>`;
        case 'nz': return `<span class="nz">${esc(arg)}</span>`;
        case 'zy': return zyWord(arg);
        case 'big': return `<span class="bigword">${txt(arg)}</span>`;
        case 'passage': return `<div class="passage">${txt(arg)}</div>`;
        default: return esc(p);
      }
    }).join('');
  }
  // 朗讀用的純文字
  function plain(text) {
    return String(text).replace(/\{\{[^}]*\}\}/g, '，').replace(/\{\}/g, '括號').replace(/\+/g, '加').replace(/(\d)\s*-\s*(\d)/g, '$1減$2').replace(/=/g, '等於').replace(/○/g, '圈圈').replace(/>/g, '大於').replace(/</g, '小於');
  }

  let voice = null;
  function pickVoice() {
    const vs = speechSynthesis.getVoices();
    voice = vs.find(v => /zh[-_]TW/i.test(v.lang)) || vs.find(v => /zh/i.test(v.lang)) || null;
  }
  if ('speechSynthesis' in window) { pickVoice(); speechSynthesis.onvoiceschanged = pickVoice; }
  function speak(text) {
    if (!('speechSynthesis' in window)) return;
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(plain(text));
    u.lang = 'zh-TW'; u.rate = 0.9;
    if (voice) u.voice = voice;
    speechSynthesis.speak(u);
  }

  let actx = null;
  function beep(ok) {
    try {
      actx = actx || new (window.AudioContext || window.webkitAudioContext)();
      const notes = ok ? [660, 880] : [300, 220];
      notes.forEach((f, i) => {
        const o = actx.createOscillator(), g = actx.createGain();
        o.frequency.value = f; o.type = 'sine';
        g.gain.setValueAtTime(0.18, actx.currentTime + i * 0.13);
        g.gain.exponentialRampToValueAtTime(0.001, actx.currentTime + i * 0.13 + 0.25);
        o.connect(g); g.connect(actx.destination);
        o.start(actx.currentTime + i * 0.13); o.stop(actx.currentTime + i * 0.13 + 0.26);
      });
    } catch (e) { }
  }

  /* 手寫畫布：支援手指、Apple Pencil / 觸控筆、滑鼠。偵測到觸控筆後會忽略手掌觸碰。 */
  class HandCanvas {
    constructor(canvas, opts = {}) {
      this.c = canvas; this.ctx = canvas.getContext('2d');
      this.strokes = []; this.cur = null; this.penSeen = false;
      this.onChange = opts.onChange || (() => { });
      this.lineWidth = opts.lineWidth || 5;
      this.guides = opts.guides !== false;
      this.tapStamp = opts.tapStamp || 0;          // 點一下（沒有拖曳）就蓋一個這麼大半徑的 ○（滑鼠也好畫）
      this.scaleOnResize = !!opts.scaleOnResize;   // 畫布變寬變窄時，筆跡跟著縮放（圈圈題的圖會跟著縮放）
      this.decorate = opts.decorate || null;       // 畫完筆跡後再加上的標示（例如認出來的 ○ 塗上淡色）
      this.bg = opts.bg || null;                   // 筆跡下面的底圖（例如田字格）
      const down = e => {
        if (e.pointerType === 'pen') this.penSeen = true;
        if (this.penSeen && e.pointerType === 'touch') return;
        if (this.cur) return;
        e.preventDefault();
        try { canvas.setPointerCapture(e.pointerId); } catch (_) { }
        this.pid = e.pointerId;
        this.cur = [this.pt(e)];
        this.strokes.push(this.cur);
        this.draw();
      };
      const move = e => {
        if (!this.cur || e.pointerId !== this.pid) return;
        e.preventDefault();
        const evs = e.getCoalescedEvents ? e.getCoalescedEvents() : [e];
        for (const ev of (evs.length ? evs : [e])) this.cur.push(this.pt(ev));
        this.drawTail();
      };
      const up = e => {
        if (!this.cur || e.pointerId !== this.pid) return;
        const st = this.cur;
        this.cur = null;
        if (this.tapStamp) {
          const xs = st.map(p => p.x), ys = st.map(p => p.y);
          if (Math.max(...xs) - Math.min(...xs) < 6 && Math.max(...ys) - Math.min(...ys) < 6) {
            const c = st[0], r = this.tapStamp;
            st.length = 0;
            for (let k = 0; k <= 24; k++) st.push({ x: c.x + r * Math.cos(k / 24 * 2 * Math.PI - Math.PI / 2), y: c.y + r * Math.sin(k / 24 * 2 * Math.PI - Math.PI / 2) });
            this.draw();
          }
        }
        clearTimeout(this.tmr);
        this.tmr = setTimeout(() => this.onChange(), 250);
      };
      canvas.addEventListener('pointerdown', down);
      canvas.addEventListener('pointermove', move);
      canvas.addEventListener('pointerup', up);
      canvas.addEventListener('pointercancel', up);
      canvas.addEventListener('touchstart', e => e.preventDefault(), { passive: false });
      canvas.addEventListener('touchmove', e => e.preventDefault(), { passive: false });
      this.ro = new ResizeObserver(() => this.resize());
      this.ro.observe(canvas);
      this.resize();
    }
    pt(e) { const r = this.c.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
    resize() {
      const r = this.c.getBoundingClientRect(), d = window.devicePixelRatio || 1;
      if (!r.width) return;
      if (this.scaleOnResize && this.w && Math.abs(r.width - this.w) > 0.5) {
        const k = r.width / this.w;
        for (const st of this.strokes) for (const p of st) { p.x *= k; p.y *= k; }
      }
      this.c.width = Math.round(r.width * d); this.c.height = Math.round(r.height * d);
      this.ctx.setTransform(d, 0, 0, d, 0, 0);
      this.w = r.width; this.h = r.height;
      this.draw();
    }
    draw() {
      const x = this.ctx;
      x.clearRect(0, 0, this.w, this.h);
      if (this.guides) {
        x.strokeStyle = '#d7e3f4'; x.lineWidth = 1; x.setLineDash([6, 6]);
        x.beginPath(); x.moveTo(0, this.h / 2); x.lineTo(this.w, this.h / 2); x.stroke(); x.setLineDash([]);
      }
      if (this.bg) { x.save(); this.bg(x, this.w, this.h); x.restore(); }
      for (const s of this.strokes) this.path(s);
      if (this.decorate) { x.save(); this.decorate(x, this); x.restore(); }
    }
    path(s, from = 0) {
      const x = this.ctx;
      x.strokeStyle = '#1f2d5a'; x.lineWidth = this.lineWidth; x.lineCap = 'round'; x.lineJoin = 'round';
      x.beginPath();
      if (s.length === 1) { x.arc(s[0].x, s[0].y, this.lineWidth / 2, 0, 7); x.fillStyle = '#1f2d5a'; x.fill(); return; }
      x.moveTo(s[from].x, s[from].y);
      for (let i = from + 1; i < s.length; i++) x.lineTo(s[i].x, s[i].y);
      x.stroke();
    }
    drawTail() { const s = this.cur; this.path(s, Math.max(0, s.length - 6)); }
    undo() { this.strokes.pop(); this.draw(); this.onChange(); }
    clear() { this.strokes = []; this.draw(); this.onChange(); }
    isEmpty() { return !this.strokes.length; }
    toPNG(bg) {
      const c = document.createElement('canvas'), s = Math.min(1, 700 / (this.w || 1));
      c.width = Math.round(this.w * s); c.height = Math.round(this.h * s);
      const x = c.getContext('2d');
      x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height);
      x.scale(s, s);
      if (bg) { x.save(); bg(x); x.restore(); }
      else if (this.bg) { x.save(); this.bg(x, this.w, this.h); x.restore(); }
      x.strokeStyle = '#1f2d5a'; x.lineWidth = this.lineWidth; x.lineCap = 'round'; x.lineJoin = 'round';
      for (const st of this.strokes) { x.beginPath(); x.moveTo(st[0].x, st[0].y); st.forEach(p => x.lineTo(p.x, p.y)); if (st.length === 1) x.lineTo(st[0].x + .1, st[0].y); x.stroke(); }
      return c.toDataURL('image/png');
    }
    destroy() { this.ro.disconnect(); }
  }

  window.R = { esc, rich, zy, zyText, zyCells, zyOnly, handStatic, plain, speak, beep, clockSVG, shapeSVG, solidSVG, coinsSVG, HandCanvas };
})();
