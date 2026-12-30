/* 使用說明視窗：按右上角「❓ 說明」或首頁「📖 使用說明」打開。
   會依照目前的存放方式（分享版存在這台裝置／家用版存在 NAS）顯示不同的「紀錄存在哪裡」。 */
(function () {
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const S = () => window.SITE || {};
  const kid = () => esc(S().kid || '孩子');
  const isLocal = () => !window.Store || window.Store.localOnly;

  /* 小插圖：用網頁元件畫出「長得跟畫面上一樣」的縮小版 */
  const shot = (inner, cap) => `<figure class="hp-shot"><div class="hp-screen">${inner}</div>${cap ? `<figcaption>${cap}</figcaption>` : ''}</figure>`;
  const step = (n, title, body) => `<div class="hp-step"><span class="hp-n">${n}</span><div><b>${title}</b>${body ? `<div class="hp-sub">${body}</div>` : ''}</div></div>`;

  function tabStart() {
    return `
      <h3>開始練習</h3>
      <div class="hp-big">✏️ <b>第一次使用，請先「教電腦認識我的字」！</b>每個孩子寫字的樣子都不一樣，先讓電腦看過孩子的筆跡，手寫答案和算式才會認得準，不會明明寫對卻被判錯。</div>
      ${step(1, '先教電腦認字（約 5 分鐘）', '首頁點「✏️ 教電腦認識我的字」。0～9、＋、－、×、÷、＝ 每個字寫 3 次，寫好一個按「💾 記住」。寫滿 3 次的字外框會變綠色，全部變綠就完成了。')}
      ${shot(`<div class="hp-tchars">${'0123456789+-×÷='.split('').map((c, i) => `<span class="${i < 4 ? 'done' : i === 4 ? 'cur' : ''}">${c}<small>${i < 4 ? 3 : i === 4 ? 1 : 0}</small></span>`).join('')}</div>
        <div class="hp-padmini"><div class="hp-row" style="margin:0 0 6px">請寫：<b style="font-size:24px">4</b></div><div class="hp-canvas">4</div><div class="hp-row"><span class="hp-btn">🧽 擦掉</span><span class="hp-btn pri">💾 記住</span></div></div>`, '下面還有「試試看」可以隨便寫，看電腦認不認得。之後孩子作答時改用按鍵修正，電腦也會自動再學')}
      ${step(2, '選科目和一冊', '首頁上面先選「🧮 數學」或「📖 國語」，再點「一上」或「一下」。灰色、寫著「準備中」的還沒有題目。')}
      ${shot(`<div class="hp-grades"><span class="hp-grade on"><b>一上</b><small>一年級上學期</small></span><span class="hp-grade on"><b>一下</b><small>一年級下學期</small></span><span class="hp-grade"><i>準備中</i><b>二上</b><small>二年級上學期</small></span></div>`)}
      ${step(3, '選單元', '單元頁分成三區：「📘 單元練習」照課本順序（數學翰林、國語南一），小節按鈕（例如「1-1 1～5的數」）可以只練那一節；「🔁 複習」有每 2～3 個單元一組的小複習、學習加油讚、總複習和綜合測驗；「📝 模擬考」是期中、期末考，像真的考試一樣寫完才看分數。每個單元按「開始練習」會先出沒做過的題目，單元、複習和模擬考只要範圍裡有答錯的題目，都會多一個「錯題重練」。')}
      ${shot(`<div class="hp-unit"><span class="hp-unum">3</span><div class="hp-uinfo"><b>比長短</b><small><span class="hp-tagp">⏸ 還沒寫完 4/10</span>　⭐⭐☆ 練過 3 次・<em>待加強 3 題</em></small></div><div class="hp-ubtns"><span class="hp-btn pri">繼續寫</span><span class="hp-btn">錯題重練</span></div></div>`, '練完一回會顯示星星（最近一回答對 6 成 1 顆、8 成 2 顆、全對 3 顆）和練過幾次')}
      ${step(4, '寫到一半也沒關係', '中途離開會自動存起來（所有裝置共用）。單元頁最上面會提醒「上次『…』還沒寫完」，點進去可以選「繼續寫」或「重新開始」。')}
      ${step(5, '作答', '題型有是非、選擇、填空、連連看、排順序、手寫算式，還有畫圖題：「先畫○再列式」（一個 ○ 畫一筆，用滑鼠點一下也能蓋一個 ○；要劃掉的用一條線劃過去）和「十個一圈」（把 10 個圈成一圈）。填空格點一下，就會跳出寫字板。沒寫完也可以送出，但是只要有沒寫的地方，那一題就算錯，所以送出前要自己檢查。每一回的題數（10、15 或 20 題）由家長在家長區設定，會照單元設定的比例出各種題型。')}
      ${shot(`<div class="hp-q">小朋友排隊，${esc(S().qname || '小芸')}前面有 3 個人，${esc(S().qname || '小芸')}排第 <span class="hp-blank">?</span> 個。</div>
        <div class="hp-padmini"><div class="hp-canvas">4</div><div class="hp-row"><span class="hp-btn">↩️ 擦一筆</span><span class="hp-btn">🔢 用按的</span><span class="hp-btn pri">✔ 好了</span></div></div>`, '在白色區域用手指寫，寫不好可以改「🔢 用按的」')}
      ${step(6, '應用題要寫算式', '例如「5 + 3 = 8」。電腦看得懂就自動批改；看不太清楚的會標成「待確認」，請家長到家長區看一下。')}
      ${step(7, '國語的手寫題', '看注音寫國字、看國字寫注音、造詞、照樣造句，點一下格子會跳出大格子，在大格子裡寫好按「寫好了」。造句和短語一次寫一個字，寫好按「下一格」，點上面的小格子可以回去改。電腦不批改國字和注音，會把筆跡存下來，標成「待確認」，請家長到家長區看圖判對錯。改錯字題先點錯字圈起來（電腦會判圈得對不對），再手寫正確的字。選擇、是非、連連看、排句子會自動批改。')}`;
  }

  function tabParent() {
    return `
      <h3>家長區可以做什麼？</h3>
      <ul class="hp-list">
        <li>📊 看每個單元的<b>作答次數、正確率、練完幾回、題庫寫過幾題</b></li>
        <li>⚙️ 設定<b>每回題數</b>（10／15／20 題）</li>
        <li>📝 看每一次作答：題目、${kid()}的答案、對錯和<b>手寫算式</b></li>
        <li>✅ 電腦判斷不了的算式，由家長<b>改判對錯</b></li>
        <li>🗑 刪除練習紀錄（例如家長自己試玩的）</li>
      </ul>

      ${step(1, '進入家長區：先回答一題乘法', '首頁點「👨‍👩‍👧 家長區」，用數字鍵回答乘法題（小一還不會，避免小朋友誤闖）。離開家長區後，下次進來要再答一次。')}
      ${shot(`<div class="hp-gate"><b>家長區</b><div class="hp-gq">7 × 9 = <span class="hp-gshow">63</span></div><div class="hp-keys">${[1, 2, 3, 4, 5, 6, 7, 8, 9, '⌫', 0, '✔'].map(k => `<span>${k}</span>`).join('')}</div></div>`)}

      ${step(2, '看各單元正確率', '表格列出每個單元題庫寫過幾題、練完幾回、做了幾次、答對幾成。上面可以設定每回題數（單元練習、小複習用；模擬考和總複習題數固定）。正確率偏低的單元，可以讓孩子到那個單元按「錯題重練」。')}
      ${shot(`<table class="hp-table"><tr><th>單元</th><th>次數</th><th>正確率</th><th></th></tr>
        <tr><td>數到 10</td><td>24</td><td>92%</td><td><span class="hp-btn mini">清除</span></td></tr>
        <tr><td>比長短</td><td>15</td><td class="hp-low">60%</td><td><span class="hp-btn mini">清除</span></td></tr>
        <tr><td>加法</td><td>0</td><td>-</td><td></td></tr></table>`)}

      ${step(3, '用篩選找重點', '「答錯的」只列出錯題，選擇題會列出當時的每個選項，標出孩子選的和正確的；「待確認」是電腦看不懂的手寫算式、答案對但電腦數出來的 ○ 和圈圈不對的畫圖題，還有國語手寫的國字、注音和句子（會附參考答案），需要你看圖判斷。確認前不算進正確率。')}
      ${shot(`<div class="hp-row"><span class="hp-btn">全部</span><span class="hp-btn">答錯的</span><span class="hp-btn pri">算式待確認（2）</span></div>`)}

      ${step(4, '改判對錯', '每一筆紀錄會顯示電腦讀到的算式。如果其實寫對了，按「判為對 ⭕」；寫錯了就按「判為錯 ❌」。')}
      ${shot(`<div class="hp-rec"><small>12/2 19:30・iPad・加法・手寫算式</small><div>姊姊有 5 張貼紙，又拿到 3 張，現在有幾張？</div>
        <div>${kid()}的答案：<b>8</b> ⭕<br>電腦讀到的算式：<b>5+3=8</b> ⚠️ <span class="hp-tag">待確認</span></div>
        <div class="hp-hand">5+3=8</div>
        <div class="hp-row"><span class="hp-btn">判為對 ⭕</span><span class="hp-btn">判為錯 ❌</span></div></div>`)}

      ${step(5, '刪除紀錄要按兩次', '按「🗑」後按鈕會變紅色「確定刪除？再按一次」，3 秒內再按一次才會真的刪掉，不怕誤觸。')}
      ${shot(`<div class="hp-row"><span class="hp-btn">🗑 刪除這筆</span><span class="hp-arrow">→</span><span class="hp-btn red">確定刪除？再按一次</span></div>`)}
      <div class="hp-warn">⚠️ ${isLocal() ? '刪掉的紀錄沒有辦法救回來。' : '刪掉的紀錄會從 NAS 一起刪除，沒有辦法救回來。'}</div>`;
  }

  function tabStorageLocal() {
    return `
      <h3>紀錄存在哪裡？</h3>
      <div class="hp-big">📱 存在<b>「這台裝置」的「這個瀏覽器」</b>裡，<b>不會上傳</b>到任何地方。老師和其他人都看不到你家孩子的紀錄。</div>
      <div class="hp-diagram">
        <div class="hp-cloud">🌐 網站<small>只提供題目</small></div>
        <div class="hp-down">⬇ 題目 ⬇　　　　⬇ 題目 ⬇</div>
        <div class="hp-devs">
          <div class="hp-dev">📱 iPad・Safari<span class="hp-box">📦 紀錄 A</span></div>
          <div class="hp-x">✕<small>不互通</small></div>
          <div class="hp-dev">💻 筆電・Chrome<span class="hp-box">📦 紀錄 B</span></div>
        </div>
        <div class="hp-up">紀錄 ✕ 不會傳回網站</div>
      </div>
      <h3>所以要注意</h3>
      <ul class="hp-list">
        <li>🔀 <b>換裝置、換瀏覽器，紀錄就不一樣。</b>家長區只看得到「這台、這個瀏覽器」的紀錄。建議孩子固定用同一台平板練習。</li>
        <li>🕶 <b>不要用無痕模式</b>（私密瀏覽），關掉視窗紀錄就沒了。</li>
        <li>🧹 <b>清除瀏覽資料／網站資料</b>、或刪掉瀏覽器 App，紀錄會一起被清掉。</li>
        <li>🍎 <b>iPad、iPhone 的 Safari</b>：如果<b>超過 7 天沒打開</b>這個網站，系統可能自動清掉紀錄。把網站<b>加到主畫面</b>，從主畫面圖示打開，就不會被清（作法在「小技巧」）。</li>
        <li>💾 手機空間太滿時，手寫算式的圖片可能存不下，但對錯紀錄還是會保留。</li>
      </ul>
      <div class="hp-tip">右上角顯示 <span class="hp-pill">📱 紀錄存在這台</span> 就是這個模式，是正常的，不是壞掉。</div>`;
  }

  function tabStorageNas() {
    return `
      <h3>紀錄存在哪裡？</h3>
      <div class="hp-big">🏠 存在家裡的 <b>NAS</b>（records 資料夾），iPad、Android 平板、筆電<b>共用同一份紀錄</b>。</div>
      <div class="hp-diagram">
        <div class="hp-cloud nas">🗄 家裡的 NAS<small>records/${esc(S().profile || 'kid')}.json＋手寫圖片</small></div>
        <div class="hp-down">⇅　　　　⇅　　　　⇅</div>
        <div class="hp-devs three">
          <div class="hp-dev">📱 iPad</div><div class="hp-dev">📱 Android</div><div class="hp-dev">💻 筆電</div>
        </div>
      </div>
      <h3>右上角的燈號</h3>
      <ul class="hp-list">
        <li><span class="hp-pill">🟢 已連上 NAS</span> 每一題都直接存到 NAS，換哪台裝置都看得到。</li>
        <li><span class="hp-pill">🟠 暫存在這台（3 筆待上傳）</span> 沒連上 NAS（例如沒開 Tailscale、在外面沒網路）。紀錄先存在這台，<b>下次連上會自動補傳</b>，不會不見。點一下燈號可以馬上重試。</li>
      </ul>
      <ul class="hp-list">
        <li>💾 要備份：把 NAS 上的 <b>records</b> 資料夾整個複製一份。</li>
        <li>🔄 更新網站時，除了 records 資料夾以外全部覆蓋，紀錄就會保留。</li>
        <li>🕶 暫存還沒補傳前，不要清除瀏覽資料或用無痕模式，不然暫存的那幾筆會不見。</li>
      </ul>`;
  }

  function tabTips() {
    return `
      <h3>加到主畫面，像 App 一樣打開</h3>
      <div class="hp-two">
        <div class="card hp-card"><b>🍎 iPad／iPhone（Safari）</b>
          ${step(1, '點網址列旁的分享按鈕 <span class="hp-ic">⬆︎</span>')}
          ${step(2, '往下滑，點「加入主畫面」')}
          ${step(3, '按右上角「新增」')}</div>
        <div class="card hp-card"><b>🤖 Android（Chrome）</b>
          ${step(1, '點右上角 <span class="hp-ic">⋮</span>')}
          ${step(2, '點「加到主畫面」或「安裝應用程式」')}
          ${step(3, '按「新增」')}</div>
      </div>
      ${isLocal() ? '<div class="hp-tip">🍎 iPad 從主畫面圖示打開，紀錄不會因為 7 天沒用被 Safari 清掉。之後請都從這個圖示進來，紀錄才會在同一個地方。</div>' : ''}
      <h3>其他小技巧</h3>
      <ul class="hp-list">
        <li>✏️ <b>教電腦認字</b>：0～9、＋、－、×、÷、＝ 每個寫 3 次。孩子作答時改用按鍵修正，電腦也會自動學起來。</li>
        <li>🔁 單元、小複習、總複習、綜合測驗、小考和模擬考都有「錯題重練」。寫完的成績頁按下去，只練剛剛那一回錯的；從單元頁按，會練那個範圍裡所有還沒練對的題目。練對了就會從錯題裡消失。</li>
        <li>🎲 每一題的數字、圖案、時鐘、連連看內容每次都會換一組，同一題可以一直重複練。</li>
        <li>ㄅ <b>注音</b>：一、二年級的題目會自動加上注音（國字右邊直排，和課本一樣）。到家長區可以改成「一律顯示」或「一律不顯示」，設定只對這台裝置有效。</li>
        <li>🏷 左上角名稱旁的藍色小字（例如 v1.0）是<b>版次</b>，網站更新後數字會變大。看到的版次比公告的舊，請重新整理頁面。</li>
      </ul>`;
  }

  const TABS = [
    ['start', '🚀 開始練習', tabStart],
    ['parent', '👨‍👩‍👧 家長區', tabParent],
    ['store', '📦 紀錄存哪裡', () => isLocal() ? tabStorageLocal() : tabStorageNas()],
    ['tips', '💡 小技巧', tabTips],
  ];

  let box;
  function open(tab) {
    if (!box) {
      box = document.createElement('div');
      box.className = 'hp-wrap';
      box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true');
      box.addEventListener('click', e => { if (e.target === box) close(); });
      document.body.appendChild(box);
      document.addEventListener('keydown', e => { if (e.key === 'Escape' && !box.classList.contains('hidden')) close(); });
    }
    box.classList.remove('hidden');
    document.body.classList.add('hp-lock');
    show(tab || 'start');
  }
  function show(tab) {
    const cur = TABS.find(t => t[0] === tab) || TABS[0];
    box.innerHTML = `<div class="hp-box">
      <div class="hp-head"><b>📖 使用說明</b><button class="btn ghost" data-close>✕</button></div>
      <div class="hp-tabs">${TABS.map(t => `<button class="${t[0] === cur[0] ? 'on' : ''}" data-tab="${t[0]}">${t[1]}</button>`).join('')}</div>
      <div class="hp-body">${cur[2]()}</div>
      <div class="hp-foot">${TABS.indexOf(cur) < TABS.length - 1 ? `<button class="btn primary" data-tab="${TABS[TABS.indexOf(cur) + 1][0]}">下一頁：${TABS[TABS.indexOf(cur) + 1][1]}</button>` : '<button class="btn primary" data-close>看完了</button>'}</div>
    </div>`;
    box.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => show(b.dataset.tab));
    box.querySelectorAll('[data-close]').forEach(b => b.onclick = close);
  }
  function close() { box.classList.add('hidden'); document.body.classList.remove('hp-lock'); }

  window.Help = { open, close };
})();
