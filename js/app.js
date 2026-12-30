/* 練習簿主程式：數學、國語（名稱與稱呼在 js/site.js） */
(function () {
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const { esc, rich } = R;
  const app = $('#app');
  // 每回題數：家長區設定（10/15/20，所有裝置共用），單元練習、小複習、綜合測驗照這個；模擬考、總複習題數固定
  const ROUNDS = [10, 15, 20];
  const roundN = () => { const v = +Store.setting('round', 10); return ROUNDS.includes(v) ? v : 10; };
  const NONE = '（沒寫）';
  const TYPE_NAME = { tf: '是非題', choice: '選擇題', fill: '填空題', match: '連連看', order: '排順序', write: '手寫算式', draw: '畫圖算算看', ring: '十個一圈', hand: '手寫題', circle: '圈圈看' };
  const banks = {};
  // 科目：數學 GRADES、國語 CGRADES（在 data/grades.js）
  const SUBJ_KEY = 'qm_subject';
  const SUBJECTS = [{ id: 'chinese', name: '國語', icon: '📖', list: () => window.CGRADES || [] }, { id: 'math', name: '數學', icon: '🧮', list: () => GRADES }];
  const allGrades = () => GRADES.concat(window.CGRADES || []);
  const findGrade = gid => allGrades().find(x => x.id === gid);
  const subjOf = gid => (window.CGRADES || []).some(x => x.id === gid) ? 'chinese' : 'math';
  const curSubj = () => { try { return sessionStorage.getItem(SUBJ_KEY) || 'chinese'; } catch (e) { return 'chinese'; } };   // 每次打開網站都先在國語
  // 手寫題（國字、注音、造句）要家長判，還沒判之前不算錯
  const isWrong = s => !!s && !s.last.correct && !s.last.pending;

  function deviceName() {
    const ua = navigator.userAgent;
    if (/Android/i.test(ua)) return 'Android';
    if (/iPad/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1)) return 'iPad';
    if (/iPhone/.test(ua)) return 'iPhone';
    return '電腦';
  }
  function toast(msg, ms = 1800) {
    const t = $('#toast'); t.textContent = msg; t.classList.remove('hidden');
    clearTimeout(toast.t); toast.t = setTimeout(() => t.classList.add('hidden'), ms);
  }
  function shuffle(a) { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  function uid() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 8); }

  function loadBank(g) {
    if (banks[g.id]) return Promise.resolve(banks[g.id]);
    if (window.QBANK && QBANK[g.id]) return Promise.resolve(banks[g.id] = QBANK[g.id]);
    return new Promise((ok, fail) => {
      const s = document.createElement('script');
      s.src = 'data/' + g.file + '?v=' + Date.now();
      s.onload = () => (window.QBANK && QBANK[g.id]) ? ok(banks[g.id] = JSON.parse(JSON.stringify(QBANK[g.id]).split('〈主角〉').join(SITE.qname))) : fail(new Error('題庫格式錯誤'));
      s.onerror = () => fail(new Error('找不到題庫檔 ' + g.file));
      document.head.appendChild(s);
    });
  }

  /* 注音設定（存在這台裝置）：auto＝一、二年級有注音；on＝都有；off＝都沒有 */
  const ZY_KEY = 'qm_zhuyin';
  const zyMode = () => { try { return localStorage.getItem(ZY_KEY) || 'auto'; } catch (e) { return 'auto'; } };
  const Z = t => R.zy.on ? '<span class="zw">' + R.zyText(t) + '</span>' : esc(t);   // 給孩子看的提示文字：開注音時也加注音
  const zyFor = gid => { const m = zyMode(); return m === 'on' || (m === 'auto' && /^c?[12][ab]$/.test(gid || '')); };

  function renderNet() {
    const n = $('#net');
    const q = Store.pendingCount();
    if (Store.localOnly) { n.className = 'net ok'; n.textContent = '📱 紀錄存在這台'; n.title = '紀錄只存在這台裝置的瀏覽器裡'; }
    else if (Store.online) { n.className = 'net ok'; n.textContent = '🟢 已連上 NAS'; n.title = ''; }
    else { n.className = 'net off'; n.textContent = '🟠 暫存在這台' + (q ? `（${q} 筆待上傳）` : ''); n.title = Store.reason; }
  }
  Store.onChange(renderNet);
  $('#helpBtn').addEventListener('click', () => Help.open(location.hash.startsWith('#/parent') ? 'parent' : 'start'));
  $('#net').addEventListener('click', () => { if (Store.localOnly) { toast('紀錄存在這台裝置的瀏覽器裡，換裝置或清除瀏覽資料就看不到了'); return; } toast(Store.online ? '紀錄都存在 NAS 上' : Store.reason + '，正在重試…'); Store.sync(); });

  /* ---------------- 首頁 ---------------- */
  function viewHome() {
    R.zy.on = zyMode() !== 'off';
    const sj = SUBJECTS.find(x => x.id === curSubj()) || SUBJECTS[0];
    app.innerHTML = `
      <section class="hero"><h1>${Z(SITE.hello)}</h1></section>
      <div class="subjects">${SUBJECTS.map(x => `<button class="subj ${x.id === sj.id ? 'on' : ''}" data-s="${x.id}"><span class="sicon">${x.icon}</span>${Z(x.name)}</button>`).join('')}</div>
      <div class="grades">${sj.list().map(g => `
        <a class="grade ${g.ready ? '' : 'soon'}" ${g.ready ? `href="#/g/${g.id}"` : ''}>
          <span class="gname">${Z(g.name)}</span><span class="gfull">${Z(g.full)}</span>
          ${g.ready ? '' : `<span class="tag">${Z('準備中')}</span>`}
        </a>`).join('')}</div>
      <div class="foot-links">
        <a href="#/train" class="btn">${Z('✏️ 教電腦認識我的字')}</a>
        <a href="#/parent" class="btn">${Z('👨‍👩‍👧 家長區')}</a>
        <button class="btn" id="homeHelp">${Z('📖 使用說明')}</button>
      </div>`;
    $('#homeHelp').onclick = () => Help.open('start');
    $$('.subj').forEach(b => b.onclick = () => { try { sessionStorage.setItem(SUBJ_KEY, b.dataset.s); } catch (e) { } viewHome(); });
  }

  /* ---------------- 單元列表 ---------------- */
  /* 課本單元（2026-12-05 對齊翰林）：單元有小節 secs，題目有 sec；學習加油讚用 pool 把前面幾個單元的題目一起拿來複習。
     hidden 單元放不在課本範圍的舊題，練習不出，家長區舊紀錄還找得到。 */
  function unitPool(bank, u, sec) {
    const out = [];
    u.questions.forEach(q => out.push({ q, u, sec: q.sec }));
    (u.pool || []).forEach(pid => { const pu = bank.units.find(x => x.id === pid); if (pu) pu.questions.forEach(q => out.push({ q, u: pu, sec: u.poolSec })); });
    return sec ? out.filter(x => x.sec === sec) : out;
  }
  // 某個單元、複習或考卷（id）的出題範圍；all 是綜合測驗。錯題重練和列表上的「待加強」都用這個
  function scopePool(bank, id, sec) {
    const u = bank.units.find(x => x.id === id);
    if (u) return unitPool(bank, u, sec);
    const ex = (bank.exams || []).find(e => e.id === id), out = [];
    bank.units.forEach(x => { if (ex ? ex.units.includes(x.id) : id === 'all' && !x.hidden) x.questions.forEach(q => out.push({ q, u: x })); });
    return out;
  }
  function secName(u, sec) { const s = (u && u.secs || []).find(x => x[0] === sec); return s ? s[1] : ''; }

  /* 「一回」的紀錄：v1.18 起每筆作答記下 rid（第幾回）、rk（單元或考卷 id）、rm（模式）、rn（這回幾題）。
     一回寫滿 rn 題才算「練過 1 次」，星星看最近一回：答對 6 成 1 顆、8 成 2 顆、全對 3 顆（手寫等爸媽看的不算）。
     v1.18 以前的紀錄沒有 rid：同一單元連續寫 8 題以上（中間沒有停超過 15 分鐘）算一回。 */
  const starsOf = (c, t) => !t ? null : c === t ? 3 : c >= t * 0.8 ? 2 : c >= t * 0.6 ? 1 : 0;
  const starHtml = k => k === null ? '' : `<span class="ustars">${'⭐'.repeat(k)}${'☆'.repeat(3 - k)}</span>`;
  function roundStats(gid, bank) {
    const qu = {};
    bank.units.forEach(u => u.questions.forEach(q => qu[q.id] = u.id));
    const R2 = {}, out = {};
    const legacy = [];
    for (const a of Store.data.attempts) {
      if (a.grade !== gid) continue;
      if (!a.rid) { legacy.push(a); continue; }
      const r = R2[a.rid] = R2[a.rid] || { rk: a.rk, rm: a.rm, rn: a.rn, qs: new Set(), c: 0, p: 0, ts: 0 };
      if (r.qs.has(a.qid)) continue;
      r.qs.add(a.qid); if (a.pending) r.p++; else if (a.correct) r.c++; r.ts = Math.max(r.ts, a.ts);
    }
    const add = (rk, rm, c, t, ts) => {
      const k = rm === 'wrong' ? null : rk; if (!k) return;
      const o = out[k] = out[k] || { count: 0, last: null };
      o.count++; if (!o.last || ts > o.last.ts) o.last = { c, t, ts };
    };
    Object.values(R2).forEach(r => { if (r.qs.size >= r.rn) add(r.rk, r.rm, r.c, r.qs.size - r.p, r.ts); });
    legacy.sort((x, y) => x.ts - y.ts);
    let grp = [];
    const flush = () => { if (grp.length >= 8) { const c = grp.filter(a => !a.pending && a.correct).length, t = grp.filter(a => !a.pending).length; add(qu[grp[0].qid] || grp[0].unit, 'new', c, t, grp[grp.length - 1].ts); } grp = []; };
    for (const a of legacy) {
      const u = qu[a.qid] || a.unit, prev = grp[grp.length - 1];
      if (prev && ((qu[prev.qid] || prev.unit) !== u || a.ts - prev.ts > 15 * 60000)) flush();
      grp.push(a);
    }
    flush();
    return out;
  }
  const pkey = (gid, unitId, mode, sec) => [gid, unitId, mode, sec || ''].join('|');
  const playHref = p => `#/play/${p.gid}/${p.unitId}/${p.mode}${p.sec ? '/' + encodeURIComponent(p.sec) : ''}`;
  let autoResume = null;   // 從「繼續寫」進來的，不再問一次

  async function viewGrade(gid) {
    const g = findGrade(gid);
    if (g) { try { sessionStorage.setItem(SUBJ_KEY, subjOf(gid)); } catch (e) { } }
    if (!g || !g.ready) return viewMsg('這一冊還在準備中喔！');
    R.zy.on = zyFor(gid);
    app.innerHTML = '<p class="loading">載入中…</p>';
    let bank;
    try { bank = await loadBank(g); } catch (e) { return viewMsg(e.message); }
    const L = Store.latestByQ();
    const RS = roundStats(gid, bank);
    const progs = Store.allProgress().filter(p => p.gid === gid).sort((a, b) => b.ts - a.ts);
    // 錯題重練寫到一半的另外算，不然考卷的「開始考試」會變成繼續寫錯題
    const progOf = id => progs.find(p => p.unitId === id && p.mode !== 'wrong');
    const wprogOf = id => progs.find(p => p.unitId === id && p.mode === 'wrong');
    const progTag = p => p ? `<a class="tag paused" data-key="${esc(p.key)}" href="${playHref(p)}">${Z(`⏸ ${p.mode === 'wrong' ? '錯題重練' : ''}還沒寫完 ${p.i}/${p.n}`)}</a>` : '';
    const wrongN = id => scopePool(bank, id).filter(x => isWrong(L[x.q.id])).length;
    const wrongTag = n => n ? `<small class="bad">${Z(`待加強 ${n} 題`)}</small>` : '';
    const wrongBtn = (id, n) => { const p = wprogOf(id); return p || n ? `<a class="btn"${p ? ` data-key="${esc(p.key)}"` : ''} href="${p ? playHref(p) : `#/play/${gid}/${id}/wrong`}">${Z('錯題重練')}</a>` : ''; };
    const doneLine = (id, exam) => { const r = RS[id]; if (!r) return ''; return exam ? `<span class="done">${Z(`考過 ${r.count} 次・上次 ${r.last.t ? Math.round(r.last.c / r.last.t * 100) + ' 分' : '等爸媽批改'}`)}</span>` : `<span class="done">${starHtml(starsOf(r.last.c, r.last.t))}${Z(`練過 ${r.count} 次`)}</span>`; };
    const startBtn = (id, href, p, exam) => `<a class="btn primary"${p ? ` data-key="${esc(p.key)}"` : ''} href="${p ? playHref(p) : href}">${Z(p ? '繼續寫' : RS[id] ? (exam ? '再考一次' : '再練一次') : (exam ? '開始考試' : '開始練習'))}</a>`;
    const unitCard = (u, i) => {
      const wrong = wrongN(u.id), pend = unitPool(bank, u).filter(({ q }) => L[q.id] && !L[q.id].last.correct && L[q.id].last.pending).length;
      const p = progOf(u.id);
      const secs = (u.secs || []).map(([sid, nm]) => `<a class="sec" href="#/play/${gid}/${u.id}/new/${encodeURIComponent(sid)}">${/^\d/.test(sid) ? `<i>${esc(sid)}</i>` : ''}${Z(nm)}</a>`).join('');
      const st = [progTag(p), progTag(wprogOf(u.id)), doneLine(u.id), pend ? `<small>${Z(`等爸媽看 ${pend} 題`)}</small>` : '', wrongTag(wrong)].filter(Boolean).join('');
      return `<div class="unit${u.pool ? ' review' : ''}">
        <div class="unum">${esc(u.num || String(i))}</div>
        <div class="uinfo"><b>${Z(u.title)}</b>${u.desc ? `<small>${Z(u.desc)}</small>` : ''}${secs ? `<div class="secs">${secs}</div>` : ''}
          ${st ? `<div class="ustat">${st}</div>` : ''}</div>
        <div class="ubtns">
          ${startBtn(u.id, `#/play/${gid}/${u.id}/new`, p)}
          ${wrongBtn(u.id, wrong)}
        </div></div>`;
    };
    const exCard = (ex, cls, icon, note) => {
      const p = progOf(ex.id), wrong = wrongN(ex.id), st = [progTag(p), progTag(wprogOf(ex.id)), doneLine(ex.id, cls === 'exam'), wrongTag(wrong)].filter(Boolean).join('');
      return `<div class="unit ${cls}">
        <div class="unum">${icon}</div>
        <div class="uinfo"><b>${Z(ex.title)}</b><small>${Z((ex.desc || '') + note)}</small>${st ? `<div class="ustat">${st}</div>` : ''}</div>
        <div class="ubtns">${startBtn(ex.id, `#/play/${gid}/${ex.id}/exam`, p, cls === 'exam')}${wrongBtn(ex.id, wrong)}</div></div>`;
    };
    const units = bank.units.filter(u => !u.hidden && !u.pool);
    const exams = bank.exams || [];
    // 複習區：小複習照順序，學習加油讚放在它涵蓋的最後一個小複習後面，最後是總複習和綜合測驗
    const smalls = exams.filter(e => e.review && e.small);
    const smallHtml = smalls.map(e => exCard(e, 'review', '🔁', ''));
    const rv = smallHtml.slice();
    bank.units.filter(u => !u.hidden && u.pool).forEach(u => {
      let at = -1;
      smalls.forEach((e, k) => { if (e.units.every(x => u.pool.includes(x))) at = k; });
      rv.splice(at < 0 ? rv.length : rv.indexOf(smallHtml[at]) + 1, 0, unitCard(u, 0));
    });
    exams.filter(e => e.review && !e.small).forEach(e => rv.push(exCard(e, 'review big', '📚', `（${e.n} 題）`)));
    const mixP = progOf('all'), mixW = wrongN('all'), mixSt = [progTag(mixP), progTag(wprogOf('all')), doneLine('all'), wrongTag(mixW)].filter(Boolean).join('');
    rv.push(`<div class="unit review">
        <div class="unum">🎲</div>
        <div class="uinfo"><b>${Z('綜合測驗')}</b><small>${Z('從整冊隨機出題')}</small>${mixSt ? `<div class="ustat">${mixSt}</div>` : ''}</div>
        <div class="ubtns">${startBtn('all', `#/play/${gid}/all/mix`, mixP)}${wrongBtn('all', mixW)}</div></div>`);
    const ex = exams.filter(e => !e.review);
    const last = progs[0];
    app.innerHTML = `
      <div class="crumb"><a href="#/">← ${Z('回首頁')}</a></div>
      <h1>${Z((subjOf(gid) === 'chinese' ? '國語 ' : '數學 ') + g.full)}</h1>
      ${last ? `<a class="resume-bar" data-key="${esc(last.key)}" href="${playHref(last)}"><span>⏸</span><span>${Z(`上次「${last.title}」還沒寫完（寫了 ${last.i}/${last.n} 題）`)}</span><span class="go">${Z('繼續寫')} →</span></a>` : ''}
      <h2 class="sect">${Z('📘 單元練習')}</h2>
      <div class="units">${units.map((u, i) => unitCard(u, i + 1)).join('')}</div>
      <h2 class="sect">${Z('🔁 複習')}</h2>
      <div class="units">${rv.join('')}</div>
      ${ex.length ? `<h2 class="sect">${Z('📝 模擬考')}</h2>
      <div class="units">${ex.map(e => exCard(e, 'exam', '📝', `（${e.n} 題，寫完才看分數）`)).join('')}</div>` : ''}`;
    $$('[data-key]').forEach(a => a.addEventListener('click', () => { autoResume = a.dataset.key; }));
  }

  function viewMsg(msg) { app.innerHTML = `<div class="crumb"><a href="#/">← 回首頁</a></div><p class="msg">${esc(msg)}</p>`; }

  /* ---------------- 練習 ---------------- */
  function pickQuestions(bank, unitId, mode, sec) {
    const L = Store.latestByQ(), ROUND = roundN();
    let pool = [];
    if (unitId === 'all') bank.units.forEach(u => { if (!u.hidden) u.questions.forEach(q => pool.push({ q, u })); });
    else { const uu = bank.units.find(x => x.id === unitId); if (uu) pool = unitPool(bank, uu, sec); }
    if (mode === 'wrong') return shuffle(scopePool(bank, unitId, sec).filter(x => isWrong(L[x.q.id]))).slice(0, ROUND);
    if (mode === 'exam') {   // 模擬考：範圍內的單元照考卷比例抽題
      const ex = (bank.exams || []).find(e => e.id === unitId);
      if (!ex) return [];
      const ep = [];
      if (ex.review) {   // 總複習：每個單元平均抽題（照單元自己的題型比例），沒寫過、答錯過的先出
        const N = ex.small ? ROUND : ex.n;   // 小複習跟家長設定的每回題數
        const us = bank.units.filter(u => ex.units.includes(u.id)), k = Math.ceil(N / us.length);
        let all = [];
        us.forEach(u => {
          const p = u.questions.map(q => ({ q, u }));
          const fresh = shuffle(p.filter(x => !L[x.q.id])), wrong = shuffle(p.filter(x => isWrong(L[x.q.id]))), old = shuffle(p.filter(x => L[x.q.id] && !isWrong(L[x.q.id])));
          all = all.concat(byMix(fresh.concat(wrong, old), u.mix || MIX_DEFAULT, k));
        });
        return shuffle(all).slice(0, N);
      }
      if (ex.bytn) {   // 單課小考：每一種題型（tn）輪流抽一題，再照題型在題庫裡出現的順序排，像真的考卷一大題一大題
        const groups = new Map();
        bank.units.forEach(u => { if (ex.units.includes(u.id)) u.questions.forEach(q => { const k = q.tn || q.type; if (!groups.has(k)) groups.set(k, []); groups.get(k).push({ q, u }); }); });
        const keys = [...groups.keys()], must = ex.must || [];   // must：一定要出的題型（孩子比較弱的）排前面先抽
        const gs = [...groups.values()].map(shuffle), got = [];
        const order = shuffle(gs.map((_, k) => k)).sort((a, b) => (must.includes(keys[b]) ? 1 : 0) - (must.includes(keys[a]) ? 1 : 0));
        for (let r = 0; got.length < ex.n && gs.some(g => r < g.length); r++) order.forEach(k => { if (got.length < ex.n && r < gs[k].length) got.push([k, gs[k][r]]); });
        return got.sort((a, b) => a[0] - b[0]).map(x => x[1]);
      }
      if (ex.spread) {   // 數學模擬考：各單元輪流排，題目多的單元不會佔掉整張考卷
        const qs = bank.units.filter(u => ex.units.includes(u.id)).map(u => shuffle(u.questions.map(q => ({ q, u }))));
        for (let i = 0; qs.some(x => i < x.length); i++) qs.forEach(x => { if (i < x.length) ep.push(x[i]); });
        return byMix(ep, ex.mix, ex.n);
      }
      bank.units.forEach(u => { if (ex.units.includes(u.id)) u.questions.forEach(q => ep.push({ q, u })); });
      return byMix(shuffle(ep), ex.mix, ex.n);
    }
    const u = bank.units.find(x => x.id === unitId);
    const mix = (u && u.mix) || MIX_DEFAULT;
    if (mode === 'mix') return byMix(shuffle(pool), mix, ROUND);
    const fresh = shuffle(pool.filter(x => !L[x.q.id]));
    const wrong = shuffle(pool.filter(x => isWrong(L[x.q.id])));
    const old = pool.filter(x => L[x.q.id] && !isWrong(L[x.q.id])).sort((a, b) => L[a.q.id].last.ts - L[b.q.id].last.ts);
    return byMix(fresh.concat(wrong, old), mix, ROUND);
  }
  /* 題型比例：每個單元在題庫裡設定 mix（例如每 10 題 1 連連看、1 畫圖、2 是非…），
     照比例抽題；某一種題型不夠時，用其他題型補滿。cands 已照「沒寫過 → 答錯過 → 很久沒寫」排好。 */
  const CAT = { match: 'match', draw: 'draw', ring: 'draw', tf: 'tf', choice: 'choice', order: 'choice', fill: 'fill', write: 'write', hand: 'hand', circle: 'circle' };
  const MIX_DEFAULT = { match: 1, draw: 1, tf: 2, choice: 2, fill: 2, write: 2 };
  function byMix(cands, mix, n) {
    const total = Object.values(mix).reduce((a, b) => a + b, 0) || 1;
    const quota = {}, rem = [];
    let used = 0;
    for (const k in mix) { const x = mix[k] * n / total; quota[k] = Math.floor(x); used += quota[k]; rem.push([x - quota[k] + Math.random() * 1e-6, k]); }
    rem.sort((a, b) => b[0] - a[0]);
    for (let i = 0; used < n && i < rem.length; i++, used++) quota[rem[i][1]]++;
    const pick = [], left = [];
    for (const c of cands) { const k = CAT[c.q.type]; if (quota[k] > 0) { quota[k]--; pick.push(c); } else left.push(c); }
    while (pick.length < n && left.length) pick.push(left.shift());
    return shuffle(pick);
  }

  let session = null;
  async function viewPlay(gid, unitId, mode, sec, fresh, only) {   // only：成績頁的「錯題重練」，只練剛剛那一回錯的題目
    const g = findGrade(gid);
    if (!g) return viewMsg('找不到這一冊');
    let bank;
    try { bank = await loadBank(g); } catch (e) { return viewMsg(e.message); }
    const key = pkey(gid, unitId, mode, sec), go = autoResume === key;
    autoResume = null;
    const saved = !fresh && Store.getProgress(key);
    if (saved && saved.i > 0 && saved.i < saved.n) {
      if (go) return resume(bank, saved, key);
      R.zy.on = zyFor(gid);
      app.innerHTML = `<div class="crumb"><a href="#/g/${gid}">← ${Z('回單元列表')}</a></div>
        <div class="card summary resume">
          <div class="big-mark">⏸</div>
          <h2>${Z(saved.title)}</h2>
          <p>${Z(`上次寫到第 ${saved.i} 題（這一回有 ${saved.n} 題），還沒寫完。`)}</p>
          <div class="dots big">${Array.from({ length: saved.n }, (_, k) => `<i class="${k < saved.i ? (saved.results[k] === 'p' ? 'pd' : saved.results[k] ? 'ok' : 'no') : ''}"></i>`).join('')}</div>
          <div class="row">
            <button class="btn primary big" id="goOn">${Z('▶ 繼續寫')}</button>
            <button class="btn big" id="restart">${Z('↺ 重新開始')}</button>
          </div>
          <p class="hint">${Z('重新開始的話，上次寫到一半的這一回就不算了（寫過的題目紀錄還在）。')}</p>
        </div>`;
      $('#goOn').onclick = () => resume(bank, saved, key);
      $('#restart').onclick = () => { Store.setProgress(key, null); viewPlay(gid, unitId, mode, sec, true); };
      return;
    }
    const list = only || pickQuestions(bank, unitId, mode, sec);
    if (!list.length) return viewMsg('沒有需要重練的題目，太棒了！');
    const u = bank.units.find(x => x.id === unitId);
    const ex = (bank.exams || []).find(e => e.id === unitId);
    session = { gid, unitId, mode, sec, key, rid: uid(), list, i: 0, results: [], answers: [], exam: mode === 'exam' && !!ex && !ex.review, title: (ex ? ex.title : u ? u.title + (sec && secName(u, sec) ? `・${secName(u, sec)}` : '') : '綜合測驗') + (mode === 'wrong' ? '・錯題重練' : '') };
    window.scrollTo(0, 0);
    showQuestion();
  }
  // 接著上次寫到一半的那一回：題目、數字、已經寫的對錯都照上次
  function resume(bank, p, key) {
    const QI = {};
    bank.units.forEach(u => u.questions.forEach(q => QI[q.id] = { q, u }));
    if (!p.items.every(([qid]) => QI[qid])) { Store.setProgress(key, null); return viewPlay(p.gid, p.unitId, p.mode, p.sec, true); }
    const list = p.items.map(([qid, uid2, vi]) => {
      const { q, u } = QI[qid], item = { q, u: bank.units.find(x => x.id === uid2) || u };
      if (q.variants && vi !== null && vi !== undefined && q.variants[vi]) item.vq = { ...q, ...q.variants[vi], vi };
      return item;
    });
    session = { gid: p.gid, unitId: p.unitId, mode: p.mode, sec: p.sec, key, rid: p.rid, list, i: p.i, results: p.results.slice(), answers: (p.answers || []).slice(), exam: !!p.exam, title: p.title };
    window.scrollTo(0, 0);
    showQuestion();
  }
  function saveProgress(done) {
    const s = session;
    if (!s.key) return;
    if (done) return Store.setProgress(s.key, null);
    Store.setProgress(s.key, {
      gid: s.gid, unitId: s.unitId, mode: s.mode, sec: s.sec || '', title: s.title, rid: s.rid, exam: s.exam,
      n: s.list.length, i: s.results.length,
      items: s.list.map(x => [x.q.id, x.u.id, x.vq && x.vq.vi !== undefined ? x.vq.vi : null]),
      results: s.results, answers: s.exam ? s.answers : [],
    });
  }

  // 單題預覽：#/q/1a/題號（家長檢查題目用）
  async function viewOne(gid, qid) {
    const g = findGrade(gid);
    if (!g) return viewMsg('找不到這一冊');
    let bank;
    try { bank = await loadBank(g); } catch (e) { return viewMsg(e.message); }
    for (const u of bank.units) for (const q of u.questions) if (q.id === qid) {
      session = { gid, unitId: u.id, mode: 'new', list: [{ q, u }], i: 0, results: [], answers: [], title: u.title };
      return showQuestion();
    }
    viewMsg('找不到這一題');
  }

  function showQuestion() {
    R.zy.on = zyFor(session && session.gid);
    const s = session, item = s.list[s.i], u = item.u;
    // 題目的數字每次隨機挑一組（題庫裡每題準備了很多組 variants），盡量不和上次寫的那組一樣
    if (item.q.variants && !item.vq) {
      const n = item.q.variants.length, last = (Store.latestByQ()[item.q.id] || {}).last;
      const prev = last && last.qtext;
      let k = Math.floor(Math.random() * n);
      for (let t = 0; t < 5 && n > 1 && prev && item.q.variants[k].q === prev; t++) k = Math.floor(Math.random() * n);
      item.vq = { ...item.q, ...item.q.variants[k], vi: k };
    }
    const q = item.vq || item.q;
    if (s.ctrl && s.ctrl.destroy) s.ctrl.destroy();
    app.innerHTML = `
      <div class="crumb"><a href="#/g/${s.gid}">← ${Z(s.title)}</a>
        <span class="dots">${s.list.map((_, k) => `<i class="${k < s.i ? (s.results[k] === 'p' ? 'pd' : s.results[k] ? 'ok' : 'no') : k === s.i ? 'cur' : ''}"></i>`).join('')}</span></div>
      <div class="card" id="card">
        <div class="qhead"><span class="qtype">${Z(q.tn || TYPE_NAME[q.type] || '')}</span><span class="qno">${Z(`第 ${s.i + 1} / ${s.list.length} 題`)}</span>
          <button class="btn ghost speak" id="speak" title="唸題目">🔊</button></div>
        <div class="qbody" id="qbody"></div>
        <div class="feedback hidden" id="fb"></div>
        <div class="qfoot"><button class="btn primary big" id="check">${Z(s.exam ? (s.i + 1 < s.list.length ? '下一題 →' : '交卷') : '對答案')}</button></div>
      </div>`;
    $('#speak').onclick = () => R.speak(q.q);
    const ctrl = s.ctrl = TYPES[q.type](q, $('#qbody'), () => {});
    // 沒寫完也能送出（算錯）。剛換題的 0.6 秒內不收，免得連點兩下把下一題空白送出去
    const t0 = Date.now();
    $('#check').onclick = () => { if (Date.now() - t0 > 600) grade(q, u, ctrl); };
  }

  async function grade(q, u, ctrl) {
    const s = session;
    const skip = !ctrl.ready(), r = ctrl.grade();
    if (skip) { r.correct = false; r.pending = false; r.extra = { ...r.extra, pending: false, skip: true }; }   // 有沒寫的就算錯，不用等家長判
    ctrl.lock && ctrl.lock();
    s.answers[s.i] = r.answerHtml + (skip ? `<small>${Z('（沒寫完）')}</small>` : '');
    const fb = $('#fb');
    fb.classList.remove('hidden');
    fb.className = 'feedback ' + (r.pending ? 'pend' : r.correct ? 'ok' : 'no');
    fb.innerHTML = r.pending
      ? `<div class="big-mark">📝</div><div>${Z((r.note || '') + '寫好了！請爸爸媽媽看看寫得對不對。')}<br>${Z('參考答案：')}<span class="ans">${r.answerHtml}</span></div>`
      : r.correct
      ? `<div class="big-mark">⭕</div><div>${Z('答對了！')}${r.note ? '<br><small>' + esc(r.note) + '</small>' : ''}</div>`
      : `<div class="big-mark">✖️</div><div>${Z(skip ? '還有沒寫完的地方，這題算錯喔！' : '再想想看喔！')}<br>${Z('正確答案：')}<span class="ans">${r.answerHtml}</span></div>`;
    s.results[s.i] = r.pending ? 'p' : r.correct;
    if (s.exam) {   // 模擬考：像真的考試，寫完一題就換下一題，最後交卷才看分數
      saveAttempt(q, u, r); saveProgress(s.results.length >= s.list.length);
      s.i++; s.i < s.list.length ? showQuestion() : showSummary();
      return;
    }
    if (!r.pending) R.beep(r.correct);
    const btn = $('#check');
    btn.innerHTML = s.i + 1 < s.list.length ? Z('下一題') + ' →' : Z('看成績') + ' 🎉';
    btn.disabled = false;
    btn.onclick = () => { s.i++; s.i < s.list.length ? showQuestion() : showSummary(); };
    fb.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    saveAttempt(q, u, r); saveProgress(s.results.length >= s.list.length);
  }
  function saveAttempt(q, u, r) {
    const s = session;
    Store.addAttempt({
      aid: uid(), qid: q.id, grade: s.gid, unit: u.id, type: q.type, ts: Date.now(), device: deviceName(),
      ...(s.rid ? { rid: s.rid, rk: s.unitId, rm: s.mode, rn: s.list.length } : {}),
      correct: r.correct, given: r.given, ...(r.extra || {}),
      // 記下這次實際出的題目內容（數字每次不一樣），家長區才看得到當次的題目
      ...(q.type === 'hand' ? { qtext: q.q, ans: q.a, vi: q.vi } : q.type === 'circle' ? { qtext: q.q, ans: q.at, vi: q.vi } : {
        vi: q.vi, qtext: q.q,
        ...(q.type === 'choice' ? { opts: q.opts, ra: q.a } : {}),   // ra：正確的是第幾個
        ...(q.type === 'match' ? { left: q.left, right: q.right } : {}),
        ...(q.type === 'order' ? { items: q.items, ra: q.a } : {}),
        ...(['fill', 'write', 'draw', 'ring', 'tf'].includes(q.type) ? { ans: q.a } : {}),
      }),
    });
  }

  // 成績頁的「錯題重練」：這一回算錯的題目重新出一次（數字會換一組）。等爸媽批改的不算錯
  function roundWrong(s) { return s.list.filter((_, k) => s.results[k] === false).map(({ q, u }) => ({ q, u })); }
  const wrongBtnHtml = n => n ? `<button class="btn primary big" id="redo">${Z(`錯題重練（${n} 題）`)}</button>` : '';
  function bindRedo(s, ws) { if ($('#redo')) $('#redo').onclick = () => viewPlay(s.gid, s.unitId, 'wrong', s.sec, true, ws); }

  function showSummary() {
    const s = session, pd = s.results.filter(x => x === 'p').length, n = s.results.filter(x => x === true).length, t = s.list.length - pd;
    const stars = !t ? 3 : starsOf(n, t);
    if (s.exam) return examSummary(s, n, t, pd);
    const wrongs = s.list.filter((_, k) => !s.results[k]);
    const L = Store.latestByQ();
    let left = 0;
    const bk = banks[s.gid];
    if (s.unitId === 'all') bk.units.forEach(u => { if (!u.hidden) u.questions.forEach(q => { if (!L[q.id]) left++; }); });
    else { const uu = bk.units.find(x => x.id === s.unitId); if (uu) unitPool(bk, uu, s.sec).forEach(({ q }) => { if (!L[q.id]) left++; }); }
    const rv = s.mode === 'exam' && (bk.exams || []).find(e => e.id === s.unitId);   // 總複習
    if (rv) bk.units.forEach(u => { if (rv.units.includes(u.id)) u.questions.forEach(q => { if (!L[q.id]) left++; }); });
    const redo = roundWrong(s), isW = s.mode === 'wrong', ex = (bk.exams || []).find(e => e.id === s.unitId);
    // 錯題重練每回有題數上限，這回都練對了但範圍裡還有錯題，就接著練
    const more = isW && !redo.length ? scopePool(bk, s.unitId, s.sec).filter(x => isWrong(L[x.q.id])).length : 0;
    app.innerHTML = `
      <div class="card summary">
        <div class="stars">${'⭐'.repeat(stars)}${'☆'.repeat(3 - stars)}</div>
        <h1>${Z(t ? `答對 ${n} / ${t} 題` : '全部寫完了！')}</h1>
        ${pd ? `<p>${Z(`還有 ${pd} 題手寫的字，請爸爸媽媽到家長區看看。`)}</p>` : ''}
        <p>${Z(stars === 3 ? '全部答對，好厲害！' : stars >= 2 ? '很棒喔！再加油一點點！' : '沒關係，多練習就會越來越好！')}</p>
        <p class="hint">${Z(isW ? '練對的題目會從錯題裡消失，還沒練對的下次可以再練。' : left ? '這個範圍還有沒寫過的題目，「再練一回」會先出這些題。' : '這個範圍的題目都寫過了，再練會先出答錯的，再出比較久沒寫的。')}</p>
        ${wrongs.length ? `<div class="wrong-list"><b>${Z('要再練習的題目：')}</b>${wrongs.map(x => `<div class="wq">${rich((x.vq || x.q).q)}</div>`).join('')}</div>` : ''}
        <div class="row">
          ${wrongBtnHtml(redo.length)}${more ? `<button class="btn primary big" id="more">${Z('繼續練其他錯題')}</button>` : ''}
          <button class="btn ${redo.length || more ? '' : 'primary '}big" id="again">${Z(isW && ex && !ex.review ? '再考一次' : '再練一回')}</button>
          <a class="btn big" href="#/g/${s.gid}">${Z('回單元列表')}</a>
        </div>
      </div>`;
    $('#again').onclick = () => viewPlay(s.gid, s.unitId, !isW ? s.mode : ex ? 'exam' : s.unitId === 'all' ? 'mix' : 'new', s.sec, true);
    if (more) $('#more').onclick = () => viewPlay(s.gid, s.unitId, 'wrong', s.sec, true);
    bindRedo(s, redo);
    R.beep(stars >= 2);
  }

  function examSummary(s, n, t, pd) {
    const score = t ? Math.round(n / t * 100) : 0, redo = roundWrong(s);
    const rows = s.list.map((x, k) => {
      const r = s.results[k], q = x.vq || x.q;
      return `<div class="erow ${r === 'p' ? 'pd' : r ? 'ok' : 'no'}"><span class="eno">${k + 1}</span><div class="eq">${rich(q.q)}
        <div class="ea">${r === 'p' ? Z('📝 手寫，等爸媽批改') + '　' + Z('參考答案：') : r ? '⭕' : '❌ ' + Z('正確答案：')}${r === true ? '' : `<b>${s.answers[k] || ''}</b>`}</div></div></div>`;
    }).join('');
    app.innerHTML = `
      <div class="card summary">
        <h2>${Z(s.title)}</h2>
        <div class="score">${t ? score : '—'}<small>${Z('分')}</small></div>
        <p>${Z(`電腦批改的 ${t} 題答對 ${n} 題`)}${pd ? `${Z(`，還有 ${pd} 題手寫的請爸爸媽媽到家長區批改`)}` : ''}${Z('。')}</p>
        <div class="row">
          ${wrongBtnHtml(redo.length)}
          <button class="btn ${redo.length ? '' : 'primary '}big" id="again">${Z('再考一次')}</button>
          <a class="btn big" href="#/g/${s.gid}">${Z('回單元列表')}</a>
        </div>
      </div>
      <div class="card exam-review"><b>${Z('看看每一題')}</b>${rows}</div>`;
    $('#again').onclick = () => viewPlay(s.gid, s.unitId, 'exam', undefined, true);
    bindRedo(s, redo);
    R.beep(score >= 70);
  }

  /* ---------------- 題型 ---------------- */
  const png = (hc, bg) => hc.isEmpty() ? undefined : hc.toPNG(bg);            // 沒寫就不存空白圖
  const missed = (hc, box) => box.classList.toggle('missed', hc.isEmpty());   // 送出後，沒寫的格子用紅框標出來
  function tf(q, el, changed) {
    let v = null;
    el.innerHTML = `<div class="qtext">${rich(q.q)}</div>
      <div class="opts tf"><button class="opt" data-v="1">⭕ ${Z('對')}</button><button class="opt" data-v="0">❌ ${Z('錯')}</button></div>`;
    $$('.opt', el).forEach(b => b.onclick = () => { v = b.dataset.v === '1'; $$('.opt', el).forEach(x => x.classList.toggle('sel', x === b)); changed(); });
    return {
      ready: () => v !== null,
      grade: () => ({ correct: v === q.a, given: v === null ? NONE : v ? '⭕' : '❌', answerHtml: q.a ? '⭕ ' + Z('對') : '❌ ' + Z('錯') }),
      lock: () => $$('.opt', el).forEach(b => b.disabled = true),
    };
  }
  function choice(q, el, changed) {
    let v = null;
    el.innerHTML = `<div class="qtext">${rich(q.q)}</div>
      <div class="opts ${q.col ? 'col' : ''} ${q.big ? 'bigtext' : ''}">${q.opts.map((o, i) => `<button class="opt ${/^[^\x00-\x7F\u4e00-\u9fff]{1,3}$/.test(o) ? 'emoji' : ''}" data-i="${i}"><span class="olabel">(${i + 1})</span>${rich(o)}</button>`).join('')}</div>`;
    $$('.opt', el).forEach(b => b.onclick = () => { v = +b.dataset.i; $$('.opt', el).forEach(x => x.classList.toggle('sel', x === b)); changed(); });
    return {
      ready: () => v !== null,
      grade: () => ({ correct: v === q.a, given: v === null ? NONE : v, answerHtml: rich(q.opts[q.a]) }),
      lock: () => $$('.opt', el).forEach((b, i) => { b.disabled = true; if (i === q.a) b.classList.add('right'); }),
    };
  }
  function fill(q, el, changed) {
    const vals = q.a.map(() => '');
    const learn = [];
    el.innerHTML = `<div class="qtext ${q.big ? 'bigtext' : ''}">${rich(q.q, i => `<button class="blank" data-b="${i}">?</button>`)}</div>
      <p class="hint">${Z('點一下')} <span class="blank demo">?</span> ${Z('寫答案')}</p>`;
    let locked = false;
    $$('.blank[data-b]', el).forEach(b => b.onclick = () => {
      if (locked) return;
      const i = +b.dataset.b;
      openPad({ title: '寫下答案', initial: vals[i] }, (val) => {
        vals[i] = val; b.textContent = val || '?'; b.classList.toggle('filled', !!val); changed();
      });
    });
    return {
      ready: () => vals.every(v => v !== ''),
      grade: () => ({ correct: vals.every((v, i) => +v === q.a[i]), given: vals.map(v => v || NONE).join('、'), answerHtml: q.a.join('、') }),
      lock: () => { locked = true; $$('.blank[data-b]', el).forEach((b, i) => b.classList.add(vals[i] !== '' && +vals[i] === q.a[i] ? 'right' : 'wrong')); },
    };
  }
  function match(q, el, changed) {
    const order = shuffle(q.right.map((_, i) => i));
    const links = q.left.map(() => null); // left i -> right original index
    let sel = null, locked = false;
    el.innerHTML = `<div class="qtext">${rich(q.q)}</div>
      <p class="hint">${Z('先點左邊，再點右邊，就會連起來。點一下連好的可以取消。')}</p>
      <div class="match" id="match"><svg class="lines"></svg>
        <div class="mcol">${q.left.map((t, i) => `<button class="mitem" data-s="L" data-i="${i}">${rich(t)}<i class="dot r"></i></button>`).join('')}</div>
        <div class="mcol">${order.map(i => `<button class="mitem" data-s="R" data-i="${i}"><i class="dot l"></i>${rich(q.right[i])}</button>`).join('')}</div>
      </div>`;
    const box = $('#match', el), svg = $('svg', box);
    const item = (s, i) => $(`.mitem[data-s="${s}"][data-i="${i}"]`, box);
    function draw(result) {
      const br = box.getBoundingClientRect();
      svg.setAttribute('width', br.width); svg.setAttribute('height', br.height);
      let h = '';
      const line = (l, r, cls) => {
        const a = item('L', l).getBoundingClientRect(), b = item('R', r).getBoundingClientRect();
        h += `<line class="${cls}" x1="${a.right - br.left}" y1="${a.top + a.height / 2 - br.top}" x2="${b.left - br.left}" y2="${b.top + b.height / 2 - br.top}"/>`;
      };
      links.forEach((r, l) => { if (r !== null) line(l, r, result ? (r === q.a[l] ? 'ok' : 'no') : ''); });
      if (result) links.forEach((r, l) => { if (r !== q.a[l]) line(l, q.a[l], 'fix'); });
      svg.innerHTML = h;
      $$('.mitem', box).forEach(b => {
        const s = b.dataset.s, i = +b.dataset.i;
        b.classList.toggle('sel', !!sel && sel.s === s && sel.i === i);
        b.classList.toggle('linked', s === 'L' ? links[i] !== null : links.includes(i));
      });
    }
    $$('.mitem', box).forEach(b => b.onclick = () => {
      if (locked) return;
      const s = b.dataset.s, i = +b.dataset.i;
      // 點已經連好的：取消
      if (!sel && (s === 'L' ? links[i] !== null : links.includes(i))) {
        if (s === 'L') links[i] = null; else links[links.indexOf(i)] = null;
        draw(); changed(); return;
      }
      if (!sel || sel.s === s) { sel = (sel && sel.s === s && sel.i === i) ? null : { s, i }; draw(); return; }
      const l = s === 'L' ? i : sel.i, r = s === 'R' ? i : sel.i;
      const old = links.indexOf(r); if (old >= 0) links[old] = null;
      links[l] = r; sel = null; draw(); changed();
    });
    const onR = () => draw(locked);
    window.addEventListener('resize', onR);
    requestAnimationFrame(() => draw());
    return {
      ready: () => links.every(x => x !== null),
      grade: () => ({ correct: links.every((r, l) => r === q.a[l]), given: links.join(','), answerHtml: '<span class="mpairs">' + q.left.map((l, i) => `<span class="mpair">${rich(l)} — ${rich(q.right[q.a[i]])}</span>`).join('') + '</span>' }),
      lock: () => { locked = true; draw(true); },
      destroy: () => window.removeEventListener('resize', onR),
    };
  }
  function order(q, el, changed) {
    let seq = [], locked = false;
    el.innerHTML = `<div class="qtext">${rich(q.q)}</div>
      <div class="opts order">${q.items.map((t, i) => `<button class="opt" data-i="${i}"><span class="badge"></span>${rich(t)}</button>`).join('')}</div>
      <p class="hint">${Z('點錯了？再點一次就可以取消。')}</p>`;
    const paint = () => $$('.opt', el).forEach(b => { const k = seq.indexOf(+b.dataset.i); b.classList.toggle('sel', k >= 0); $('.badge', b).textContent = k >= 0 ? k + 1 : ''; });
    $$('.opt', el).forEach(b => b.onclick = () => {
      if (locked) return;
      const i = +b.dataset.i, k = seq.indexOf(i);
      if (k >= 0) seq = seq.slice(0, k); else seq.push(i);
      paint(); changed();
    });
    return {
      ready: () => seq.length === q.items.length,
      grade: () => ({ correct: seq.every((v, k) => v === q.a[k]), given: seq.map(i => q.items[i]).join(' → ') || NONE, answerHtml: q.a.map(i => rich(q.items[i])).join(' → ') }),
      lock: () => { locked = true; $$('.opt', el).forEach(b => b.disabled = true); },
    };
  }
  function write(q, el, changed) {
    let ans = '', seen = '', locked = false;
    // 加減題只認 + -，避免把歪掉的 + 認成 ×；乘除題才加上 × ÷
    const fchars = '0123456789+-=' + (/[×÷]/.test(q.op || '') ? '×÷' : '');
    el.innerHTML = `<div class="qtext">${rich(q.q)}</div>
      <div class="wlabel"><span>${Z('算式：')}</span><span class="seen">電腦看到：<b id="fseen">（還沒寫）</b></span></div>
      <canvas class="hand formula" id="fcv"></canvas>
      <div class="pad-tools small"><button class="btn" id="fundo">${Z('↩️ 擦一筆')}</button><button class="btn" id="fclr">${Z('🧽 全部擦')}</button></div>
      <div class="wans">${Z('答：')}<button class="blank" id="ablank">?</button> ${Z(q.unit || '')}</div>`;
    const read = () => {   // 剛寫完就按對答案時，批改前也會再認一次
      seen = hc.isEmpty() ? '' : HandRec.recognize(hc.strokes, fchars).text;
      $('#fseen', el).textContent = seen || '（還沒寫）';
    };
    const hc = new R.HandCanvas($('#fcv', el), { onChange: () => { read(); changed(); } });
    $('#fundo', el).onclick = () => !locked && hc.undo();
    $('#fclr', el).onclick = () => !locked && hc.clear();
    const blank = $('#ablank', el);
    blank.onclick = () => { if (!locked) openPad({ title: '答案是多少？', initial: ans }, v => { ans = v; blank.textContent = v || '?'; blank.classList.toggle('filled', !!v); changed(); }); };
    function checkFormula() {
      const m = seen.match(/^(\d+)([+\-×÷])(\d+)=(\d+)$/);
      if (!m) return null;
      const a = +m[1], b = +m[3], r = +m[4];
      const v = { '+': a + b, '-': a - b, '×': a * b, '÷': a / b }[m[2]];
      return (!q.op || q.op === m[2]) && v === q.a && r === q.a;
    }
    return {
      ready: () => ans !== '' && !hc.isEmpty(),
      grade: () => {
        read();
        const ansOk = ans !== '' && +ans === q.a, f = checkFormula();
        const pending = f !== true;
        return {
          correct: ansOk, given: ans || NONE,
          note: f === true ? '算式也寫對了！' : '算式請爸爸媽媽看一下喔。',
          answerHtml: `${q.a} ${esc(q.unit || '')}`,
          extra: { formula: seen, fok: f, pending, img: png(hc) },
        };
      },
      lock: () => { locked = true; missed(hc, $('#fcv', el)); blank.classList.add(ans !== '' && +ans === q.a ? 'right' : 'wrong'); },
      destroy: () => hc.destroy(),
    };
  }
  /* ---------- 畫圖題共用：寫算式、填空格 ---------- */
  function formulaPart(q, host, changed, isLocked) {
    let seen = '';
    const fchars = '0123456789+-=' + (/[×÷]/.test(q.op || '') ? '×÷' : '');
    host.innerHTML = `<div class="wlabel"><span>${Z('算式：')}</span><span class="seen">電腦看到：<b class="fseen">（還沒寫）</b></span></div>
      <canvas class="hand formula"></canvas>
      <div class="pad-tools small"><button class="btn fundo">${Z('↩️ 擦一筆')}</button><button class="btn fclr">${Z('🧽 全部擦')}</button></div>`;
    const read = () => {
      seen = hc.isEmpty() ? '' : HandRec.recognize(hc.strokes, fchars).text;
      $('.fseen', host).textContent = seen || '（還沒寫）';
    };
    const hc = new R.HandCanvas($('canvas', host), { onChange: () => { read(); changed(); } });
    $('.fundo', host).onclick = () => !isLocked() && hc.undo();
    $('.fclr', host).onclick = () => !isLocked() && hc.clear();
    return {
      hc,
      seen: () => seen,
      check() {
        read();
        const m = seen.match(/^(\d+)([+\-×÷])(\d+)=(\d+)$/);
        if (!m) return null;
        const a = +m[1], b = +m[3], r = +m[4];
        const v = { '+': a + b, '-': a - b, '×': a * b, '÷': a / b }[m[2]];
        return (!q.op || q.op === m[2]) && v === q.a && r === q.a;
      },
    };
  }
  function blanksIn(host, answers, changed, isLocked) {
    const vals = answers.map(() => '');
    $$('.blank[data-b]', host).forEach(b => b.onclick = () => {
      if (isLocked()) return;
      const i = +b.dataset.b;
      openPad({ title: '寫下答案', initial: vals[i] }, v => { vals[i] = v; b.textContent = v || '?'; b.classList.toggle('filled', !!v); changed(); });
    });
    return {
      vals,
      ready: () => vals.every(v => v !== ''),
      ok: () => vals.every((v, i) => v !== '' && +v === answers[i]),
      lock: () => $$('.blank[data-b]', host).forEach((b, i) => b.classList.add(vals[i] !== '' && +vals[i] === answers[i] ? 'right' : 'wrong')),
    };
  }

  /* ---------- 認圖：一筆畫的大小、○、圈起來 ---------- */
  function sInfo(s) {
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, L = 0;
    s.forEach((p, i) => { x0 = Math.min(x0, p.x); y0 = Math.min(y0, p.y); x1 = Math.max(x1, p.x); y1 = Math.max(y1, p.y); if (i) L += Math.hypot(p.x - s[i - 1].x, p.y - s[i - 1].y); });
    const a = s[0], b = s[s.length - 1];
    return { x0, y0, x1, y1, w: x1 - x0, h: y1 - y0, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, L, gap: Math.hypot(a.x - b.x, a.y - b.y) };
  }
  // 一筆畫是不是 ○：大致是圓的、頭尾接近、繞了大半圈
  function isCircle(i) {
    const big = Math.max(i.w, i.h), small = Math.min(i.w, i.h);
    return big >= 10 && small >= 6 && big / small <= 3.5 && i.gap <= Math.max(0.45 * big, 8) && i.L >= 1.8 * big;
  }
  // 算畫了幾個 ○、劃掉幾個（重描同一個 ○ 只算一個）
  function countCircles(strokes) {
    const circles = [], lines = [];
    for (const s of strokes) {
      const i = sInfo(s);
      if (isCircle(i)) {
        const same = circles.find(c => Math.abs(c.cx - i.cx) < 0.35 * Math.min(c.w, i.w, c.h, i.h) + 3 && Math.abs(c.cy - i.cy) < 0.35 * Math.min(c.w, i.w, c.h, i.h) + 3 && Math.max(c.w, i.w) / Math.max(1, Math.min(c.w, i.w)) < 1.7);
        if (!same) circles.push({ ...i, crossed: false });
      } else if (i.L >= 8) lines.push(s);
    }
    for (const s of lines) {
      for (let k = 0; k < s.length; k++) {
        const a = s[Math.max(0, k - 1)], b = s[k], n = Math.max(1, Math.ceil(Math.hypot(b.x - a.x, b.y - a.y) / 2));
        for (let t = 0; t <= n; t++) {
          const x = a.x + (b.x - a.x) * t / n, y = a.y + (b.y - a.y) * t / n;
          for (const c of circles) if (!c.crossed && x > c.x0 + c.w * 0.15 && x < c.x1 - c.w * 0.15 && y > c.y0 + c.h * 0.15 && y < c.y1 - c.h * 0.15) c.crossed = true;
        }
      }
    }
    return { circles, n: circles.length, x: circles.filter(c => c.crossed).length };
  }
  function inPoly(p, s) {
    let inside = false;
    for (let i = 0, j = s.length - 1; i < s.length; j = i++) {
      const a = s[i], b = s[j];
      if ((a.y > p.y) !== (b.y > p.y) && p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x) inside = !inside;
    }
    return inside;
  }
  // 圈圈題：每一筆夠大、大致封閉的線算一圈，看圈住哪些圖
  function findLoops(strokes, pts, cell) {
    const loops = [];
    for (const s of strokes) {
      if (s.length < 5) continue;
      const i = sInfo(s), big = Math.max(i.w, i.h);
      if (big < cell * 0.9 || i.gap > Math.max(0.6 * big, cell * 1.2)) continue;
      const inside = [];
      pts.forEach((p, k) => { if (inPoly(p, s)) inside.push(k); });
      if (inside.length) loops.push({ s, i, inside });
    }
    return loops;
  }

  /* ---------- 先畫○再列式 ---------- */
  function draw(q, el, changed) {
    let ans = '', locked = false, res = { n: 0, x: 0, circles: [] }, shown = false;
    const hasAns = q.a !== undefined, d = q.draw;
    el.innerHTML = `<div class="qtext">${rich(q.q)}</div>
      <div class="wlabel"><span>${Z('畫 ○：')}</span></div>
      <p class="hint">${Z('一個 ○ 畫一筆' + (d.x ? '，劃掉用一條線' : '') + '。用滑鼠點一下也可以蓋一個 ○。')}</p>
      <canvas class="hand drawpad" id="dcv"></canvas>
      <div class="pad-tools small"><button class="btn" id="dundo">${Z('↩️ 擦一筆')}</button><button class="btn" id="dclr">${Z('🧽 全部擦')}</button></div>
      <div id="fpart"></div>
      ${hasAns ? `<div class="wans">${Z('答：')}<button class="blank" id="ablank">?</button> ${Z(q.unit || (q.op ? '' : '個'))}</div>` : ''}`;
    const isLocked = () => locked;
    const hc = new R.HandCanvas($('#dcv', el), {
      guides: false, lineWidth: 4, tapStamp: 15,
      decorate: (x) => {
        for (const c of res.circles) {
          x.fillStyle = c.crossed ? 'rgba(150,150,150,.25)' : 'rgba(52,168,83,.16)';
          x.beginPath(); x.ellipse(c.cx, c.cy, c.w / 2, c.h / 2, 0, 0, 7); x.fill();
        }
        if (shown) {
          x.font = 'bold 18px sans-serif'; x.fillStyle = res.n === d.n && res.x === d.x ? '#188038' : '#d93025';
          x.fillText(`電腦數到 ${res.n} 個 ○` + (d.x || res.x ? `，劃掉 ${res.x} 個` : ''), 10, 24);
        }
      },
      onChange: () => { res = countCircles(hc.strokes); hc.draw(); changed(); },
    });
    $('#dundo', el).onclick = () => !locked && hc.undo();
    $('#dclr', el).onclick = () => !locked && hc.clear();
    const fp = q.op ? formulaPart(q, $('#fpart', el), changed, isLocked) : null;
    const blank = $('#ablank', el);
    if (blank) blank.onclick = () => { if (!locked) openPad({ title: '答案是多少？', initial: ans }, v => { ans = v; blank.textContent = v || '?'; blank.classList.toggle('filled', !!v); changed(); }); };
    return {
      ready: () => !hc.isEmpty() && (!hasAns || ans !== '') && (!fp || !fp.hc.isEmpty()),
      grade: () => {
        res = countCircles(hc.strokes);
        const drawOk = res.n === d.n && res.x === (d.x || 0);
        const ansOk = !hasAns || (ans !== '' && +ans === q.a);
        const f = fp ? fp.check() : true;
        const notes = [`電腦數到 ${res.n} 個 ○` + (d.x || res.x ? `，劃掉 ${res.x} 個` : '') + (drawOk ? '，畫對了！' : '')];
        if (fp) notes.push(f === true ? '算式也寫對了！' : '算式請爸爸媽媽看一下喔。');
        const want = `要畫 ${d.n} 個 ○` + (d.x ? `，再劃掉 ${d.x} 個` : '');
        return {
          correct: drawOk && ansOk, given: hasAns ? ans || NONE : `${res.n} 個○`, note: notes.join(''),
          answerHtml: `<span class="aline">${Z(want)}</span>` + (hasAns ? `<span class="aline">${Z('答：')}${q.a} ${esc(q.unit || '')}</span>` : '') + (!drawOk && ansOk ? `<span class="aline"><small>${esc(notes[0])}</small></span>` : ''),
          extra: { dcount: res.n, dcross: res.x, img2: png(hc), pending: (!!fp && f !== true) || (!drawOk && ansOk), ...(fp ? { formula: fp.seen(), fok: f, img: png(fp.hc) } : {}) },
        };
      },
      lock: () => { locked = true; shown = true; hc.draw(); missed(hc, $('#dcv', el)); if (fp) missed(fp.hc, $('#fpart canvas', el)); if (blank) blank.classList.add(ans !== '' && +ans === q.a ? 'right' : 'wrong'); },
      destroy: () => { hc.destroy(); fp && fp.hc.destroy(); },
    };
  }

  /* ---------- 十個一圈 ---------- */
  function seeded(str) { let h = 2166136261; for (const c of str) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return () => { h = Math.imul(h ^ (h >>> 15), 2246822507); h = Math.imul(h ^ (h >>> 13), 3266489909); h ^= h >>> 16; return (h >>> 0) / 4294967296; }; }
  function ring(q, el, changed) {
    const { e, n } = q.ring, tens = Math.floor(n / 10);
    const cols = n > 20 ? 8 : 6, rows = Math.ceil(n * 1.3 / cols);
    const rnd = seeded(q.id + ':' + n + ':' + e);
    const cells = Array.from({ length: cols * rows }, (_, k) => k);
    for (let k = cells.length - 1; k > 0; k--) { const j = Math.floor(rnd() * (k + 1)); [cells[k], cells[j]] = [cells[j], cells[k]]; }
    const pos = cells.slice(0, n).sort((a, b) => a - b).map(k => ({ fx: ((k % cols) + 0.5 + (rnd() - 0.5) * 0.36) / cols, fy: (Math.floor(k / cols) + 0.5 + (rnd() - 0.5) * 0.3) / rows }));
    let locked = false, loops = [], shown = false;
    el.innerHTML = `<div class="qtext">${rich(q.q)}</div>
      <div class="ringbox" id="rbox" style="aspect-ratio:${cols} / ${(rows * 1.0).toFixed(2)}">
        <div class="ritems">${pos.map(p => `<span class="ritem" style="left:${(p.fx * 100).toFixed(2)}%;top:${(p.fy * 100).toFixed(2)}%">${esc(e)}</span>`).join('')}</div>
        <canvas class="hand ringpad" id="rcv"></canvas>
      </div>
      <div class="pad-tools small"><button class="btn" id="rundo">${Z('↩️ 擦一筆')}</button><button class="btn" id="rclr">${Z('🧽 全部擦')}</button></div>
      <div class="qtext">${rich(q.ask, i => `<button class="blank" data-b="${i}">?</button>`)}</div>`;
    const box = $('#rbox', el), isLocked = () => locked;
    const geo = () => { const w = box.clientWidth; return { w, cell: w / cols, pts: pos.map(p => ({ x: p.fx * w, y: p.fy * box.clientHeight })) }; };
    const fit = () => box.style.setProperty('--rsz', Math.round(box.clientWidth / cols * 0.55) + 'px');
    const calc = () => { const g = geo(); loops = findLoops(hc.strokes, g.pts, g.cell); };
    const hc = new R.HandCanvas($('#rcv', el), {
      guides: false, lineWidth: 4, scaleOnResize: true,
      decorate: (x) => {
        for (const L of loops) {
          const ok = L.inside.length === 10;
          x.fillStyle = shown ? (ok ? 'rgba(52,168,83,.18)' : 'rgba(217,48,37,.15)') : 'rgba(251,188,4,.18)';
          x.beginPath(); L.s.forEach((p, k) => k ? x.lineTo(p.x, p.y) : x.moveTo(p.x, p.y)); x.closePath(); x.fill();
          if (shown) {
            const bx = L.i.x0 + 4, by = L.i.y0 + 4;
            x.fillStyle = ok ? '#188038' : '#d93025'; x.beginPath(); x.arc(bx + 13, by + 13, 14, 0, 7); x.fill();
            x.fillStyle = '#fff'; x.font = 'bold 16px sans-serif'; x.textAlign = 'center'; x.fillText(L.inside.length, bx + 13, by + 19);
          }
        }
      },
      onChange: () => { calc(); hc.draw(); changed(); },
    });
    const ro = new ResizeObserver(() => { fit(); calc(); hc.draw(); }); ro.observe(box); fit();
    $('#rundo', el).onclick = () => !locked && hc.undo();
    $('#rclr', el).onclick = () => !locked && hc.clear();
    const bl = blanksIn(el, q.a, changed, isLocked);
    return {
      ready: () => bl.ready() && !hc.isEmpty(),
      grade: () => {
        calc();
        const seen = {}; let dup = false;
        loops.forEach(L => L.inside.forEach(k => { if (seen[k]) dup = true; seen[k] = 1; }));
        const good = loops.filter(L => L.inside.length === 10).length;
        const ringOk = good === tens && loops.length === tens && !dup;
        const counts = loops.map(L => L.inside.length);
        const note = `電腦看到 ${loops.length} 圈` + (counts.length ? `（${counts.map(c => c + ' 個').join('、')}）` : '') + (ringOk ? '，圈對了！' : '');
        const g = geo(), fs = Math.round(g.cell * 0.55);
        return {
          correct: ringOk && bl.ok(), given: bl.vals.map(v => v || NONE).join('、'), note,
          answerHtml: `<span class="aline">${Z(`每 10 個圈一圈，要圈 ${tens} 圈。`)}</span><span class="aline">${rich(q.ask, i => `<b>${q.a[i]}</b>`)}</span>` + (!ringOk ? `<span class="aline"><small>${esc(note)}</small></span>` : ''),
          extra: { rings: counts.join(',') || '0', pending: !ringOk && bl.ok(), img: png(hc, x => { x.font = fs + 'px sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; g.pts.forEach(p => x.fillText(e, p.x, p.y)); }) },
        };
      },
      lock: () => { locked = true; shown = true; calc(); hc.draw(); missed(hc, box); bl.lock(); },
      destroy: () => { hc.destroy(); ro.disconnect(); },
    };
  }
  /* ---------- 國語手寫題：看注音寫國字、看國字寫注音、造詞、造句 ----------
     題目裡的 {{hz:ㄩˊ}} 是寫國字的田字格（旁邊印注音），{{hp:魚}} 是國字旁邊寫注音的直格，
     {{hw:4}} 是一排 4 個格子（造詞、造句），3 格以上放大時一次寫一格。電腦不認字，存下筆跡給家長在家長區判對錯。 */
  function tianBg(cols, rows, cross = true) {
    return (x, w, h) => {
      const cw = w / cols, ch = h / rows;
      x.strokeStyle = '#9fc0e8'; x.lineWidth = 1.2;
      for (let i = 1; i < cols; i++) { x.beginPath(); x.moveTo(i * cw, 0); x.lineTo(i * cw, h); x.stroke(); }
      for (let j = 1; j < rows; j++) { x.beginPath(); x.moveTo(0, j * ch); x.lineTo(w, j * ch); x.stroke(); }
      if (!cross) return;
      x.strokeStyle = '#d3e2f5'; x.setLineDash([5, 5]);
      for (let i = 0; i < cols; i++) { x.beginPath(); x.moveTo((i + .5) * cw, 0); x.lineTo((i + .5) * cw, h); x.stroke(); }
      for (let j = 0; j < rows; j++) { x.beginPath(); x.moveTo(0, (j + .5) * ch); x.lineTo(w, (j + .5) * ch); x.stroke(); }
      x.setLineDash([]);
    };
  }
  const isZy = t => /^[ㄅ-ㄩˊˇˋ˙ ]+$/.test(String(t));
  const ansShow = a => [].concat(a).map(x => isZy(x) ? rich(`{{zy:${x}}}`) : esc(x)).join('、');
  // 句子裡每個國字都可以點（圈多餘的字、圈錯字）
  function tapHtml(arg, g) {
    const cells = R.zyCells(arg);
    return `<span class="tapg" data-g="${g}">${Array.from(arg).map((c, j) => /[\u4e00-\u9fff]/.test(c) ? `<button class="cpick tap" data-g="${g}" data-j="${j}">${cells[j]}</button>` : cells[j]).join('')}</span>`;
  }
  // 改錯字：{{tap:句子}} 先圈出錯字（q.tap 是位置、q.tapt 是錯字，電腦判），再手寫正確的字（家長判）
  function hand(q, el, changed) {
    let locked = false, zoom = null;
    const labels = [], taps = [];   // taps：每個要圈的句子，v 是圈到的位置
    const html = rich(q.q, null, (kind, arg, i) => {
      if (kind === 'tap') { taps.push({ g: i, cs: Array.from(arg), v: null }); return tapHtml(arg, i); }
      if (kind === 'hz') { labels[i] = { kind, html: R.zyOnly(arg, 'hzy') }; return `<span class="hslot hz" data-h="${i}"><canvas class="hand hcell"></canvas>${R.zyOnly(arg, 'hzy')}</span>`; }
      if (kind === 'hp') { labels[i] = { kind, html: `<span class="hgiven">${esc(arg)}</span>` }; return `<span class="hslot hp" data-h="${i}"><span class="hgiven">${esc(arg)}</span><canvas class="hand hzbox"></canvas></span>`; }
      const n = Math.max(1, +arg || 2), cols = Math.min(n, 8), rows = Math.ceil(n / cols);
      labels[i] = { kind, n, cols, rows };
      return `<span class="hslot hw" data-h="${i}"><canvas class="hand hrow" style="--c:${cols};--r:${rows}"></canvas></span>`;
    });
    el.innerHTML = `<div class="qtext ctext">${html}</div>
      <p class="hint">${Z((taps.length ? '先點一下錯字，把它圈起來。再' : '') + '點一下格子，會跳出大格子給你寫。' + (labels.some(L => L && L.kind === 'hw' && L.n >= 3) ? '一次寫一個字，寫好按「下一格」，全部寫完按「寫好了」。' : '寫好按「寫好了」。'))}</p>`;
    const picks = (t, root) => $$(`.cpick[data-g="${t.g}"]`, root);
    const paintTaps = root => taps.forEach(t => picks(t, root).forEach(b => b.classList.toggle('on', t.v === +b.dataset.j)));
    taps.forEach(t => picks(t, el).forEach(b => b.onclick = () => { if (locked) return; t.v = +b.dataset.j; paintTaps(el); changed(); }));
    const BIG_LW = { hz: 10, hp: 8, hw: 8 };
    const slots = $$('.hslot[data-h]', el).map(sp => {
      const k = +sp.dataset.h, L = labels[k], cv = $('canvas', sp);
      const bg = L.kind === 'hp' ? tianBg(1, 1, false) : L.kind === 'hw' ? tianBg(L.cols, L.rows) : tianBg(1, 1);
      const hc = new R.HandCanvas(cv, { guides: false, lineWidth: 3, bg, scaleOnResize: true });
      sp.addEventListener('click', e => {
        if (locked) return;
        if (L.kind !== 'hw' || L.n < 3) return openZoom(k);
        const r = cv.getBoundingClientRect(), at = (v, n) => Math.max(0, Math.min(n - 1, Math.floor(v * n)));
        openCells(k, at((e.clientY - r.top) / r.height, L.rows) * L.cols + at((e.clientX - r.left) / r.width, L.cols));
      });
      return { k, sp, cv, hc, L, bg };
    });
    // 大格子上方的題目（只看不能點）；now 是正在寫的那一排格子，標成橘色
    const zoomQ = now => rich(q.q, null, (kind, arg, i) => kind === 'tap' ? tapHtml(arg, i) : i === now ? `<span class="hnow">${R.handStatic(kind, arg)}</span>` : R.handStatic(kind, arg));
    // 造句、短語（3 格以上）：一次只放大一格，寫完按「下一格」。cells 存每格的筆跡，座標是 0～1 的比例
    function openCells(k, start) {
      const sl = slots.find(s => s.k === k), { n, cols, rows } = sl.L, LW = 0.028;
      const cells = sl.cells || (sl.cells = Array.from({ length: n }, () => []));
      let cur = cells.some(c => c.length) ? Math.min(start, n - 1) : 0;   // 整排都還沒寫就從第一格開始
      const ov = document.createElement('div');
      ov.className = 'hzoom cells';
      ov.innerHTML = `<div class="hzoom-box">
          <div class="hzoom-q">${zoomQ(k)}</div>
          <div class="hzoom-strip" style="--n:${n}">${cells.map((_, i) => `<button data-c="${i}" aria-label="第 ${i + 1} 格"><canvas width="104" height="104"></canvas></button>`).join('')}</div>
          <div class="hzoom-stage"><canvas class="hand hzoomcv"></canvas></div>
          <div class="pad-tools"><button class="btn" data-z="undo">${Z('↩️ 擦一筆')}</button><button class="btn" data-z="clear">${Z('🧽 擦這格')}</button><button class="btn" data-z="prev">${Z('◀ 上一格')}</button><button class="btn" data-z="next">${Z('下一格 ▶')}</button><button class="btn" data-z="ok">${Z('✔ 寫好了')}</button></div>
        </div>`;
      document.body.appendChild(ov);
      const bt = z => $(`[data-z="${z}"]`, ov), thumbs = $$('.hzoom-strip button', ov);
      const big = new R.HandCanvas($('.hzoomcv', ov), { guides: false, bg: tianBg(1, 1), scaleOnResize: true, onChange: () => keep() });
      const thumb = i => {
        const c = $('canvas', thumbs[i]), x = c.getContext('2d'), S = c.width;
        x.clearRect(0, 0, S, S);
        x.strokeStyle = '#1f2d5a'; x.lineWidth = S * 0.045; x.lineCap = x.lineJoin = 'round';
        for (const st of cells[i]) { x.beginPath(); x.moveTo(st[0].x * S, st[0].y * S); st.forEach(p => x.lineTo(p.x * S, p.y * S)); if (st.length === 1) x.lineTo(st[0].x * S + .1, st[0].y * S); x.stroke(); }
      };
      const in01 = v => Math.max(0.01, Math.min(0.99, v));   // 寫出格子外的筆畫收在這一格裡，不會跑到隔壁格
      function keep() {
        cells[cur] = big.strokes.map(st => st.map(p => ({ x: in01(p.x / big.w), y: in01(p.y / big.h) })));
        thumb(cur);
      }
      function show(i) {
        cur = i;
        big.lineWidth = big.w * LW;
        big.strokes = cells[i].map(st => st.map(p => ({ x: p.x * big.w, y: p.y * big.h })));
        big.draw();
        thumbs.forEach((b, j) => b.classList.toggle('on', j === i));
        bt('prev').disabled = i === 0; bt('next').disabled = i === n - 1;
        bt('next').classList.toggle('primary', i < n - 1); bt('ok').classList.toggle('primary', i === n - 1);
      }
      const go = i => { big.cur = null; keep(); show(i); };
      const close = () => {
        keep();
        const cw = sl.hc.w / cols, ch = sl.hc.h / rows;
        sl.hc.strokes = cells.flatMap((c, i) => c.map(st => st.map(p => ({ x: (i % cols + p.x) * cw, y: (Math.floor(i / cols) + p.y) * ch }))));
        sl.hc.lineWidth = Math.max(1.5, cw * LW);
        sl.hc.draw(); changed();
        clearTimeout(big.tmr); big.destroy(); ov.remove(); zoom = null;
      };
      thumbs.forEach((b, i) => { b.onclick = () => go(i); thumb(i); });
      bt('undo').onclick = () => big.undo();
      bt('clear').onclick = () => big.clear();
      bt('prev').onclick = () => go(cur - 1);
      bt('next').onclick = () => go(cur + 1);
      bt('ok').onclick = close;
      show(cur);
      zoom = { close };
    }
    // 放大的書寫格：照小格子的比例放大，寫完把筆跡縮回小格子
    function openZoom(k) {
      const sl = slots.find(s => s.k === k), L = sl.L, sw = sl.hc.w || 1, sh = sl.hc.h || 1, asp = sw / sh;
      const side = L.kind === 'hw' ? 0 : L.kind === 'hp' ? 150 : 150;
      const maxW = Math.min(window.innerWidth * 0.94 - side - 40, 900), maxH = window.innerHeight * (L.kind === 'hp' ? 0.6 : 0.5);
      const W = Math.round(Math.min(maxW, maxH * asp)), H = Math.round(W / asp), f = W / sw;
      const ov = document.createElement('div');
      ov.className = 'hzoom';
      ov.innerHTML = `<div class="hzoom-box">
          <div class="hzoom-q">${zoomQ(-1)}</div>
          <div class="hzoom-stage">${L.kind === 'hp' ? `<span class="hzoom-label">${L.html}</span>` : ''}<canvas class="hand hzoomcv" style="width:${W}px;height:${H}px"></canvas>${L.kind === 'hz' ? `<span class="hzoom-label">${L.html}</span>` : ''}</div>
          <div class="pad-tools"><button class="btn" data-z="undo">${Z('↩️ 擦一筆')}</button><button class="btn" data-z="clear">${Z('🧽 全部擦')}</button><button class="btn" data-z="cancel">✕</button><button class="btn primary" data-z="ok">${Z('✔ 寫好了')}</button></div>
        </div>`;
      document.body.appendChild(ov);
      taps.forEach(t => picks(t, ov).forEach(b => { b.disabled = true; })); paintTaps(ov);   // 大格子上方的句子只看，不能點
      const big = new R.HandCanvas($('canvas', ov), { guides: false, lineWidth: BIG_LW[L.kind], bg: sl.bg });
      big.strokes = sl.hc.strokes.map(st => st.map(p => ({ x: p.x * f, y: p.y * f })));
      big.draw();
      const close = save => {
        if (save) {
          sl.hc.strokes = big.strokes.map(st => st.map(p => ({ x: p.x / f, y: p.y / f })));
          sl.hc.lineWidth = Math.max(1.5, BIG_LW[L.kind] / f);
          sl.hc.draw(); changed();
        }
        big.destroy(); ov.parentNode && ov.parentNode.removeChild(ov); zoom = null;
      };
      ov.querySelectorAll('[data-z]').forEach(bt => bt.onclick = () => {
        const z = bt.dataset.z;
        if (z === 'undo') big.undo(); else if (z === 'clear') big.clear(); else close(z === 'ok');
      });
      zoom = { close };
    }
    // 把所有格子的筆跡拼成一張圖（放大 3 倍畫，比較清楚），給家長看
    function composite() {
      const S = 3, pad = 12 * S; let W = pad, H = 0;
      slots.forEach(s => { W += s.hc.w * S + pad; H = Math.max(H, s.hc.h * S); });
      H += 2 * pad;
      const k = Math.min(1, 900 / W), c = document.createElement('canvas');
      c.width = Math.round(W * k); c.height = Math.round(H * k);
      const x = c.getContext('2d');
      x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.scale(k, k);
      let ox = pad;
      for (const s of slots) {
        const w = s.hc.w * S, h = s.hc.h * S;
        x.save(); x.translate(ox, pad);
        x.strokeStyle = '#7aa7dd'; x.lineWidth = 2 * S; x.strokeRect(0, 0, w, h);
        s.bg(x, w, h);
        x.strokeStyle = '#1f2d5a'; x.lineWidth = s.hc.lineWidth * S; x.lineCap = 'round'; x.lineJoin = 'round';
        for (const st of s.hc.strokes) { x.beginPath(); x.moveTo(st[0].x * S, st[0].y * S); st.forEach(p => x.lineTo(p.x * S, p.y * S)); if (st.length === 1) x.lineTo(st[0].x * S + .1, st[0].y * S); x.stroke(); }
        x.restore(); ox += w + pad;
      }
      return c.toDataURL('image/png');
    }
    return {
      ready: () => slots.length > 0 && slots.every(s => !s.hc.isEmpty()) && taps.every(t => t.v !== null),
      grade: () => {
        const wrote = slots.some(s => !s.hc.isEmpty()), img = wrote ? composite() : undefined;
        if (!taps.length) return { correct: false, pending: true, given: wrote ? '（手寫）' : NONE, answerHtml: ansShow(q.a), extra: { pending: true, img } };
        // 圈錯了就算答錯；圈對了，手寫的字等家長判
        const ok = taps.every((t, k) => t.v === q.tap[k]), bad = q.tapt.join('、');
        return {
          correct: false, pending: ok, note: ok ? '錯字圈對了！' : '',
          given: (taps.some(t => t.v === null) ? `沒圈錯字（錯字是「${bad}」）` : `圈「${taps.map(t => t.cs[t.v]).join('、')}」${ok ? '（圈對了）' : `（圈錯了，錯字是「${bad}」）`}`) + (wrote ? '＋手寫' : '＋沒寫字'),
          answerHtml: Z(`錯字是「${bad}」，要改成「${q.a.join('、')}」`),
          extra: { ...(ok ? { pending: true } : {}), img },
        };
      },
      lock: () => {
        locked = true; el.classList.add('locked'); slots.forEach(s => missed(s.hc, s.cv));
        taps.forEach((t, k) => picks(t, el).forEach(b => { const j = +b.dataset.j; b.disabled = true; if (j === q.tap[k]) b.classList.add('right'); else if (t.v === j) b.classList.add('wrong'); }));
      },
      destroy: () => { if (zoom) zoom.close(false); slots.forEach(s => s.hc.destroy()); },
    };
  }
  /* 圈圈看（國語考卷）：{{sel:張/脹}} 在括號裡圈出對的字；{{tap:句子}} 圈出句子裡多餘的字。q.a 是每一組正確的位置，q.at 是正確的字 */
  function circle(q, el, changed) {
    const groups = [];
    const html = rich(q.q, null, (kind, arg, i) => {
      if (kind === 'sel') {
        groups[i] = { kind, items: arg.split('/') };
        return `<span class="selg" data-g="${i}">（${groups[i].items.map((o, j) => `<button class="cpick${isZy(o) ? ' zyopt' : ''}" data-g="${i}" data-j="${j}">${isZy(o) ? R.zyOnly(o) : esc(o)}</button>`).join('<span class="slash">／</span>')}）</span>`;
      }
      if (kind === 'tap') {
        groups[i] = { kind, items: Array.from(arg) };
        return tapHtml(arg, i);
      }
      return '';
    });
    const v = groups.map(() => null);
    let locked = false;
    const hasTap = groups.some(g => g.kind === 'tap');
    el.innerHTML = `<div class="qtext ctext">${html}</div>
      <p class="hint">${Z(hasTap ? '點一下多出來的字，把它圈起來。點錯了再點別的字。' : '點一下對的字，把它圈起來。')}</p>`;
    const paint = () => $$('.cpick', el).forEach(b => b.classList.toggle('on', v[+b.dataset.g] === +b.dataset.j));
    $$('.cpick', el).forEach(b => b.onclick = () => { if (locked) return; v[+b.dataset.g] = +b.dataset.j; paint(); changed(); });
    const word = (g, j) => j === null || j === undefined ? NONE : groups[g].items[j];
    return {
      ready: () => v.every(x => x !== null),
      grade: () => ({ correct: v.every((x, g) => x === q.a[g]), given: v.map((x, g) => word(g, x)).join('、'), answerHtml: q.a.map((x, g) => ansShow(word(g, x))).join('、') }),
      lock: () => { locked = true; $$('.cpick', el).forEach(b => { const g = +b.dataset.g, j = +b.dataset.j; b.disabled = true; if (j === q.a[g]) b.classList.add('right'); else if (v[g] === j) b.classList.add('wrong'); }); },
    };
  }
  const TYPES = { tf, choice, fill, match, order, write, draw, ring, hand, circle };

  /* ---------------- 手寫/按鍵輸入板 ---------------- */
  const pad = $('#pad');
  let padHC = null, padCb = null, padSeen = '', keysBuf = '', padMode = 'hand', padUsedHand = null;
  function setPadMode(m) {
    padMode = m;
    $('#padHand').classList.toggle('hidden', m !== 'hand');
    $('#padKeys').classList.toggle('hidden', m !== 'keys');
    if (m === 'hand' && padHC) requestAnimationFrame(() => padHC.resize());
  }
  function openPad(opts, cb) {
    padCb = cb;
    $('#padTitle').textContent = opts.title || '寫下答案';
    pad.classList.remove('hidden');
    if (!padHC) padHC = new R.HandCanvas($('#padCanvas'), { lineWidth: 7, onChange: padRecognize });
    padHC.clear(); padUsedHand = null;
    keysBuf = opts.initial || ''; $('#keysShow').innerHTML = keysBuf || '&nbsp;';
    setPadMode('hand'); // 預設手寫；可按「改用數字鍵盤」，或直接按鍵盤數字也會切過去
  }
  function padRecognize() {
    if (!padHC || padHC.isEmpty()) { padSeen = ''; $('#padSeen').textContent = '？'; return; }
    const r = HandRec.recognize(padHC.strokes, '0123456789');
    padSeen = r.text;
    padUsedHand = r.groups.length === 1 ? r.groups[0].strokes : null;
    $('#padSeen').textContent = padSeen || '？';
  }
  function closePad(val) {
    pad.classList.add('hidden');
    const cb = padCb; padCb = null;
    if (cb && val !== undefined) cb(val);
  }
  $('#padClose').onclick = () => closePad();
  $('#padUndo').onclick = () => padHC.undo();
  $('#padClear').onclick = () => padHC.clear();
  $('#padToKeys').onclick = () => { keysBuf = ''; $('#keysShow').innerHTML = '&nbsp;'; setPadMode('keys'); };
  $('#padOk').onclick = () => {
    if (!padSeen) return toast('還沒寫喔！');
    closePad(padSeen.replace(/^0+(?=\d)/, ''));
  };
  function keyIn(k) {
    if (k === 'del') keysBuf = keysBuf.slice(0, -1);
    else if (k === 'hand') return setPadMode('hand');
    else if (/^\d$/.test(k) && keysBuf.length < 3) keysBuf += k;
    $('#keysShow').innerHTML = keysBuf || '&nbsp;';
  }
  $$('#padKeys .keys button').forEach(b => b.onclick = () => keyIn(b.dataset.k || b.textContent));
  $('#keysOk').onclick = () => {
    if (!keysBuf) return toast('還沒按數字喔！');
    // 手寫被認錯、改用按鍵時，把這個字當成新的筆跡樣本，下次就會比較準
    if (padUsedHand && keysBuf.length === 1 && padSeen !== keysBuf) learnSample(keysBuf, padUsedHand);
    closePad(keysBuf.replace(/^0+(?=\d)/, ''));
  };
  document.addEventListener('keydown', e => {
    if (pad.classList.contains('hidden')) return;
    if (/^\d$/.test(e.key)) { if (padMode !== 'keys') { keysBuf = ''; setPadMode('keys'); } keyIn(e.key); }
    else if (e.key === 'Backspace') keyIn('del');
    else if (e.key === 'Enter') (padMode === 'keys' ? $('#keysOk') : $('#padOk')).click();
    else if (e.key === 'Escape') closePad();
  });
  function compact(strokes) { return strokes.map(s => s.filter((_, i) => i % 2 === 0 || i === s.length - 1).map(p => ({ x: Math.round(p.x), y: Math.round(p.y) }))); }
  function learnSample(ch, strokes) {
    const t = JSON.parse(JSON.stringify(Store.data.templates || {}));
    t[ch] = (t[ch] || []).concat([compact(strokes)]).slice(-8);
    Store.saveTemplates(t);
  }

  /* ---------------- 教電腦認字 ---------------- */
  function viewTrain() {
    const chars = '0123456789+-×÷='.split('');
    let cur = 0;
    R.zy.on = zyMode() !== 'off';
    app.innerHTML = `
      <div class="crumb"><a href="#/">← ${Z('回首頁')}</a></div>
      <h1>${Z('✏️ 教電腦認識我的字')}</h1>
      <p class="hint">${Z(`每個字寫 3 次，電腦就會更認得${SITE.kid === '孩子' ? '你' : SITE.kid}的字。寫好一個按「記住」。`)}</p>
      <div class="train-chars" id="tchars"></div>
      <div class="card train">
        <div class="tbig">${Z('請寫：')}<b id="tch"></b></div>
        <canvas class="hand big" id="tcv"></canvas>
        <div class="pad-tools"><button class="btn" id="tclr">🧽 ${Z('擦掉')}</button><button class="btn primary" id="tsave">💾 ${Z('記住')}</button></div>
      </div>
      <div class="card">
        <b>試試看：</b>隨便寫幾個數字或算式，看電腦認不認得
        <canvas class="hand formula" id="tcv2"></canvas>
        <div class="pad-tools small"><span class="seen">電腦看到：<b id="tseen">？</b></span><button class="btn" id="tclr2">🧽 擦掉</button></div>
      </div>
      <p><button class="btn danger" id="treset">清除所有筆跡樣本</button></p>`;
    const hc = new R.HandCanvas($('#tcv'), { lineWidth: 7 });
    const hc2 = new R.HandCanvas($('#tcv2'), { onChange: () => { $('#tseen').textContent = hc2.isEmpty() ? '？' : (HandRec.recognize(hc2.strokes, '0123456789+-×÷=').text || '？'); } });
    function paint() {
      const t = Store.data.templates || {};
      $('#tchars').innerHTML = chars.map((c, i) => `<button class="tc ${i === cur ? 'cur' : ''} ${(t[c] || []).length >= 3 ? 'done' : ''}" data-i="${i}">${c}<small>${(t[c] || []).length}</small></button>`).join('');
      $$('#tchars .tc').forEach(b => b.onclick = () => { cur = +b.dataset.i; hc.clear(); paint(); });
      $('#tch').textContent = chars[cur];
    }
    $('#tclr').onclick = () => hc.clear();
    $('#tclr2').onclick = () => hc2.clear();
    $('#tsave').onclick = () => {
      if (hc.isEmpty()) return toast('還沒寫喔！');
      learnSample(chars[cur], hc.strokes);
      hc.clear();
      const n = (Store.data.templates[chars[cur]] || []).length;
      toast(`記住了！「${chars[cur]}」已經有 ${n} 個樣本`);
      if (n >= 3 && cur < chars.length - 1) cur++;
      paint();
    };
    $('#treset').onclick = () => {
      const b = $('#treset');
      if (b.dataset.sure) { Store.saveTemplates({}); paint(); toast('已清除'); delete b.dataset.sure; b.textContent = '清除所有筆跡樣本'; }
      else { b.dataset.sure = 1; b.textContent = '確定要清除嗎？再按一次'; }
    };
    paint();
  }

  /* ---------------- 家長區 ---------------- */
  let parentFilter = 'all';
  let pSubj = null, pGrade = 'all';   // 家長區篩選：科目、冊（預設跟首頁選的科目）
  /* 選擇題、排順序：紀錄裡有存當次的選項（opts／items）。v1.31 起也存正確的是哪一個（ra）；
     之前的紀錄用題庫裡「題目和選項完全一樣」的那一組找答案，找不到就不標，不拿現在的選項硬湊。 */
  function pastItems(a, info) {
    const key = a.type === 'order' ? 'items' : 'opts', q = info && info.q;
    const list = a[key] || (q && !q.variants && !a.qtext ? q[key] : null);
    if (!list) return null;
    let ra = a.ra;
    if (ra === undefined && q) {
      const same = [q].concat((q.variants || []).map(v => ({ ...q, ...v }))).find(v => (!a.qtext || v.q === a.qtext) && JSON.stringify(v[key]) === JSON.stringify(list));
      if (same) ra = same.a;
    }
    return { list, ra };
  }
  let parentOK = false; // 只在這次停留家長區時有效，離開就要重新答題
  async function viewParent() {
    if (!parentOK) {
      const a = 6 + Math.floor(Math.random() * 4), b = 6 + Math.floor(Math.random() * 4);
      app.innerHTML = `<div class="crumb"><a href="#/">← 回首頁</a></div>
        <div class="card gate"><h2>家長區</h2>
        <p>這裡可以看${esc(SITE.kid)}各單元的正確率、每次作答紀錄和手寫算式，也可以改判對錯。為了不讓小朋友誤闖，請先回答：</p>
        <p class="gq">${a} × ${b} = <span id="gate" class="gshow">&nbsp;</span></p>
        <div class="keys">${[1, 2, 3, 4, 5, 6, 7, 8, 9].map(n => `<button>${n}</button>`).join('')}<button data-k="del">⌫</button><button>0</button><button data-k="ok">✔</button></div></div>`;
      let buf = '';
      const show = () => { $('#gate').innerHTML = buf || '&nbsp;'; };
      const go = () => { if (+buf === a * b) { document.removeEventListener('keydown', kd); parentOK = true; viewParent(); } else { toast('答案不對喔'); buf = ''; show(); } };
      const press = k => { if (k === 'ok') return go(); if (k === 'del') buf = buf.slice(0, -1); else if (buf.length < 3) buf += k; show(); };
      $$('.gate .keys button').forEach(btn => btn.onclick = () => press(btn.dataset.k || btn.textContent));
      const kd = e => { if (!$('#gate')) return document.removeEventListener('keydown', kd); if (/^\d$/.test(e.key)) press(e.key); else if (e.key === 'Backspace') press('del'); else if (e.key === 'Enter') press('ok'); };
      document.addEventListener('keydown', kd);
      return;
    }
    const allQ = {};
    for (const g of allGrades().filter(g => g.ready)) {
      try { const bk = await loadBank(g); bk.units.forEach(u => u.questions.forEach(q => allQ[q.id] = { q, u, g })); } catch (e) { }
    }
    const atts = Store.data.attempts.slice().sort((x, y) => y.ts - x.ts);
    const pendingN = atts.filter(a => a.pending).length;
    // 各單元統計
    const stat = {};
    // 單元改名或搬家（例如對齊課本）以後，舊紀錄照題號算到題目現在所在的單元
    const unitOf = a => (allQ[a.qid] && allQ[a.qid].g.id === a.grade) ? allQ[a.qid].u.id : a.unit;
    atts.forEach(a => { if (a.pending) return; const k = a.grade + '/' + unitOf(a); stat[k] = stat[k] || { n: 0, ok: 0 }; stat[k].n++; if (a.correct) stat[k].ok++; });
    if (!pSubj) pSubj = curSubj();
    const gOK = g => (pSubj === 'all' || subjOf(g.id) === pSubj) && (pGrade === 'all' || g.id === pGrade);
    const gName = g => (subjOf(g.id) === 'chinese' ? '國語' : '數學') + g.name;
    const readyG = allGrades().filter(g => g.ready);
    const subjGrades = readyG.filter(g => pSubj === 'all' || subjOf(g.id) === pSubj);
    if (pGrade !== 'all' && !subjGrades.some(g => g.id === pGrade)) pGrade = 'all';
    let table = '';
    const LQ = Store.latestByQ();
    for (const g of readyG.filter(gOK)) {
      const bk = banks[g.id]; if (!bk) continue;
      const RS = roundStats(g.id, bk);
      let tSeen = 0, tAll = 0, tR = 0, tN = 0, tOk = 0;
      const rows = bk.units.filter(u => !u.hidden || stat[g.id + '/' + u.id]).map(u => {
        const s = stat[g.id + '/' + u.id] || { n: 0, ok: 0 }, seen = u.questions.filter(q => LQ[q.id]).length, r = RS[u.id];
        tSeen += seen; tAll += u.questions.length; tR += r ? r.count : 0; tN += s.n; tOk += s.ok;
        return `<tr class="${s.n ? '' : 'none'}"><td>${esc(u.title)}</td><td>${seen}/${u.questions.length}</td><td>${r ? r.count : 0}</td><td>${s.n}</td><td>${s.n ? Math.round(s.ok / s.n * 100) + '%' : '-'}</td><td>${s.n ? `<button class="btn mini del" data-unit="${g.id}/${u.id}" title="清除這個單元的紀錄">🗑</button>` : ''}</td></tr>`;
      }).join('');
      const ex = (bk.exams || []).map(e => { const r = RS[e.id]; return r ? `${esc(e.title)} ${r.count} 次` : ''; }).filter(Boolean).join('、');
      table += `<details class="gstat" open><summary><b>${gName(g)}</b><span>寫過 ${tSeen}/${tAll} 題・練完 ${tR} 回・作答 ${tN} 次${tN ? `・正確率 ${Math.round(tOk / tN * 100)}%` : ''}</span></summary>
        <table class="stat"><tr><th>單元</th><th>寫過/題庫</th><th>練完</th><th>作答</th><th>正確率</th><th></th></tr>${rows}</table>
        ${ex ? `<p class="exline">複習、模擬考：${ex}</p>` : ''}</details>`;
    }
    const chip = (attr, v, t, on) => `<button class="btn mini ${on ? 'primary' : ''}" data-${attr}="${v}">${t}</button>`;
    const pfilter = `<div class="pfilter">
        <div>${chip('ps', 'all', '全部科目', pSubj === 'all')}${SUBJECTS.map(x => chip('ps', x.id, x.icon + ' ' + x.name, pSubj === x.id)).join('')}</div>
        <div>${chip('pg', 'all', '全部冊', pGrade === 'all')}${subjGrades.map(g => chip('pg', g.id, pSubj === 'all' ? gName(g) : g.name, pGrade === g.id)).join('')}</div></div>`;
    const inF = a => { const g = findGrade(a.grade); return !g || gOK(g); };
    const fAtts = atts.filter(inF), fPend = fAtts.filter(a => a.pending).length;
    const shown = fAtts.filter(a => parentFilter === 'all' || (parentFilter === 'wrong' && !a.correct) || (parentFilter === 'pending' && a.pending)).slice(0, 150);
    const fmt = ts => { const d = new Date(ts); return `${d.getMonth() + 1}/${d.getDate()} ${d.getHours()}:${String(d.getMinutes()).padStart(2, '0')}`; };
    app.innerHTML = `
      <div class="crumb"><a href="#/">← 回首頁</a></div>
      <h1>👨‍👩‍👧 家長區</h1>
      <div class="card">
        ${Store.localOnly ? `<p>紀錄位置：📱 這台裝置的瀏覽器（換裝置、換瀏覽器或清除瀏覽資料就會不見）</p>` : `<p>紀錄位置：${Store.online ? '🟢 NAS（所有裝置共用）' : '🟠 ' + esc(Store.reason)}　${Store.pendingCount() ? `這台還有 ${Store.pendingCount()} 筆待上傳` : ''}
        <button class="btn" id="resync">🔄 重新同步</button></p>`}
        <p><button class="btn mini" id="parentHelp">📖 家長區怎麼用？紀錄存在哪？</button></p>
        <p class="zyset">題目注音：${[['auto', '自動（一、二年級有）'], ['on', '一律顯示'], ['off', '一律不顯示']].map(([k, t]) => `<button class="btn mini ${zyMode() === k ? 'primary' : ''}" data-zy="${k}">${t}</button>`).join(' ')}</p>
        <p class="zyset">每回題數：${ROUNDS.map(k => `<button class="btn mini ${roundN() === k ? 'primary' : ''}" data-round="${k}">${k} 題</button>`).join(' ')}
          <br><small>單元練習、小複習、綜合測驗、錯題重練照這個題數；期中／期末模擬考和總複習題數固定，像真的考卷。這個設定${Store.localOnly ? '存在這台裝置' : '存在 NAS，所有裝置共用'}。</small></p>
        <p>共作答 ${atts.length} 次。手寫算式、畫圖、國語手寫字需要家長確認的有 <b>${pendingN}</b> 題（確認前不算進正確率）。</p>
        ${pfilter}
        ${table || '<p class="msg">這個範圍還沒有題庫</p>'}
        <p><small>「寫過/題庫」是寫過幾題／題庫有幾題，「練完」是練完幾回，「作答」是作答次數。題庫題數不含每題換數字的變化（每題約 16～20 組數字或句子）；學習加油讚只算它自己的題目。孩子的單元頁只看到星星和「練過幾次」，看不到這些數字。</small></p>
        <p><button class="btn danger del" data-all="1">🗑 清除全部作答紀錄</button></p>
      </div>
      <div class="filters">
        <button class="btn ${parentFilter === 'all' ? 'primary' : ''}" data-f="all">全部</button>
        <button class="btn ${parentFilter === 'wrong' ? 'primary' : ''}" data-f="wrong">答錯的</button>
        <button class="btn ${parentFilter === 'pending' ? 'primary' : ''}" data-f="pending">待確認（${fPend}）</button>
      </div>
      <div class="records">${shown.map(a => {
        const info = allQ[a.qid];
        const qtext = a.qtext ? rich(a.qtext) : info ? rich(info.q.q) : esc(a.qid);
        let given = esc(a.given);
        const ansHtml = [].concat(a.ans === undefined ? [] : a.ans).map(x => /^[\u3105-\u3129ˊˇˋ˙ ]+$/.test(x) ? rich(`{{zy:${x}}}`) : esc(x)).join('、');
        const past = a.type === 'choice' || a.type === 'order' ? pastItems(a, info) : null;
        let optsHtml = '';
        if (a.type === 'choice') {
          const g = typeof a.given === 'number' || /^\d+$/.test(a.given) ? +a.given : -1;
          if (past) {
            const ra = past.ra !== undefined ? past.ra : a.correct ? g : -1;
            if (past.list[g] !== undefined) given = `(${g + 1}) ${rich(past.list[g])}`;
            optsHtml = `<div class="ropts">${past.list.map((o, i) => `<span class="ropt${i === ra ? ' right' : i === g ? ' wrong' : ''}"><i>(${i + 1})</i>${rich(o)}${i === ra ? '<em>✔ 正確</em>' : ''}${i === g ? `<em>${i === ra ? '' : '✘ '}${esc(SITE.kid)}選的</em>` : ''}</span>`).join('')}</div>`;
          } else {
            if (g >= 0) given = `第 ${g + 1} 個選項`;
            optsHtml = '<div class="rnote">這筆舊紀錄沒有存當時的選項</div>';
          }
        }
        if (a.type === 'order') {
          if (a.given !== NONE) given = String(a.given).split(' → ').map(x => rich(x)).join(' → ');
          if (past) optsHtml = `<div class="ropts">${past.list.map(o => `<span class="ropt">${rich(o)}</span>`).join('')}</div>${!a.correct && past.ra ? `<div class="rnote">正確順序：${past.ra.map(i => rich(past.list[i])).join(' → ')}</div>` : ''}`;
        }
        if (a.type === 'match' && a.left && a.right) {
          const lk = String(a.given || '').split(',');
          given = '<span class="mpairs">' + a.left.map((l, i) => `<span class="mpair">${rich(l)} → ${lk[i] !== '' && a.right[+lk[i]] !== undefined ? rich(a.right[+lk[i]]) : '？'} ${lk[i] !== '' && +lk[i] === i ? '✔' : `✘（正確：${rich(a.right[i])}）`}</span>`).join('') + '</span>';
        }
        return `<div class="rec ${a.correct ? 'ok' : 'no'}">
          <div class="rmeta">${fmt(a.ts)}・${esc(a.device || '')}・${info ? esc(info.u.title) : ''}・${TYPE_NAME[a.type] || ''}</div>
          <div class="rq">${qtext}</div>
          ${optsHtml}
          <div class="rg">${esc(SITE.kid)}的答案：<b>${given}</b> ${a.type === 'hand' ? `${a.pending ? '' : a.correct ? '⭕' : '❌'}<br>參考答案：${ansHtml}` : `${a.correct ? '⭕' : '❌'}${!a.correct && a.ans !== undefined && a.type !== 'tf' ? `（正確答案：${ansHtml}）` : ''}`}
            ${a.formula !== undefined ? `<br>電腦讀到的算式：<b>${esc(a.formula || (a.skip && !a.img ? NONE : '（讀不出來）'))}</b> ${a.fok === true ? '✔' : '⚠️'}` : ''}
            ${a.type === 'draw' ? `<br>電腦數到的 ○：<b>${esc(a.dcount)} 個</b>${a.dcross ? `，劃掉 ${esc(a.dcross)} 個` : ''}` : ''}
            ${a.type === 'ring' ? `<br>電腦看到的圈：<b>${esc(a.rings)}</b>（每圈圈住幾個）` : ''}
            ${a.skip ? '<span class="tag warn">沒寫完就送出</span>' : ''}${a.pending ? '<span class="tag warn">待確認</span>' : ''}${a.reviewed ? '<span class="tag">家長已改判</span>' : ''}</div>
          ${a.img && !a.img.startsWith('data:') ? `<img class="rimg" src="${esc(a.img)}" loading="lazy" alt="手寫">` : a.img ? `<img class="rimg" src="${a.img}" alt="手寫">` : ''}
          ${a.img2 && !a.img2.startsWith('data:') ? `<img class="rimg" src="${esc(a.img2)}" loading="lazy" alt="畫的圖">` : a.img2 ? `<img class="rimg" src="${a.img2}" alt="畫的圖">` : ''}
          ${['write', 'fill', 'draw', 'ring', 'hand'].includes(a.type) ? `<div class="rbtns"><button class="btn" data-aid="${esc(a.aid)}" data-c="1">判為對 ⭕</button><button class="btn" data-aid="${esc(a.aid)}" data-c="0">判為錯 ❌</button></div>` : ''}
          <div class="rbtns"><button class="btn mini del" data-one="${esc(a.aid)}">🗑 刪除這筆</button></div>
        </div>`;
      }).join('') || '<p class="msg">還沒有紀錄</p>'}</div>`;
    $('#parentHelp').onclick = () => Help.open('parent');
    $$('[data-zy]').forEach(b => b.onclick = () => { try { localStorage.setItem(ZY_KEY, b.dataset.zy); } catch (e) { } toast('已設定，這台裝置之後都會照這個設定'); viewParent(); });
    $$('[data-round]').forEach(b => b.onclick = async () => { const ok = await Store.setSetting('round', +b.dataset.round); toast(ok ? `每回 ${b.dataset.round} 題` : `每回 ${b.dataset.round} 題（還沒連上 NAS，連上後會同步）`); viewParent(); });
    if ($('#resync')) $('#resync').onclick = async () => { await Store.sync(); viewParent(); };
    $$('[data-ps]').forEach(b => b.onclick = () => { pSubj = b.dataset.ps; pGrade = 'all'; viewParent(); });
    $$('[data-pg]').forEach(b => b.onclick = () => { pGrade = b.dataset.pg; viewParent(); });
    $$('.filters .btn').forEach(b => b.onclick = () => { parentFilter = b.dataset.f; viewParent(); });
    $$('.rbtns .btn[data-aid]').forEach(b => b.onclick = async () => { await Store.review(b.dataset.aid, b.dataset.c === '1'); viewParent(); });
    // 刪除：按第一次變成「確定刪除？」，3 秒內再按一次才真的刪
    $$('.del').forEach(b => b.onclick = async () => {
      if (!b.dataset.sure) {
        b.dataset.sure = 1; b.dataset.label = b.textContent; b.textContent = '確定刪除？再按一次'; b.classList.add('confirm');
        setTimeout(() => { if (b.isConnected && b.dataset.sure) { delete b.dataset.sure; b.textContent = b.dataset.label; b.classList.remove('confirm'); } }, 3000);
        return;
      }
      let aids;
      if (b.dataset.all) aids = Store.data.attempts.map(a => a.aid);
      else if (b.dataset.unit) { const [g, u] = b.dataset.unit.split('/'); aids = Store.data.attempts.filter(a => a.grade === g && unitOf(a) === u).map(a => a.aid); }
      else aids = [b.dataset.one];
      const ok = await Store.remove(aids);
      toast(ok ? `已刪除 ${aids.length} 筆` : '這台裝置已刪除，但沒連上 NAS，NAS 上的紀錄還在');
      viewParent();
    });
  }

  /* ---------------- 路由 ---------------- */
  function route() {
    if (session && session.ctrl && session.ctrl.destroy) { session.ctrl.destroy(); session.ctrl = null; }
    if (!pad.classList.contains('hidden')) closePad();
    const h = location.hash.replace(/^#\/?/, '').split('/');
    if (h[0] !== 'parent') parentOK = false;
    R.zy.on = false;
    window.scrollTo(0, 0);
    if (h[0] === 'g') return viewGrade(h[1]);
    if (h[0] === 'play') return viewPlay(h[1], h[2], h[3] || 'new', h[4] ? decodeURIComponent(h[4]) : undefined);
    if (h[0] === 'q') return viewOne(h[1], h[2]);
    if (h[0] === 'train') return viewTrain();
    if (h[0] === 'parent') return viewParent();
    viewHome();
  }
  window.addEventListener('hashchange', route);

  (async function start() {
    renderNet();
    app.innerHTML = '<p class="loading">連線中…</p>';
    await Store.init();
    renderNet();
    route();
  })();
})();
