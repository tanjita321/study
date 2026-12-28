# 題庫產生共用工具（2026-12-04 改版：每一題的數字都會隨機變動）
#
# 做法：
#   每一冊的產生程式寫成 build(b)，題目裡的數字、圖案、名字、時鐘、連連看內容都用 b.R（亂數）產生。
#   build_bank() 會用不同的亂數種子跑 K 次，同一個位置的題目（同一個題號）收集起來，
#   只把「每次不一樣的欄位」放進 variants，網頁練習時每次隨機挑一組。
#   所以：題號、題型、每單元題數、題型比例都不變，只有數字和內容會換。
#   每一次跑出來的題目都要通過 check_q() 的檢查（答案對得上、選項不重複、沒有負數、不超過單元範圍）。
#
# 題型比例 MIX：每 10 題各題型大約出幾題（js/app.js 抽題時照這個比例，題目不夠會自動用其他題型補）
#   match 連連看、draw 畫圖題（draw/ring）、tf 是非、choice 選擇（含排順序）、fill 填空、write 手寫算式
import json, random, re

# v1.25（2026-12-14）維軒反映選擇題太少：計算和認識數的單元，選擇題從每 10 題 2 題提高到 3 題
MIX_CALC = {'match': 1, 'draw': 1, 'tf': 1, 'choice': 3, 'fill': 2, 'write': 2}   # 加減計算
MIX_NUM = {'match': 1, 'draw': 1, 'tf': 2, 'choice': 3, 'fill': 3}                # 認識數
MIX_CONCEPT = {'match': 1, 'tf': 2, 'choice': 4, 'fill': 3}                       # 形狀、時鐘、長度、位置、統計
MIX_MEASURE = {'match': 1, 'tf': 2, 'choice': 3, 'fill': 3, 'write': 1}           # 長度加減、錢幣（有應用題）

K = 24  # 每題最多準備幾組不同的內容

PEOPLE = ['〈主角〉', '小明', '小美', '妹妹', '哥哥', '姊姊', '弟弟', '阿明', '小華', '安安']

# 能數的東西：(圖案, 量詞, 名稱)
THINGS = [('🌷', '朵', '花'), ('🍎', '顆', '蘋果'), ('⭐', '顆', '星星'), ('🐟', '條', '魚'),
          ('🍬', '顆', '糖果'), ('🐥', '隻', '小雞'), ('🎈', '個', '氣球'), ('🍓', '顆', '草莓')]

# 先畫○再列式。加法：(題目, 量詞, 名稱)
DRAW_ADD = [
    ('花瓶裡有 {a} 朵紅花和 {b} 朵黃花，一共有幾朵花？', '朵', '花'),
    ('籃子裡有 {a} 顆橘子，{n}又放進去 {b} 顆，現在籃子裡有幾顆？', '顆', '橘子'),
    ('公園裡有 {a} 隻小狗在玩，又跑來 {b} 隻，現在有幾隻小狗？', '隻', '小狗'),
    ('魚缸裡有 {a} 條金魚，{n}又買了 {b} 條放進去，現在魚缸裡有幾條金魚？', '條', '金魚'),
    ('樹上有 {a} 顆蘋果，地上有 {b} 顆蘋果，一共有幾顆蘋果？', '顆', '蘋果'),
    ('{n}有 {a} 張貼紙，{m}又送給{n} {b} 張，{n}現在有幾張貼紙？', '張', '貼紙'),
]
# 減法：(題目, 量詞, 名稱, 劃掉的是什麼)
DRAW_SUB = [
    ('盤子裡有 {a} 塊餅乾，{n}吃掉 {b} 塊，盤子裡還剩幾塊？', '塊', '餅乾', '吃掉的'),
    ('電線上有 {a} 隻小鳥，飛走了 {b} 隻，還剩幾隻？', '隻', '小鳥', '飛走的'),
    ('{n}有 {a} 枝鉛筆，送給{m} {b} 枝，{n}還剩幾枝？', '枝', '鉛筆', '送走的'),
    ('冰箱裡有 {a} 瓶牛奶，喝掉了 {b} 瓶，還剩幾瓶？', '瓶', '牛奶', '喝掉的'),
    ('{n}有 {a} 個氣球，破了 {b} 個，還剩幾個？', '個', '氣球', '破掉的'),
]

WK = '日一二三四五六'


def lab_time(h, m):
    return f'{h} 點' if m == 0 else f'{h} 點半'


class B:
    """跑一次 build() 用的工具。所有亂數都用 self.R。"""

    def __init__(self, prefix, R, people=PEOPLE):
        self.prefix, self.R, self.people = prefix, R, people
        self.units = []
        self.sec = None   # 目前新增題目屬於哪一個小節（見 reorg）

    # ---------- 基本 ----------
    def unit(self, uid, title, desc, lim=100):
        u = {'id': uid, 'title': title, 'desc': desc, 'questions': [], '_lim': lim}
        self.units.append(u)
        return u

    def add(self, u, **q):
        q['id'] = f"{self.prefix}-{u['id']}-{len(u['questions'])+1:02d}"
        if self.sec and 'sec' not in q: q['sec'] = self.sec
        u['questions'].append(q)

    def ri(self, lo, hi):
        return self.R.randint(lo, hi)

    def pick(self, xs):
        return self.R.choice(xs)

    def sample(self, xs, k):
        return self.R.sample(list(xs), k)

    def sh(self, xs):
        xs = list(xs); self.R.shuffle(xs); return xs

    def coin(self):
        return self.R.random() < 0.5

    def two(self):
        return self.R.sample(self.people, 2)

    def nm(self, s):
        n, m = self.two()
        return s.replace('{n}', n).replace('{m}', m)

    def distinct(self, gen, k, key=lambda x: x):
        """呼叫 gen() 直到拿到 k 個不重複的結果。"""
        out, seen = [], set()
        for _ in range(5000):
            x = gen(); kk = key(x)
            if kk in seen: continue
            seen.add(kk); out.append(x)
            if len(out) == k: return out
        raise RuntimeError('distinct: 找不到足夠的不同組合')

    def wrongs(self, correct, cands, k):
        """從候選中挑 k 個和正解不同、彼此不重複的錯誤選項。"""
        c = []
        for x in cands:
            if str(x) != str(correct) and str(x) not in [str(y) for y in c]: c.append(x)
        assert len(c) >= k, (correct, cands)
        return self.R.sample(c, k)

    def near(self, v, k, lo=0, hi=999, spread=(1, 2, 3)):
        """v 附近的 k 個不同數字（當干擾選項）。"""
        cands = sorted({v + s * d for d in spread for s in (1, -1) if lo <= v + s * d <= hi} - {v})
        return self.R.sample(cands, k)

    # ---------- 題型 ----------
    def fill(self, u, q, a, **kw):
        self.add(u, type='fill', q=q, a=list(a), **kw)

    def tf(self, u, q, a, **kw):
        self.add(u, type='tf', q=q, a=bool(a), **kw)

    def choice(self, u, q, correct, wrongs, **kw):
        opts = self.sh([correct] + list(wrongs))
        self.add(u, type='choice', q=q, opts=[str(o) for o in opts], a=opts.index(correct), **kw)

    def choice_fixed(self, u, q, opts, a, **kw):
        self.add(u, type='choice', q=q, opts=[str(o) for o in opts], a=a, **kw)

    def cmp(self, u, q, x, y):
        sym = '>' if x > y else '<' if x < y else '='
        self.add(u, type='choice', q=q, opts=['>', '<', '='], a=['>', '<', '='].index(sym), big=True)

    def order(self, u, q, keyed, desc=False):
        """keyed：[(排序用的值, 顯示文字)]；排順序題。"""
        items = self.sh(keyed)
        srt = sorted(items, key=lambda x: x[0], reverse=desc)
        self.add(u, type='order', q=q, items=[str(t) for _, t in items], a=[items.index(v) for v in srt])

    def order_nums(self, u, q, nums, desc=False):
        self.order(u, q, [(n, str(n)) for n in nums], desc)

    def match(self, u, q, pairs):
        self.add(u, type='match', q=q, left=[str(l) for l, _ in pairs], right=[str(r) for _, r in pairs], a=list(range(len(pairs))))

    # ---------- 應用題 ----------
    def story(self, text, a, b, c=None):
        s = text.replace('{a}', str(a)).replace('{b}', str(b))
        if c is not None: s = s.replace('{c}', str(c))
        return self.nm(s)

    def story_write(self, u, tpls, op, gen):
        """tpls：一個樣板 (題目, 單位, 標籤)，或樣板清單（每次隨機挑一個）。op 可以是 '+'、'-' 或 '?'（隨機）。"""
        op = self.pick('+-') if op == '?' else op
        text, unit_, tag = self.pick(tpls[op]) if isinstance(tpls, dict) else (self.pick(tpls) if isinstance(tpls, list) else tpls)
        a, b = gen(op)
        self.add(u, type='write', q=self.story(text, a, b) + '\n請寫算式和答案。', a=a + b if op == '+' else a - b, op=op, unit=unit_, tag=tag)

    def story_judge(self, u, tpls, op, gen):
        op = self.pick('+-') if op == '?' else op
        text, unit_, tag = self.pick(tpls[op]) if isinstance(tpls, dict) else (self.pick(tpls) if isinstance(tpls, list) else tpls)
        a, b = gen(op)
        self.add(u, type='choice', q=self.story(text, a, b) + '\n這一題要用什麼方法算？', opts=['加法 ＋', '減法 －'], a=0 if op == '+' else 1, tag=tag)

    def story_pick(self, u, tpls, op, gen):
        op = self.pick('+-') if op == '?' else op
        text, unit_, tag = self.pick(tpls[op]) if isinstance(tpls, dict) else (self.pick(tpls) if isinstance(tpls, list) else tpls)
        a, b = gen(op)
        if op == '+':
            right = f'{a} + {b} = {a + b}'
            wrong = f'{max(a, b)} - {min(a, b)} = {max(a, b) - min(a, b)}'
        else:
            right = f'{a} - {b} = {a - b}'
            wrong = f'{a} + {b} = {a + b}'
        opts = self.sh([right, wrong])
        self.add(u, type='choice', q=self.story(text, a, b) + '\n哪一個算式是對的？', opts=opts, a=opts.index(right), big=True, tag=tag)

    def chain(self, u, tpl, ops, gen3):
        a, b, c, x, y = gen3(ops)
        self.add(u, type='fill', q=self.story(tpl, a, b, c), a=[x, y], tag='連續情境')

    # ---------- 畫圖題 ----------
    def draw_count(self, u, lo, hi):
        n = self.ri(lo, hi)
        self.add(u, type='draw', q=f'在下面畫出 {n} 個 ○。', draw={'n': n, 'x': 0}, tag='畫○')

    def draw_more(self, u, lo, hi):
        k = self.ri(lo, hi); d = self.ri(1, 3)
        self.add(u, type='draw', q=f'先畫 {k} 個 ○，再多畫 {d} 個 ○。\n一共畫了幾個 ○？', draw={'n': k + d, 'x': 0}, a=k + d, tag='畫○')

    def draw_add(self, u, tpl, gen):
        text, un, noun = tpl
        a, b = gen('+')
        q = self.story(text, a, b)
        self.add(u, type='draw', q=q + f'\n先畫 ○（一{un}{noun}畫一個 ○），再寫算式和答案。', draw={'n': a + b, 'x': 0}, a=a + b,
                 op='+', unit=un, tag='先畫○再列式')

    def draw_sub(self, u, tpl, gen):
        text, un, noun, gone = tpl
        a, b = gen('-')
        q = self.story(text, a, b)
        self.add(u, type='draw', q=q + f'\n先畫 ○（一{un}{noun}畫一個 ○），再用 ／ 把{gone}劃掉，最後寫算式和答案。', draw={'n': a, 'x': b}, a=a - b,
                 op='-', unit=un, tag='先畫○再列式')

    def ring(self, u, lo, hi, things=None):
        e, un, noun = self.pick(things or THINGS)
        n = self.ri(lo, hi)
        while n % 10 == 0: n = self.ri(lo, hi)
        self.add(u, type='ring', q=f'一共有幾{un}{noun}？\n先把 10 {un}{noun}圈成一圈，再數數看。', ring={'e': e, 'n': n},
                 ask=f'有 {{}} 個十和 {{}} 個一，一共有 {{}} {un}{noun}。', a=[n // 10, n % 10, n], tag='十個一圈')


# ---------- 照課本單元重新排列（2026-12-05 對齊翰林版）----------
def _nums(spec):
    out = []
    for part in str(spec).replace(' ', '').split(','):
        if not part: continue
        if '-' in part:
            a, c = part.split('-'); out += list(range(int(a), int(c) + 1))
        else: out.append(int(part))
    return out


def reorg(b, plan, spec):
    """把題目搬到課本的單元和小節，題號（id）不變，舊紀錄還是對得上同一題。
    plan：課本單元清單（顯示順序），每個 {id, num, title, desc, lim, secs:[(小節代號, 小節名稱)], mix?, pool?, poolSec?, hidden?}
    spec：{舊單元id: {小節代號: '1-3,5'}}，寫舊題目屬於哪一個小節；新題目用 b.sec 標小節。
    小節代號 'X' 代表不在課本範圍的舊題，放進 hidden 單元（練習時不出，家長區舊紀錄還看得到）。"""
    where = {}
    for p in plan:
        for sid, _ in p['secs']: where[sid] = p['id']
    old = {u['id']: u for u in b.units}
    tag = {}
    for uid, m in spec.items():
        for sid, rng in m.items():
            for n in _nums(rng):
                qid = f"{b.prefix}-{uid}-{n:02d}"
                assert qid not in tag, ('小節重複', qid)
                tag[qid] = sid
    new = []
    for p in plan:
        nu = {k: v for k, v in p.items() if k not in ('secs', 'lim')}
        nu['secs'] = [[sid, nm] for sid, nm in p['secs']]
        nu['_lim'] = p.get('lim', 100)
        nu['questions'] = []
        if 'mix' not in p and p['id'] in old and 'mix' in old[p['id']]: nu['mix'] = old[p['id']]['mix']
        new.append(nu)
    byid = {u['id']: u for u in new}
    for u in b.units:
        for q in u['questions']:
            sid = q.get('sec') or tag.get(q['id'])
            assert sid, ('題目沒有小節', q['id'], q['q'][:30])
            assert sid in where, ('小節不在課本單元', q['id'], sid)
            assert tag.get(q['id'], sid) == sid, ('小節重複', q['id'])
            q['sec'] = sid
            byid[where[sid]]['questions'].append(q)
    for qid in tag: assert any(q['id'] == qid for u in new for q in u['questions']), ('沒有這一題', qid)
    for u in new:
        order = [sid for sid, _ in u['secs']]
        u['questions'].sort(key=lambda q: order.index(q['sec']))   # 穩定排序：同小節照原來順序
        if u.get('hidden'):
            for q in u['questions']: q.pop('sec', None)
    b.units[:] = new


# ---------- 檢查每一題 ----------
def blanks(s):
    return re.sub(r'\{\{.*?\}\}', '', s, flags=re.S).count('{}')


def check_q(q, lim):
    t, qid = q['type'], q['id']
    s = q['q']
    assert not re.search(r'\{[a-z]\}', s), (qid, s)
    if t == 'fill':
        assert blanks(s) == len(q['a']) and q['a'], (qid, s, q['a'])
        assert all(isinstance(x, int) and 0 <= x <= lim for x in q['a']), (qid, s, q['a'])
    elif t == 'tf':
        assert isinstance(q['a'], bool), qid
    elif t == 'choice':
        o = q['opts']
        assert len(o) >= 2 and len(set(o)) == len(o) and 0 <= q['a'] < len(o), (qid, s, o)
    elif t == 'match':
        L, Rr = q['left'], q['right']
        assert len(L) == len(Rr) == len(q['a']) >= 3 and len(set(L)) == len(L) and len(set(Rr)) == len(Rr), (qid, L, Rr)
    elif t == 'order':
        it = q['items']
        assert len(set(it)) == len(it) and sorted(q['a']) == list(range(len(it))), (qid, it)
    elif t == 'write':
        assert isinstance(q['a'], int) and 0 <= q['a'] <= lim and q['op'] in '+-', (qid, s, q['a'])
    elif t == 'draw':
        d = q['draw']; assert 1 <= d['n'] <= 20 and 0 <= d['x'] < d['n'], qid
        if 'a' in q: assert q['a'] == d['n'] - d['x'], qid
    elif t == 'hand':   # 國語手寫：{{hz:注音}} 寫國字、{{hp:字}} 寫注音、{{hw:n}} 一排 n 格
        n = len(re.findall(r'\{\{h[zpw]:[^}]+\}\}', s))
        assert n == len(q['a']) >= 1 and all(isinstance(x, str) and x for x in q['a']), (qid, s, q['a'])
        taps = re.findall(r'\{\{tap:([^}]+)\}\}', s)   # 改錯字：先圈錯字再手寫
        assert len(taps) == len(q.get('tap', [])) == len(q.get('tapt', [])), (qid, s)
        for arg, i, c in zip(taps, q.get('tap', []), q.get('tapt', [])):
            assert arg[i] == c and c not in q['a'], (qid, s)
    elif t == 'circle':   # 國語圈圈看：{{sel:a/b}} 圈對的字、{{tap:句子}} 圈多餘的字
        gs = re.findall(r'\{\{(sel|tap):([^}]+)\}\}', s)
        assert len(gs) == len(q['a']) == len(q['at']) >= 1, (qid, s)
        for (k, arg), i, c in zip(gs, q['a'], q['at']):
            items = arg.split('/') if k == 'sel' else list(arg)
            assert 0 <= i < len(items) and items[i] == c and (k == 'tap' or len(set(items)) == len(items)), (qid, s)
    elif t == 'ring':
        r = q['ring']; assert q['a'] == [r['n'] // 10, r['n'] % 10, r['n']] and r['n'] <= 50, qid
    else:
        raise AssertionError(('unknown type', qid, t))
    # 算式文字不能出現負數或算出負數
    for txt in [s] + [str(x) for x in q.get('opts', []) + q.get('left', []) + q.get('right', []) + q.get('items', [])]:
        for m in re.finditer(r'(\d+) - (\d+)', re.sub(r'\{\{.*?\}\}', '', txt)):
            assert int(m.group(1)) >= int(m.group(2)), (qid, txt)


def build_bank(prefix, build, seed, k=K):
    """跑 k 次 build，同題號收集成 variants。回傳 units（可直接 json 輸出）。"""
    runs = []
    for p in range(k):
        b = B(prefix, random.Random(seed * 1000 + p))
        build(b)
        for u in b.units:
            for q in u['questions']: check_q(q, u.get('_lim', 100))
        runs.append(b.units)
    base = runs[0]
    out = []
    for ui, u in enumerate(base):
        nu = {k_: v for k_, v in u.items() if not k_.startswith('_') and k_ != 'questions'}
        nu['questions'] = []
        for qi, q in enumerate(u['questions']):
            qs = []
            for r in runs:
                assert len(r[ui]['questions']) == len(u['questions']), (u['id'], '題數不一樣')
                qq = r[ui]['questions'][qi]
                assert qq['id'] == q['id'] and qq['type'] == q['type'], (q['id'], '題型不一樣')
                qs.append(qq)
            keys = []
            for qq in qs:
                for k_ in qq:
                    if k_ not in keys: keys.append(k_)
            same = [k_ for k_ in keys if all(k_ in qq and json.dumps(qq[k_], ensure_ascii=False) == json.dumps(q[k_], ensure_ascii=False) for qq in qs)]
            vary = [k_ for k_ in keys if k_ not in same]
            nq = {k_: q[k_] for k_ in keys if k_ in q}
            if vary:
                vs, seen = [], set()
                for qq in qs:
                    v = {k_: qq[k_] for k_ in vary if k_ in qq}
                    key = json.dumps(v, ensure_ascii=False, sort_keys=True)
                    if key in seen: continue
                    seen.add(key); vs.append(v)
                if len(vs) > 1: nq['variants'] = vs
            nu['questions'].append(nq)
        out.append(nu)
    return out


def write_bank(path, gid, title, units, header):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(header)
        f.write(f'window.QBANK = window.QBANK || {{}};\nwindow.QBANK["{gid}"] = {{"title": {json.dumps(title, ensure_ascii=False)}, "units": [\n')
        for ui, u in enumerate(units):
            head = {k: v for k, v in u.items() if k != 'questions'}
            f.write(json.dumps(head, ensure_ascii=False)[:-1] + ', "questions": [\n')
            f.write(',\n'.join(json.dumps(q, ensure_ascii=False, separators=(',', ':')) for q in u['questions']))
            f.write('\n]}' + (',\n' if ui < len(units) - 1 else '\n'))
        f.write(']};\n')


def stats(units):
    n = sum(len(u['questions']) for u in units)
    nv = sum(1 for u in units for q in u['questions'] if 'variants' in q)
    avg = sum(len(q.get('variants', [1])) for u in units for q in u['questions']) / n
    for u in units:
        secs = {}
        for q in u['questions']: secs[q.get('sec', '')] = secs.get(q.get('sec', ''), 0) + 1
        print(' ', u.get('num', ''), u['id'], u['title'], len(u['questions']), '題', ' '.join(f'{k}:{v}' for k, v in secs.items()))
    print(f'{n} 題，其中 {nv} 題會變動，平均每題 {avg:.1f} 組')
