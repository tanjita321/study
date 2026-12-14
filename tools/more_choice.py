# 2026-12-14（v1.25）補大量選擇題：考卷的「(1)(2)(3)(4) 選一個」題型，每個單元都有。
# 維軒反映：一上第 8 單元幾乎沒出現選擇題，學校考卷有很多選擇題。
# 做法：每題的數字、圖案、名字都隨機；錯的選項依數字算出「小朋友常犯的錯」（例如十位個位寫反、忘了進位、20 個十）。
# make_g1a.py / make_g1b.py 在 reorg 之前呼叫 add_1a(b) / add_1b(b)。新題都加在各單元最後（題號順序不變）。
ZH = '零一二三四五六七八九十'
WK = '日一二三四五六'
FRUITS = ['🍎', '🍊', '🍓', '🍌', '🍇', '🍒', '🍪', '🎈', '⭐', '🐟', '🌷', '🍬']
ANIMALS = ['🐶', '🐱', '🐰', '🐻', '🐼', '🐸', '🐷', '🐥', '🐵', '🦁']
KIDS = ['小明', '小美', '哥哥', '妹妹', '姊姊', '弟弟', '小華', '安安']
SHAPE_NM = [('triangle', '三角形'), ('square', '正方形'), ('rect', '長方形'), ('circle', '圓形')]
SOLID_NM = [('ball', '球'), ('cyl', '圓柱'), ('cube', '正方體'), ('box', '長方體')]
SOLID_THINGS = {'ball': ['⚽ 足球', '🏀 籃球', '🍊 橘子', '🌍 地球儀'], 'cyl': ['🥫 罐頭', '🥁 鼓', '🧻 衛生紙捲'],
                'cube': ['🎲 骰子', '🧊 冰塊'], 'box': ['📦 紙箱', '🧃 鋁箔包', '📚 字典']}


def zh(n):   # 100 以內的國字
    if n == 100: return '一百'
    t, o = divmod(n, 10)
    return ((('' if t == 1 else ZH[t]) + '十') if t else '') + (ZH[o] if o else '') if n >= 10 else ZH[n]


def tally(n):   # 畫記：一個「正」是 5
    return '正' * (n // 5) + ['', '一', '丅', '下', '止'][n % 5]


def lab_time(h, m):
    return f'{h} 點' if m == 0 else f'{h} 點半'


def h12(h):   # 1～12 循環
    return (h - 1) % 12 + 1


class C:
    """選擇題小工具：c(u, 題目, 正解, 候選錯誤選項) 會挑 3 個不一樣的錯誤選項，變成 4 選 1。"""

    def __init__(self, b):
        self.b = b
        self.n = 0

    def c(self, u, q, ans, cands, k=3, **kw):
        b = self.b
        ans = str(ans)
        cc = []
        for x in cands:
            x = str(x)
            if x != ans and x not in cc: cc.append(x)
        k = min(k, len(cc))
        assert k >= 2, (q, ans, cands)
        ws = b.R.sample(cc, k)
        # 選項文字長（例如「2 個十和 4 個一」）就一行一個，平板上才不會擠成好幾行
        if 'col' not in kw and not any('{{' in x for x in ws + [ans]) and max(len(x.replace(' ', '')) for x in ws + [ans]) > 6:
            kw['col'] = True
        b.choice(u, q, ans, ws, **kw)
        self.n += 1

    def num(self, u, q, ans, cands, lo=0, hi=100, **kw):
        """數字答案：只留範圍內、不是負數的錯誤選項，不夠就用答案附近的數補。"""
        cc = [x for x in cands if isinstance(x, int) and lo <= x <= hi and x != ans]
        d = 1
        while len(set(cc)) < 3:
            for x in (ans + d, ans - d):
                if lo <= x <= hi and x != ans and x not in cc: cc.append(x)
            d += 1
        kw.setdefault('big', True)
        self.c(u, q, ans, cc, **kw)

    def fixed(self, u, q, opts, a, **kw):
        self.b.choice_fixed(u, q, opts, a, **kw)
        self.n += 1


# =====================================================================
# 一上
# =====================================================================
def add_1a(b):
    U = {x['id']: x for x in b.units}
    R = b.R
    ri, pick, sh, coin, sample = b.ri, b.pick, b.sh, b.coin, b.sample
    X = C(b)

    def tens_ones(t, o):
        return f'{t} 個十和 {o} 個一' if o else f'{t} 個十'

    def g10(op):
        if op == '+':
            a = ri(1, 8); return a, ri(1, 10 - a)
        a = ri(3, 10); return a, ri(1, a - 1)

    # ---------- 1 10以內的數 ----------
    u = U['u1']
    for sec, lo, hi in [('1-1', 1, 5), ('1-2', 6, 10)]:
        b.sec = sec
        n = ri(lo, hi); e = pick(FRUITS)
        X.num(u, f'數一數，有幾個？{{{{pics:{e}:{n}}}}}', n, [n - 1, n + 1, n + 2, n - 2], 0, 10)
        n = ri(lo, hi)
        X.num(u, f'「{ZH[n]}」要寫成哪一個數字？', n, [x for x in range(max(0, lo - 1), hi + 2) if x <= 10])
        n = ri(lo, hi); e = pick(FRUITS)
        ks = [n] + sample([x for x in range(max(1, lo - 1), min(10, hi + 1) + 1) if x != n], 3)
        ks = sh(ks)
        X.fixed(u, f'哪一組有 {n} 個？', [f'{{{{pics:{e}:{k}}}}}' for k in ks], ks.index(n))
    b.sec = '1-2'
    n = ri(6, 10)
    X.c(u, f'{n} 的國字怎麼寫？', ZH[n], [ZH[x] for x in (n - 1, n + 1, n - 2) if 0 < x <= 10] + [ZH[n - 5]])
    n = ri(3, 9); w = pick(['多', '少'])
    ans = n + 1 if w == '多' else n - 1
    X.num(u, f'比 {n} {w} 1 的數是哪一個？', ans, [n, n + 1, n - 1, n + 2, n - 2], 0, 10)
    b.sec = '1-3'
    for w, f in [('大', max), ('小', min)]:
        ns = sample(range(0, 11), 4)
        X.c(u, f'{"、".join(map(str, ns))}，哪一個數最{w}？', f(ns), ns, big=True)
    k = ri(3, 7); big_ = ri(k + 1, 10)
    rest = sample(range(0, k + 1), 3)
    X.c(u, f'下面哪一個數比 {k} 大？', big_, rest, big=True)
    n = ri(2, 9); dot = pick(['●', '⭐', '🔵'])
    X.c(u, f'哪一個數字和{{{{pics:{dot}:{n}}}}}一樣多？', n, [n - 1, n + 1, n + 2 if n < 9 else n - 2], big=True)

    # ---------- 2 比長短 ----------
    u = U['u2']
    COL = ['#f28b82', '#8ab4f8', '#81c995', '#fdd663']
    b.sec = '2-1'
    lens = sample(range(2, 10), 4)
    X.fixed(u, '哪一條最長？', [f'{{{{bar:{l}:{c}}}}}' for l, c in zip(lens, COL)], lens.index(max(lens)), col=True)
    X.c(u, '比長短的時候，哪一種做法是對的？', '把一端對齊，再看另一端',
        ['看哪一條的顏色比較深', '兩端都不用對齊，直接看', '看哪一條比較粗'])
    b.sec = '2-2'
    n1, n2, n3 = sample(KIDS, 3)
    X.c(u, f'{n1}比{n2}高，{n2}比{n3}高，誰最高？', n1, [n2, n3, '三個人一樣高'])
    n1, n2, n3 = sample(KIDS, 3)
    X.c(u, f'{n1}比{n2}矮，{n2}比{n3}矮，誰最矮？', n1, [n2, n3, '三個人一樣矮'])
    hs = sample(range(2, 9), 3)
    CN3 = list(zip(hs, sample(COL, 3)))
    w = pick(['高', '矮'])
    i = hs.index(max(hs) if w == '高' else min(hs))
    X.c(u, f'{{{{talls:{",".join(f"{h}:{c}" for h, c in CN3)}}}}}從左邊數來，第幾根最{w}？', f'第 {i + 1} 根', ['第 1 根', '第 2 根', '第 3 根', '一樣' + w])
    b.sec = '2-3'
    n = ri(3, 8)
    X.num(u, f'鉛筆大約有幾個迴紋針長？{{{{measure:{n}}}}}', n, [n - 1, n + 1, n + 2], 1, 10)
    things = sample(['鉛筆', '彩色筆', '橡皮擦', '尺', '剪刀'], 3); ls = sample(range(2, 10), 3)
    w = pick(['最長', '最短'])
    i = ls.index(max(ls) if w == '最長' else min(ls))
    X.c(u, '用一樣的迴紋針量：' + '，'.join(f'{t} {l} 個長' for t, l in zip(things, ls)) + f'。哪一個{w}？', things[i], things + ['一樣長'])
    x, y = sorted(sample(range(2, 10), 2), reverse=True); d = x - y
    X.num(u, f'紅色緞帶有 {x} 個迴紋針長，藍色緞帶有 {y} 個迴紋針長。紅色比藍色長幾個迴紋針？', d, [d + 1, d - 1, y, x], 1, 10)
    n = ri(4, 8)
    X.c(u, f'用大迴紋針量一枝鉛筆，是 {n} 個長。改用小迴紋針量同一枝鉛筆，會是幾個？', f'比 {n} 個多', [f'比 {n} 個少', f'一樣是 {n} 個', '量不出來'])

    # ---------- 3 順序與多少 ----------
    u = U['u3']
    b.sec = '3-1'
    a = ri(0, 5)
    X.num(u, f'從小排到大：{a}，{a + 1}，□，{a + 3}，{a + 4}\n□ 裡是哪一個數？', a + 2, [a + 5, a + 1, a + 3, a + 4], 0, 10)
    s = ri(6, 10)
    X.num(u, f'倒著數：{s}，{s - 1}，□，{s - 3}\n□ 裡是哪一個數？', s - 2, [s - 4, s + 1, s - 1, s - 3], 0, 10)
    n = ri(1, 9); w = pick(['前一個', '後一個'])
    ans = n - 1 if w == '前一個' else n + 1
    X.num(u, f'{n} 的{w}數是哪一個？', ans, [n + 1, n - 1, n, n + 2], 0, 10)
    b.sec = '3-2'
    row = sample(ANIMALS, 6); k = ri(1, 6); side = pick(['左', '右'])
    ans = row[k - 1] if side == '左' else row[6 - k]
    X.c(u, f'{{{{row:{",".join(row)}}}}}從{side}邊數來，第 {k} 隻是哪一隻？', ans, row)
    row = sample(ANIMALS, 6); k = ri(0, 5); side = pick(['左', '右'])
    pos = k + 1 if side == '左' else 6 - k
    X.c(u, f'{{{{row:{",".join(row)}}}}}{row[k]} 從{side}邊數來是第幾隻？', f'第 {pos} 隻', [f'第 {x} 隻' for x in (pos - 1, pos + 1, 7 - pos, pos + 2) if 1 <= x <= 6])
    p = ri(1, 7)
    X.c(u, f'排隊時，〈主角〉的前面有 {p} 個人，〈主角〉排第幾個？', f'第 {p + 1} 個', [f'第 {x} 個' for x in (p, p + 2, p - 1) if x >= 1] + [f'第 {p + 3} 個'])
    N = ri(5, 10); k = ri(2, N - 1)
    X.c(u, f'一排有 {N} 個小朋友，〈主角〉從前面數來是第 {k} 個，從後面數來是第幾個？', f'第 {N - k + 1} 個',
        [f'第 {x} 個' for x in (k, N - k, N - k + 2, N) if 1 <= x <= N])
    b.sec = '3-3'
    e1, e2 = sample(FRUITS, 2); x, y = sample(range(2, 10), 2)
    X.c(u, f'{{{{pics:{e1}:{x}}}}}{{{{pics:{e2}:{y}}}}}哪一種比較多？', e1 if x > y else e2, [e1, e2, '一樣多'])
    x, y = sorted(sample(range(2, 10), 2), reverse=True); d = x - y
    (q1, n1), (q2, n2) = pick([(('個', '盤子'), ('個', '杯子')), (('個', '碗'), ('雙', '筷子')), (('枝', '鉛筆'), ('個', '橡皮擦')), (('張', '椅子'), ('張', '桌子'))])
    if coin(): (q1, n1), (q2, n2) = (q2, n2), (q1, n1)
    X.c(u, f'{n1}有 {x} {q1}，{n2}有 {y} {q2}。一{q1}{n1}配一{q2}{n2}，結果會怎樣？', f'{n1}多 {d} {q1}',
        [f'{n2}多 {d} {q2}', f'{n1}多 {d + 1} {q1}', '一樣多', f'{n1}多 {x} {q1}'])
    x, y = sample(range(1, 10), 2); w = pick(['多', '少'])
    big_ = (x > y) == (w == '多')
    n1, n2 = sample(KIDS, 2)
    X.c(u, f'{n1}有 {x} 顆彈珠，{n2}有 {y} 顆彈珠，誰的彈珠比較{w}？', n1 if big_ else n2, [n1, n2, '一樣' + w])

    # ---------- 4 分與合 ----------
    u = U['u4']
    b.sec = '4-1'
    n = ri(4, 10); p = ri(1, n - 1)
    X.num(u, f'{n} 可以分成 {p} 和多少？', n - p, [p, n, n - p + 1, n - p - 1], 0, 10)
    n = ri(4, 10); p = ri(1, n - 1)
    X.c(u, f'哪一組合起來是 {n}？', f'{p} 和 {n - p}',
        [f'{p} 和 {n - p + 1}' if n - p + 1 <= 10 else f'{p - 1} 和 {n - p}', f'{p + 1} 和 {n - p + 1}' if n + 2 <= 11 else f'{p} 和 {n - p - 1}',
         f'{p} 和 {n - p - 1}' if n - p >= 1 else f'{p + 2} 和 {n - p}', f'{n} 和 {n}'])
    b.sec = '4-2'
    p = ri(1, 8); q = ri(1, 10 - p)
    X.num(u, f'{p} 和 {q} 合起來是多少？', p + q, [p + q + 1, p + q - 1, abs(p - q), p + q + 2], 0, 10)
    n = ri(5, 10); p = ri(1, n - 1)
    X.num(u, f'□ 和 {p} 合起來是 {n}，□ 是多少？', n - p, [n, p, n - p + 1, n - p - 1], 0, 10)
    b.sec = '4-3'
    n = ri(2, 9); e, un, nm = pick([('🍬', '顆', '糖果'), ('🍪', '塊', '餅乾'), ('🍎', '顆', '蘋果')])
    X.num(u, f'盤子裡有 {n} {un}{nm}，全部都吃掉了，盤子裡還有幾{un}？', 0, [n, 1, n - 1], 0, 10)
    X.c(u, '「0」可以用來表示什麼？', pick(['盤子裡一個東西都沒有', '籃子裡一顆蘋果都沒有']),
        ['盤子裡有 1 個東西', '籃子裡有很多顆蘋果', '盤子裡有 10 個東西'])
    b.sec = '4-4'
    n = ri(5, 10); p, p2 = sample(range(1, n), 2)
    X.c(u, f'{n} 可以分成 {p} 和 {n - p}，也可以分成哪一組？', f'{p2} 和 {n - p2}',
        [f'{p2} 和 {n - p2 + 1}', f'{p2} 和 {n - p2 - 1}' if n - p2 >= 2 else f'{p2 + 2} 和 {n - p2}', f'{p} 和 {n - p + 2}' if n - p + 2 <= 10 else f'{p} 和 {n - p - 2}'])
    n = ri(5, 10); p = ri(1, n - 1)
    X.c(u, f'{{{{pics:🍎:{p}}}}}{{{{pics:🍊:{n - p}}}}}蘋果和橘子合起來有幾個？', f'{n} 個', [f'{x} 個' for x in (n - 1, n + 1, abs(n - 2 * p) or n + 2, p) if x != n])

    # ---------- 5 認識形狀 ----------
    u = U['u5']
    b.sec = '5-1'
    k, nm = pick(SOLID_NM)
    other = [t for kk, ts in SOLID_THINGS.items() if kk != k for t in ts]
    X.c(u, f'哪一個東西的形狀像{{{{solid:{k}}}}}？', pick(SOLID_THINGS[k]), sample(other, 3))
    k1, k2 = sample(list(SOLID_THINGS), 2)
    grp = sample(SOLID_THINGS[k1], min(3, len(SOLID_THINGS[k1])))
    if len(grp) < 3: grp = grp + sample(SOLID_THINGS[k1], 3 - len(grp))
    odd = pick(SOLID_THINGS[k2])
    X.c(u, '哪一個東西的形狀和其他的不一樣？', odd, list(dict.fromkeys(grp)))
    X.c(u, '哪一個形狀放在斜坡上，往哪個方向都會滾？', '{{solid:ball}}', ['{{solid:cube}}', '{{solid:box}}', '{{solid:cyl}}'])
    b.sec = '5-2'
    k, nm = pick(SHAPE_NM)
    X.c(u, f'{{{{shape:{k}}}}}這是什麼形狀？', nm, [n for _, n in SHAPE_NM])
    k, nm = pick(SHAPE_NM)
    X.c(u, f'哪一個是{nm}？', f'{{{{shape:{k}}}}}', [f'{{{{shape:{kk}}}}}' for kk, _ in SHAPE_NM])
    k, nm, n = pick([('triangle', '三角形', 3), ('square', '正方形', 4), ('rect', '長方形', 4), ('circle', '圓形', 0)])
    w = pick(['角', '邊']) if k != 'circle' else '角'
    X.c(u, f'{nm}{{{{shape:{k}}}}}有幾個{w}？', f'{n} 個', ['0 個', '3 個', '4 個', '5 個'])
    p, q = ri(2, 6), ri(1, 4)
    seq = sh(['triangle'] * p + pick([['circle'], ['square'], ['rect']]) * q)
    X.c(u, f'{{{{shapes:{",".join(seq)}}}}}數一數，有幾個三角形？', f'{p} 個', [f'{x} 個' for x in (p - 1, p + 1, p + q, q) if x > 0 and x != p])
    X.c(u, '哪一個形狀的 4 個邊都一樣長？', '正方形', ['長方形', '三角形', '圓形'])
    b.sec = '5-3'
    a1, a2 = pick([('triangle', 'square'), ('square', 'triangle'), ('circle', 'triangle'), ('square', 'circle')])
    seq = [a1, a2] * 3; k = ri(4, 5)
    X.c(u, f'{{{{shapes:{",".join(seq[:k])}}}}}照這樣排下去，下一個是什麼形狀？', f'{{{{shape:{seq[k]}}}}}',
        [f'{{{{shape:{kk}}}}}' for kk, _ in SHAPE_NM])

    # ---------- ★ 學習加油讚（一） ----------
    u = U['u11']
    b.sec = 'A1'
    n = ri(5, 10); p = ri(1, n - 1)
    X.c(u, f'{n} 可以分成 {p} 和 □，比 □ 多 1 的數是哪一個？', n - p + 1, [n - p, n - p + 2, p + 1, n + 1], big=True)
    row = sample(ANIMALS, 7); k = ri(1, 5)
    X.c(u, f'{{{{row:{",".join(row)}}}}}{row[k]} 的左邊有幾隻動物？', f'{k} 隻', [f'{x} 隻' for x in (k + 1, k - 1, 6 - k, 7) if x >= 0 and x != k])
    x, y, z = sample(range(2, 10), 3); things = sample(['鉛筆', '彩色筆', '尺', '剪刀'], 3)
    X.c(u, f'用一樣的迴紋針量：{things[0]} {x} 個長，{things[1]} {y} 個長，{things[2]} {z} 個長。哪一個最長？', things[[x, y, z].index(max(x, y, z))], things + ['一樣長'])
    b.sec = 'A2'
    X.c(u, '哪一個東西的形狀像球？', pick(['⚽ 足球', '🏀 籃球', '🍊 橘子']), ['📦 紙箱', '🥫 罐頭', '🎲 骰子', '📚 字典'])
    n = ri(3, 8)
    X.c(u, f'家裡有 {n} 個人，吃飯時每個人要 1 雙筷子，要拿幾雙筷子？', f'{n} 雙', [f'{x} 雙' for x in (n - 1, n + 1, n + n if n + n <= 10 else n + 2)])
    X.c(u, '一個星期上學 5 天，放假幾天？', '2 天', ['5 天', '7 天', '1 天'])

    # ---------- 6 10以內的加法 ----------
    u = U['u6']
    b.sec = '6-1'
    for _ in range(2):
        a, c = g10('+'); s = a + c
        X.num(u, f'{a} + {c} = ？', s, [s - 1, s + 1, s - 2, abs(a - c)], 0, 10)
    a, c = g10('+'); e = pick(FRUITS)
    X.c(u, f'{{{{pics:{e}:{a}}}}}{{{{pics:{e}:{c}}}}}兩堆合起來，要用哪一個算式？', f'{a} + {c} = {a + c}',
        [f'{max(a, c)} - {min(a, c)} = {max(a, c) - min(a, c)}', f'{a} + {c} = {a + c + 1}', f'{a} + {a} = {a + a}' if a != c and a + a <= 10 else f'{c} + 1 = {c + 1}'], big=True)
    s = ri(4, 10); a = ri(1, s - 1)
    ws = []
    while len(ws) < 3:
        x = ri(1, 8); y = ri(1, 10 - x)
        if x + y != s and f'{x} + {y}' not in ws: ws.append(f'{x} + {y}')
    X.c(u, f'哪一個算式的答案是 {s}？', f'{a} + {s - a}', ws, big=True)
    b.sec = '6-2'
    n = ri(1, 9)
    X.num(u, f'{n} + 0 = ？' if coin() else f'0 + {n} = ？', n, [0, n + 1, n - 1, 10], 0, 10)
    n = ri(2, 9)
    X.c(u, '哪一個算式的答案和其他三個不一樣？', f'{n} + 1', [f'{n} + 0', f'0 + {n}', f'{n - 1} + 1'], big=True)
    b.sec = '6-3'
    sums = sample(range(3, 11), 4); exps = []
    for s in sums:
        a = ri(1, s - 1); exps.append(f'{a} + {s - a}')
    w = pick(['大', '小']); i = sums.index(max(sums) if w == '大' else min(sums))
    X.c(u, f'哪一個算式的答案最{w}？', exps[i], exps, big=True)
    s = ri(5, 10); a = ri(1, s - 1)
    X.num(u, f'{a} + □ = {s}，□ 是多少？', s - a, [s, a, s - a + 1, s - a - 1], 0, 10)
    a, c = g10('+')
    while a == c: a, c = g10('+')
    X.c(u, f'哪一個算式和 {a} + {c} 的答案一樣？', f'{c} + {a}', [f'{a} + {c + 1}', f'{a - 1} + {c - 1}' if a > 1 and c > 1 else f'{a} + {c - 1}', f'{a + 1} + {c}' if a + c < 10 else f'{a} - {c}' if a >= c else f'{c} - {a}'], big=True)
    a, c = g10('+'); n1 = pick(['〈主角〉', '小明', '小美']); e, un, nm = pick([('🍬', '顆', '糖果'), ('🎈', '個', '氣球'), ('🐟', '條', '魚')])
    X.c(u, f'{n1}有 {a} {un}{nm}，媽媽又給{n1} {c} {un}，{n1}現在有幾{un}？', f'{a + c} {un}',
        [f'{x} {un}' for x in (a + c + 1, a + c - 1, abs(a - c), a) if x != a + c])

    # ---------- 7 10以內的減法 ----------
    u = U['u7']
    b.sec = '7-1'
    for _ in range(2):
        a, c = g10('-'); d = a - c
        X.num(u, f'{a} - {c} = ？', d, [d + 1, d - 1, a + c, d + 2], 0, 10)
    a, c = g10('-'); e = pick(['🍪', '🍬', '🍓'])
    X.c(u, f'{{{{pics:{e}:{a}}}}}吃掉 {c} 個，還剩幾個？要用哪一個算式？', f'{a} - {c} = {a - c}',
        [f'{a} + {c} = {a + c}', f'{a} - {c} = {a - c + 1}', f'{a} - {a - c} = {c}' if a - c != c else f'{a} - 1 = {a - 1}'], big=True)
    d = ri(1, 8); ws = []
    while len(ws) < 3:
        x = ri(2, 10); y = ri(1, x - 1)
        if x - y != d and f'{x} - {y}' not in ws: ws.append(f'{x} - {y}')
    a = ri(d + 1, 10)
    X.c(u, f'哪一個算式的答案是 {d}？', f'{a} - {a - d}', ws, big=True)
    b.sec = '7-2'
    n = ri(1, 10)
    X.num(u, f'{n} - 0 = ？', n, [0, n - 1, n + 1], 0, 10)
    n = ri(1, 10)
    X.num(u, f'{n} - {n} = ？', 0, [n, 1, n + n if n + n <= 10 else n - 1], 0, 10)
    b.sec = '7-3'
    ds = sample(range(0, 9), 4); exps = []
    for d in ds:
        a = ri(d + 1, 10); exps.append(f'{a} - {a - d}')
    w = pick(['大', '小']); i = ds.index(max(ds) if w == '大' else min(ds))
    X.c(u, f'哪一個算式的答案最{w}？', exps[i], exps, big=True)
    a = ri(4, 10); d = ri(1, a - 1)
    X.num(u, f'{a} - □ = {d}，□ 是多少？', a - d, [d, a, a - d + 1, a - d - 1], 0, 10)
    a, c = g10('-'); n1, n2 = sample(['〈主角〉', '小明', '小美', '哥哥'], 2)
    X.c(u, f'{n1}有 {a} 張貼紙，送給{n2} {c} 張，{n1}還剩幾張？', f'{a - c} 張',
        [f'{x} 張' for x in (a + c, a - c + 1, a - c - 1, c) if x >= 0 and x != a - c])
    b.sec = '7-4'
    a = ri(1, 8); c = ri(1, 10 - a); s = a + c
    X.num(u, f'{a} + {c} = {s}，那麼 {s} - {c} = ？', a, [c, s, a + 1, a - 1], 0, 10)
    a = ri(1, 8); c = ri(1, 10 - a); s = a + c
    X.c(u, f'用 {a}、{c}、{s} 三個數，可以寫出哪一個減法算式？', f'{s} - {a} = {c}',
        [f'{s} - {a} = {s}', f'{s} + {a} = {c}', f'{s} - {c} = {s}', f'{s} - {c} = {c + 1}' if c + 1 != a else f'{s} - {c} = {a + 1}'], big=True)
    rows = []
    while len(rows) < 4:
        op = pick('+-'); x, y = g10(op); v = x + y if op == '+' else x - y
        rows.append((x, op, y, v))
    i = ri(0, 3)
    opts = [f'{x} {op} {y} = {v if k == i else (v + pick([1, -1]) if v > 0 else v + 1)}' for k, (x, op, y, v) in enumerate(rows)]
    if len(set(opts)) == 4:
        X.fixed(u, '哪一個算式是對的？', opts, i, big=True)
    else:
        X.fixed(u, '哪一個算式是對的？', ['3 + 4 = 7', '8 - 2 = 5', '5 + 5 = 9', '9 - 3 = 7'], 0, big=True)
    op = pick('+-'); n1 = pick(['〈主角〉', '小明', '小美'])
    while True:
        a, c = g10(op)
        if a != c and a >= 2 and a + a <= 10 and c + c <= 10 or (a != c and op == '-'): break
    if op == '+':
        q = f'{n1}有 {a} 元，媽媽又給{n1} {c} 元，現在有幾元？'
        right, wrong = f'{a} + {c} = {a + c}', f'{max(a, c)} - {min(a, c)} = {max(a, c) - min(a, c)}'
    else:
        q = f'樹上有 {a} 隻小鳥，飛走了 {c} 隻，還剩幾隻？'
        right, wrong = f'{a} - {c} = {a - c}', f'{a} + {c} = {a + c}'
    v = a + c if op == '+' else a - c
    X.c(u, q + '\n哪一個算式是對的？', right, [wrong, f'{a} {op} {c} = {v + 1}', f'{a} {op} {c} = {v - 1}' if v > 0 else f'{a} {op} {c} = {v + 2}'], big=True)

    # ---------- 8 30以內的數 ----------
    u = U['u8']
    b.sec = '8-1'
    n = ri(11, 19); o = n - 10
    X.c(u, f'{n} 是幾個十和幾個一合起來的？', tens_ones(1, o), [f'{o} 個十和 1 個一', tens_ones(10, o), f'1 個十和 {n} 個一', tens_ones(1, o + 1 if o < 9 else o - 1)])
    n = ri(11, 20); e = pick(FRUITS)
    X.num(u, f'數一數，有幾個？{{{{pics:{e}:{n}}}}}', n, [n - 1, n + 1, n + 2, n - 2], 10, 30)
    o = ri(1, 9)
    X.num(u, f'{{{{tens:1:{o}}}}}這是多少？', 10 + o, [o * 10 + 1, 1 + o, 10 + o + 1, 10 + o - 1], 0, 99)
    b.sec = '8-2'
    for _ in range(2):
        n = ri(21, 29); t, o = divmod(n, 10)
        swap = f'{o} 個十和 {t} 個一' if o != t else f'{t} 個十和 {o + 1} 個一'
        X.c(u, f'{n} 是幾個十和幾個一合起來的？', tens_ones(t, o), [swap, tens_ones(n - o, o), f'{t} 個十和 {n} 個一', f'{n} 個一和 {n} 個十'])
    t, o = 2, ri(1, 9); n = t * 10 + o
    X.num(u, f'{t} 個十和 {o} 個一合起來是多少？', n, [o * 10 + t, t + o, t * 10, n + 1], 0, 99)
    t, o = ri(1, 2), ri(1, 9); n = t * 10 + o; e = pick(['🍬', '🍪', '🍓'])
    X.num(u, f'一包有 10 顆。{{{{packs:{e}:{t}:{o}}}}}一共有幾顆？', n, [t + o, o * 10 + t, n + 10, n - 1], 0, 99)
    n = ri(21, 29)
    X.num(u, f'「{zh(n)}」要寫成哪一個數字？', n, [int(f'{n % 10}{n // 10}'), int(f'{n // 10}0{n % 10}'), n // 10 * 10, n + 1], 0, 999)
    n = ri(21, 29); t, o = divmod(n, 10); w = pick(['十', '一'])
    if w == '十':
        X.c(u, f'{n} 的「{t}」表示什麼？', f'{t} 個十', [f'{t} 個一', f'{t}0 個十', f'{o} 個十'] if o != t else [f'{t} 個一', f'{t}0 個十', f'{t + 1} 個十'])
    else:
        X.c(u, f'{n} 的「{o}」表示什麼？', f'{o} 個一', [f'{o} 個十', f'{o}0 個一', f'{t} 個一'] if o != t else [f'{o} 個十', f'{o}0 個一', f'{o + 1} 個一'])
    t = ri(1, 3)
    X.c(u, f'{t * 10} 是幾個十？', f'{t} 個十', [f'{t * 10} 個十', f'{t + 1} 個十', f'{t} 個一', '0 個十'] if t > 0 else [])
    b.sec = '8-3'
    n = ri(11, 29); w = pick(['前一個', '後一個'])
    ans = n - 1 if w == '前一個' else n + 1
    X.num(u, f'{n} 的{w}數是哪一個？', ans, [n + 1, n - 1, n, n + 10, n - 10], 0, 30)
    s = ri(0, 8) * 2 if coin() else ri(1, 9) * 2 - 1
    s = max(0, min(s, 22))
    X.num(u, f'2 個 2 個數：{s}，{s + 2}，{s + 4}，□\n□ 裡是哪一個數？', s + 6, [s + 5, s + 7, s + 8, s + 4], 0, 30)
    s = pick([0, 5]); seq = [s + 5 * i for i in range(1, 5)]
    X.num(u, f'5 個 5 個數：{"，".join(map(str, seq))}，□\n□ 裡是哪一個數？', seq[-1] + 5, [seq[-1] + 1, seq[-1] + 10, seq[-1] + 4, seq[-1] + 6], 0, 30)
    n = ri(10, 27)
    X.num(u, f'哪一個數比 {n} 大，又比 {n + 2} 小？', n + 1, [n, n + 2, n + 3, n - 1], 0, 30)
    b.sec = '8-4'
    for w, f in [('大', max), ('小', min)]:
        t1, o1 = ri(1, 2), ri(1, 9)
        ns = [t1 * 10 + o1]
        if o1 <= 2 and o1 != t1: ns.append(o1 * 10 + t1)   # 十位個位對調，比較容易看錯
        while len(ns) < 4:
            x = ri(10, 30)
            if x not in ns: ns.append(x)
        ns = sh(ns)
        X.c(u, f'{"、".join(map(str, ns))}，哪一個數最{w}？', f(ns), ns, big=True)
    k = ri(14, 25); ans = ri(k + 1, 30); rest = sample(range(10, k + 1), 3)
    X.c(u, f'下面哪一個數比 {k} 大？', ans, rest, big=True)
    ns = sample(range(10, 31), 4); srt = sorted(ns); w = pick(['小排到大', '大排到小'])
    right = srt if w == '小排到大' else srt[::-1]
    perms = set()
    while len(perms) < 3:
        p = tuple(sh(ns))
        if list(p) != right: perms.add(p)
    X.c(u, f'從{w}，哪一個排法是對的？', '，'.join(map(str, right)), ['，'.join(map(str, p)) for p in perms])
    n1, n2 = sample(KIDS, 2); x, y = sample(range(10, 31), 2)
    X.c(u, f'{n1}有 {x} 張貼紙，{n2}有 {y} 張貼紙，誰的貼紙比較多？', n1 if x > y else n2, [n1, n2, '一樣多'])

    # ---------- 9 時間 ----------
    u = U['u9']
    b.sec = '9-1'
    SEQS = [['🌱 種下種子', '🌿 長出葉子', '🌷 開花'], ['🥚 蛋', '🐣 小雞破殼', '🐔 長成大雞'],
            ['🪥 刷牙', '🍞 吃早餐', '🎒 去上學'], ['🧦 穿襪子', '👟 穿鞋子', '🚶 出門'], ['🛒 買菜', '🍳 煮飯', '🍚 吃飯']]
    sq = pick(SEQS); w = pick(['最先', '最後'])
    X.c(u, f'這三件事，哪一件{w}發生？', sq[0] if w == '最先' else sq[-1], sq)
    b.sec = '9-2'
    h = ri(1, 12)
    X.c(u, f'{{{{clock:{h}:0}}}}時鐘上是幾點？', f'{h} 點', [f'{h} 點半', f'{h12(h + 1)} 點', f'{h12(h - 1)} 點', '12 點' if h != 12 else '6 點'])
    h = ri(1, 11)
    X.c(u, f'哪一個時鐘是 {h} 點？', f'{{{{clock:{h}:0}}}}', [f'{{{{clock:{h}:30}}}}', f'{{{{clock:{h12(h + 1)}:0}}}}', f'{{{{clock:{h12(h - 1)}:0}}}}'])
    h = ri(1, 11); w = pick(['長針', '短針'])
    X.c(u, f'{h} 點的時候，{w}指著幾？', '12' if w == '長針' else str(h), [x for x in ['12', str(h), '6', str(h12(h + 1))]], big=True)
    b.sec = '9-3'
    h = ri(1, 11)
    X.c(u, f'{{{{clock:{h}:30}}}}時鐘上是幾點？', f'{h} 點半', [f'{h12(h + 1)} 點半', f'{h} 點', f'{h12(h + 1)} 點', f'{h12(h - 1)} 點半'])
    h = ri(1, 11)
    X.c(u, f'哪一個時鐘是 {h} 點半？', f'{{{{clock:{h}:30}}}}', [f'{{{{clock:{h}:0}}}}', f'{{{{clock:{h12(h + 1)}:30}}}}', f'{{{{clock:{h12(h + 1)}:0}}}}'])
    h = ri(1, 11)
    X.c(u, f'{h} 點半的時候，短針在哪裡？', f'{h} 和 {h + 1} 的中間', [f'{h12(h - 1)} 和 {h} 的中間', f'剛好指著 {h}', f'剛好指著 6'] if h != 6 else [f'{h12(h - 1)} 和 {h} 的中間', f'剛好指著 {h}', '剛好指著 12'])
    h = ri(1, 11)
    X.c(u, f'{h} 點半的時候，長針指著幾？', '6', ['12', str(h), str(h + 1), '3'], big=True)
    b.sec = '9-4'
    ACT = {'早上': ['🌅 起床', '🪥 刷牙洗臉', '🍞 吃早餐'], '中午': ['🍱 吃午餐', '😴 睡午覺'], '晚上': ['🛁 洗澡', '🛏️ 睡覺', '🌙 看月亮']}
    when = pick(list(ACT)); others = [a for k, v in ACT.items() if k != when for a in v]
    X.c(u, f'下面哪一件事，最可能在{when}做？', pick(ACT[when]), sample(others, 3))
    b.sec = '9-5'
    tms = b.distinct(lambda: (ri(6, 11), pick([0, 30])), 4); w = pick(['早', '晚'])
    best = min(tms) if w == '早' else max(tms)
    X.c(u, f'下面都是同一天早上的時間，哪一個最{w}？', lab_time(*best), [lab_time(*t) for t in tms])
    h = 7; n1, n2, n3 = sample(KIDS, 3)
    tm = sh([(h, 0), (h, 30), (h + 1, 0)]); names = [n1, n2, n3]
    i = tm.index(min(tm))
    X.c(u, '早上' + '，'.join(f'{n} {lab_time(*t)}到學校' for n, t in zip(names, tm)) + '。誰最早到？', names[i], names + ['一樣早'])

    # ---------- ★ 學習加油讚（二） ----------
    u = U['u12']
    b.sec = 'B1'
    a = ri(1, 3); x = ri(11, 26)
    X.c(u, f'比 {x} 多 {a} 的數是哪一個？', x + a, [x - a, x + a + 1, x + a - 1, x + 10], big=True)
    n = ri(21, 29); t, o = divmod(n, 10)
    X.c(u, f'{t} 個十和 {o} 個一，再多 1 個一，是多少？', n + 1, [n, o * 10 + t + 1 if o * 10 + t + 1 != n + 1 else n + 2, n + 10, t + o + 1], big=True)
    h = ri(1, 10)
    X.c(u, f'現在是 {h} 點，再過半小時是幾點？', f'{h} 點半', [f'{h + 1} 點', f'{h + 1} 點半', f'{h12(h - 1)} 點半'])
    a, c = g10('-')
    X.c(u, f'{a} - {c} 和哪一個算式的答案一樣？', f'{a - c} + 0', [f'{a} + {c}', f'{c} - 0' if c != a - c else f'{c + 1} - 0', f'{a} - 0'], big=True)
    b.sec = 'B2'
    n = ri(10, 25)
    X.c(u, f'〈主角〉家住在 {n} 樓，往上走 2 層樓是幾樓？', f'{n + 2} 樓', [f'{n - 2} 樓', f'{n + 1} 樓', f'{n + 20} 樓', f'{n + 3} 樓'])
    h = ri(7, 9); n1 = pick(KIDS)
    X.c(u, f'〈主角〉晚上 {h} 點半睡覺，{n1}晚上 {h + 1} 點睡覺，誰比較早睡？', '〈主角〉', [n1, '一樣早'])

    # 每回題型比例（每 10 題）：選擇題（含排順序）至少 3 題，第 8 單元 4 題
    U['u4']['mix'] = {'match': 1, 'tf': 2, 'choice': 3, 'fill': 4}
    U['u8']['mix'] = {'match': 1, 'draw': 1, 'tf': 1, 'choice': 4, 'fill': 3}
    U['u11']['mix'] = {'match': 1, 'draw': 1, 'tf': 2, 'choice': 3, 'fill': 3}
    U['u13']['mix'] = {'match': 1, 'draw': 1, 'tf': 1, 'choice': 3, 'fill': 3, 'write': 1}
    return X.n


# =====================================================================
# 一下
# =====================================================================
def add_1b(b):
    U = {x['id']: x for x in b.units}
    ri, pick, sh, coin, sample = b.ri, b.pick, b.sh, b.coin, b.sample
    X = C(b)

    def carry_add():   # 20 以內進位加法
        while True:
            a, c = ri(2, 9), ri(2, 9)
            if a + c > 10: return a, c

    def borrow_sub():  # 20 以內退位減法
        while True:
            a = ri(11, 18); c = ri(2, 9)
            if a % 10 < c and a - c > 0: return a, c

    def calc_exps(vals, op):
        out = []
        for v in vals:
            if op == '+':
                a = ri(max(1, v - 9), min(9, v - 1)); out.append(f'{a} + {v - a}')
            else:
                a = ri(max(v + 1, 11), min(v + 9, 19)); out.append(f'{a} - {a - v}')
        return out

    # ---------- 1 20以內的加法（u3） ----------
    u = U['u3']
    b.sec = '1-1'
    for _ in range(2):
        a, c = carry_add(); s = a + c
        X.num(u, f'{a} + {c} = ？', s, [s - 10, s + 1, s - 1, s + 10], 0, 30)
    a, c = carry_add(); k = 10 - a
    X.c(u, f'用「湊十」算 {a} + {c}，下面哪一個算法是對的？', f'先算 {a} + {k} = 10，再算 10 + {c - k} = {a + c}',
        [f'先算 {a} + {k} = 10，再算 10 + {c} = {10 + c}', f'先算 {a} + {k} = 10，再算 10 - {c - k} = {10 - (c - k)}',
         f'先算 {a} + {k} = 10，再算 10 + {c - k + 1} = {a + c + 1}'], col=True)
    s = ri(11, 18); ws = []
    while len(ws) < 3:
        x, y = carry_add()
        if x + y != s and f'{x} + {y}' not in ws: ws.append(f'{x} + {y}')
    X.c(u, f'哪一個算式的答案是 {s}？', calc_exps([s], '+')[0], ws, big=True)
    a, c = carry_add(); n1, n2 = sample(['〈主角〉', '小明', '小美', '哥哥', '妹妹'], 2)
    X.c(u, f'{n1}有 {a} 顆彈珠，{n2}送{n1} {c} 顆，{n1}現在有幾顆？', f'{a + c} 顆',
        [f'{x} 顆' for x in (a + c - 10, a + c + 1, abs(a - c), a + c - 1) if x >= 0 and x != a + c])
    b.sec = '1-2'
    a, c = carry_add()
    X.c(u, f'{a} + {c} 和哪一個算式的答案一樣？', f'{c} + {a}', [f'{c} + {a + 1}', f'{a} + {c - 1}', f'{a} - {c}' if a >= c else f'{c} - {a}'], big=True)
    a, c = carry_add(); s = a + c
    X.num(u, f'已經知道 {a} + {c} = {s}，那麼 {c} + {a} = ？', s, [s + 1, s - 1, a, c], 0, 20)
    b.sec = '1-3'
    a, c = carry_add()
    if a + c >= 19: a, c = 9, 8
    s = a + c
    X.num(u, f'{a} + {c} = {s}，那麼 {a} + {c + 1} = ？', s + 1, [s, s - 1, s + 2, s + 10], 0, 30)
    vals = sample(range(11, 19), 4); exps = calc_exps(vals, '+'); w = pick(['大', '小'])
    i = vals.index(max(vals) if w == '大' else min(vals))
    X.c(u, f'哪一個算式的答案最{w}？', exps[i], exps, big=True)
    s = ri(11, 18); a = ri(s - 9, 9)
    X.num(u, f'{a} + □ = {s}，□ 是多少？', s - a, [s, a, s - a + 1, s - a - 1, s + a], 0, 20)

    # ---------- 2 長度（u2） ----------
    u = U['u2']
    COL = ['#f28b82', '#8ab4f8', '#81c995', '#fdd663']
    b.sec = '2-1'
    x = ri(3, 12); c_ = pick(COL)
    X.num(u, f'這條緞帶有幾格長？{{{{gridbar:{x}:{c_}:14}}}}', x, [x + 1, x - 1, 14, x + 2], 1, 20)
    nm = ['紅色', '藍色', '綠色']; ls = sample(range(3, 16), 3); w = pick(['最長', '最短'])
    i = ls.index(max(ls) if w == '最長' else min(ls))
    X.c(u, '，'.join(f'{n}緞帶 {l} 格長' for n, l in zip(nm, ls)) + f'。哪一條{w}？', nm[i], nm + ['一樣長'])
    n = ri(4, 9); t1, t2 = pick([('鉛筆', '橡皮擦'), ('筆盒', '鉛筆'), ('課本', '橡皮擦')])
    X.c(u, f'量同一張桌子：用{t1}量是 {n} 個長。用比{t1}短的{t2}量，會是幾個長？', f'比 {n} 個多', [f'比 {n} 個少', f'一樣是 {n} 個', '量不出來'])
    X.c(u, '量長度的時候，哪一種做法是對的？', pick(['從東西的一端開始，一個接一個排好，不要重疊', '用一樣長的東西來量，一個接一個，中間不留空隙']),
        ['東西之間可以留空隙', '可以用不一樣長的東西混在一起量', '可以把量的東西重疊在一起'])
    b.sec = '2-2'
    x, y = ri(3, 10), ri(2, 9)
    X.num(u, f'紅色緞帶 {x} 格長，藍色緞帶 {y} 格長，兩條接起來一共幾格長？', x + y, [abs(x - y), x + y + 1, x + y - 1, x + y + 10], 0, 30)
    x, y = sorted(sample(range(3, 19), 2), reverse=True)
    X.num(u, f'紅色緞帶 {x} 格長，藍色緞帶 {y} 格長，紅色比藍色長幾格？', x - y, [x + y, x - y + 1, x - y - 1, y], 0, 40)
    s = ri(11, 20); c = ri(2, 9)
    X.c(u, f'一條繩子 {s} 格長，剪掉 {c} 格，還剩幾格？', f'{s - c} 格', [f'{x} 格' for x in (s + c, s - c + 1, s - c - 1, c) if x != s - c])
    x, y = ri(2, 8), ri(2, 8)
    X.c(u, f'{{{{gridbar:{x}:#f28b82:{x + y}}}}}{{{{gridbar:{y}:#8ab4f8:{x + y}}}}}紅色和藍色接在一起，和哪一條一樣長？',
        f'{{{{gridbar:{x + y}:#81c995:{x + y + 2}}}}}', [f'{{{{gridbar:{x + y + d}:#81c995:{x + y + 2}}}}}' for d in (1, -1, 2) if x + y + d > 0], col=True)

    # ---------- 3 20以內的減法（u5） ----------
    u = U['u5']
    b.sec = '3-1'
    for _ in range(2):
        a, c = borrow_sub(); d = a - c
        wrong = 10 + (c - a % 10)   # 常見錯誤：個位「大減小」
        X.num(u, f'{a} - {c} = ？', d, [wrong, d + 1, d - 1, a + c], 0, 30)
    a, c = borrow_sub(); o = a % 10
    X.c(u, f'用「先減到 10」算 {a} - {c}，下面哪一個算法是對的？', f'先算 {a} - {o} = 10，再算 10 - {c - o} = {a - c}',
        [f'先算 {a} - {o} = 10，再算 10 - {c} = {10 - c}', f'先算 {a} - {o} = 10，再算 10 + {c - o} = {10 + c - o}',
         f'先算 {a} - {o} = 10，再算 10 - {c - o} = {a - c + 1}'], col=True)
    a, c = borrow_sub()
    X.c(u, f'用「先算 10 減」來算 {a} - {c}，下面哪一個算法是對的？', f'先算 10 - {c} = {10 - c}，再算 {10 - c} + {a - 10} = {a - c}',
        [f'先算 10 - {c} = {10 - c}，再算 {10 - c} - {a - 10} = {10 - c - (a - 10)}' if 10 - c >= a - 10 else f'先算 10 - {c} = {10 - c}，再算 10 + {a - 10} = {a}',
         f'先算 {c} - {a - 10} = {c - (a - 10)}，再算 10 + {c - (a - 10)} = {10 + c - (a - 10)}',
         f'先算 10 - {c} = {10 - c}，再算 {10 - c} + {a} = {10 - c + a}'], col=True)
    d = ri(3, 9); ws = []
    while len(ws) < 3:
        x, y = borrow_sub()
        if x - y != d and f'{x} - {y}' not in ws: ws.append(f'{x} - {y}')
    X.c(u, f'哪一個算式的答案是 {d}？', calc_exps([d], '-')[0], ws, big=True)
    b.sec = '3-2'
    a, c = sorted(sample(range(5, 20), 2), reverse=True); n1, n2 = sample(['〈主角〉', '小明', '小美', '哥哥', '妹妹'], 2)
    X.c(u, f'{n1}有 {a} 顆彈珠，{n2}有 {c} 顆彈珠，{n1}比{n2}多幾顆？', f'{a - c} 顆',
        [f'{x} 顆' for x in (a + c, a - c + 1, a - c - 1, c) if x > 0 and x != a - c])
    a, c = sample(range(5, 20), 2); n1, n2 = sample(KIDS, 2); d = abs(a - c); big_ = n1 if a > c else n2; sm = n2 if a > c else n1
    X.c(u, f'{n1}跳繩跳了 {a} 下，{n2}跳了 {c} 下，哪一句話是對的？', f'{big_}比{sm}多跳 {d} 下',
        [f'{sm}比{big_}多跳 {d} 下', f'{big_}比{sm}多跳 {d + 1} 下', f'{big_}比{sm}多跳 {a + c} 下'])
    a, c = borrow_sub(); n1 = pick(['〈主角〉', '小明', '小美'])
    X.c(u, f'{n1}有 {a} 元，買文具花了 {c} 元，要用哪一個算式算出還剩幾元？', f'{a} - {c} = {a - c}',
        [f'{a} + {c} = {a + c}', f'{a} - {c} = {10 + c - a % 10}', f'{c} + {a - c} = {a}'], big=True)
    b.sec = '3-3'
    a, c = borrow_sub(); d = a - c
    if a == 19: a, c = 15, 7; d = 8
    X.num(u, f'{a} - {c} = {d}，那麼 {a + 1} - {c} = ？', d + 1, [d, d - 1, d + 2, d + 10], 0, 20)
    a, c = borrow_sub()
    X.c(u, f'哪一個算式的答案和 {a} - {c} 一樣？', f'{a + 1} - {c + 1}' if c < 9 else f'{a - 1} - {c - 1}',
        [f'{a + 1} - {c}', f'{a} - {c + 1}' if c < 9 else f'{a - 1} - {c}', f'{c} + {a - c + 1}'], big=True)
    a = ri(11, 18); d = ri(2, a - 9)
    X.num(u, f'{a} - □ = {d}，□ 是多少？', a - d, [d, a, a - d + 1, a - d - 1, a + d], 0, 30)

    # ---------- 4 100以內的數（u1） ----------
    u = U['u1']
    b.sec = '4-1'
    t, o = ri(3, 9), ri(1, 9); n = t * 10 + o; e = pick(['🍬', '🍪', '🍓'])
    X.num(u, f'一包有 10 顆。{{{{packs:{e}:{t}:{o}}}}}一共有幾顆？', n, [t + o, o * 10 + t, n + 10, n - 10], 0, 100)
    n = ri(31, 99)
    while n % 10 == 0 or n % 11 == 0: n = ri(31, 99)
    X.num(u, f'「{zh(n)}」要寫成哪一個數字？', n, [int(f'{n % 10}{n // 10}'), int(f'{n // 10}0{n % 10}'), n // 10 * 10, n + 1], 0, 999)
    n = ri(31, 99)
    while n % 10 == 0 or n % 11 == 0: n = ri(31, 99)
    sw = (n % 10) * 10 + n // 10
    X.c(u, f'{n} 要怎麼讀？', zh(n), [zh(sw), zh(n // 10 * 10), zh(n + 1) if n < 99 else zh(n - 1)])
    s = ri(1, 9); seq = [s + 10 * i for i in range(4)]
    X.num(u, f'10 個 10 個數：{"，".join(map(str, seq))}，□\n□ 裡是哪一個數？', seq[-1] + 10, [seq[-1] + 1, seq[-1] + 11, seq[-1] + 20, seq[-1] + 9], 0, 100)
    X.c(u, '10 個十是多少？', '100', ['10', '1000', '20', '110'], big=True)
    b.sec = '4-2'
    for _ in range(2):
        n = ri(31, 99)
        while n % 10 == 0 or n % 11 == 0: n = ri(31, 99)
        t, o = divmod(n, 10)
        X.c(u, f'{n} 是幾個十和幾個一合起來的？', f'{t} 個十和 {o} 個一',
            [f'{o} 個十和 {t} 個一', f'{n - o} 個十和 {o} 個一', f'{t} 個十和 {n} 個一', f'{t} 個一和 {o} 個十'])
    n = ri(31, 99)
    while n % 10 == 0 or n % 11 == 0: n = ri(31, 99)
    t, o = divmod(n, 10); w = pick(['十位', '個位'])
    X.c(u, f'{n} 的{w}數字是幾？', t if w == '十位' else o, [t, o, t * 10, n], big=True)
    t, o = sample(range(1, 10), 2)
    X.num(u, f'十位是 {t}、個位是 {o} 的數是哪一個？', t * 10 + o, [o * 10 + t, t + o, t * 100 + o, t * 10], 0, 999)
    n = ri(31, 99)
    while n % 10 == 0 or n % 11 == 0: n = ri(31, 99)
    t, o = divmod(n, 10)
    X.c(u, f'{n} 的「{t}」表示什麼？', f'{t} 個十', [f'{t} 個一', f'{t}0 個十', f'{o} 個十'])
    b.sec = '4-3'
    for w, f in [('大', max), ('小', min)]:
        t1, o1 = sample(range(1, 10), 2)
        ns = [t1 * 10 + o1, o1 * 10 + t1]
        while len(ns) < 4:
            x = ri(20, 99)
            if x not in ns: ns.append(x)
        ns = sh(ns)
        X.c(u, f'{"、".join(map(str, ns))}，哪一個數最{w}？', f(ns), ns, big=True)
    k = ri(30, 80); ans = ri(k + 1, k + 9)
    X.c(u, f'哪一個數比 {k} 大，又比 {k + 10} 小？', ans, [k, k + 10, k - 3, k + 12], big=True)
    ns = sample(range(20, 100), 4); srt = sorted(ns); w = pick(['小排到大', '大排到小'])
    right = srt if w == '小排到大' else srt[::-1]
    perms = set()
    while len(perms) < 3:
        p = tuple(sh(ns))
        if list(p) != right: perms.add(p)
    X.c(u, f'從{w}，哪一個排法是對的？', '，'.join(map(str, right)), ['，'.join(map(str, p)) for p in perms])
    b.sec = '4-4'
    n = ri(12, 88)
    while n % 10 in (0, 1): n = ri(12, 88)
    w, d = pick([('下面', 10), ('上面', -10), ('右邊', 1), ('左邊', -1)])
    X.num(u, f'在百數表上，{n} {w}的那一格是哪一個數？', n + d, [n + 10, n - 10, n + 1, n - 1, n + 11], 0, 100)
    n = ri(12, 59); k = ri(2, 4)
    X.num(u, f'在百數表上，從 {n} 往下走 {k} 格，是哪一個數？', n + 10 * k, [n + k, n + 10 * k + 1, n + 10 * (k - 1), n + 10 * k - 1], 0, 100)

    # ---------- 5 形狀與形體（u4） ----------
    u = U['u4']
    b.sec = '5-1'
    k, nm, ans = pick([('cube', '正方體', '正方形'), ('cyl', '圓柱', '圓形'), ('box', '長方體', '長方形')])
    X.c(u, f'沿著{nm}{{{{solid:{k}}}}}的一個面描下來，可能會描出什麼形狀？', ans, [x for x in ['三角形', '圓形', '正方形', '長方形'] if x != ans and not (k == 'box' and x == '正方形')])
    k, nm, n = pick([('triangle', '三角形', 3), ('square', '正方形', 4), ('rect', '長方形', 4)])
    w = pick(['角', '邊'])
    X.c(u, f'{nm}{{{{shape:{k}}}}}有幾個{w}？', f'{n} 個', ['2 個', '3 個', '4 個', '5 個'])
    X.c(u, '哪一個形體可以描出圓形？', '{{solid:cyl}}', ['{{solid:cube}}', '{{solid:box}}'])
    b.sec = '5-2'
    a1, a2, a3 = sample(['triangle', 'square', 'circle', 'rect'], 3)
    pat = pick([[a1, a2], [a1, a1, a2], [a1, a2, a3]]); seq = (pat * 4)[:len(pat) * 2 + ri(0, len(pat) - 1)]
    nxt = pat[len(seq) % len(pat)]
    X.c(u, f'{{{{shapes:{",".join(seq)}}}}}照這樣排下去，下一個是什麼形狀？', f'{{{{shape:{nxt}}}}}', [f'{{{{shape:{k}}}}}' for k in ['triangle', 'square', 'circle', 'rect']])
    p = ri(2, 6); rest = sh(['circle'] * ri(1, 3) + ['triangle'] * ri(1, 3)); seq = sh(['square'] * p + rest)
    X.c(u, f'{{{{shapes:{",".join(seq)}}}}}數一數，有幾個正方形？', f'{p} 個', [f'{x} 個' for x in (p - 1, p + 1, len(seq), p + 2) if x > 0 and x != p])
    X.c(u, '用 2 個一樣大的正方形，邊對邊拼在一起，可以拼成什麼形狀？', '長方形', ['三角形', '圓形', '更大的正方形'])
    b.sec = '5-3'
    hs = [ri(1, 4) for _ in range(ri(2, 4))]; s = sum(hs)
    X.num(u, f'一共有幾個積木？{{{{cubes:{",".join(map(str, hs))}}}}}', s, [s - 1, s + 1, len(hs), max(hs), s + 2], 1, 20)
    k, nm = pick(SOLID_NM)
    X.c(u, f'{{{{solid:{k}}}}}這個形體是什麼？', nm, [n for _, n in SOLID_NM])
    w, ans, ws = pick([('最容易滾來滾去', '球', ['正方體', '長方體']), ('最適合疊得高高的', '正方體', ['球', '圓柱（躺著放）'])])
    X.c(u, f'哪一種形體{w}？', ans, ws)

    # ---------- ★ 學習加油讚（一）（u11） ----------
    u = U['u11']
    b.sec = 'A1'
    n = ri(31, 89); t, o = divmod(n, 10)
    X.c(u, f'比 {n} 多 10 的數是哪一個？', n + 10, [n + 1, n - 10, (t + 1) * 10, n + 11], big=True)
    a, c = carry_add()
    x = a + c + pick([-1, 1]) if coin() else a + c
    sym = '>' if a + c > x else '<' if a + c < x else '='
    X.fixed(u, f'比大小：{a} + {c} ○ {x}，○ 裡要填什麼？', ['>', '<', '='], ['>', '<', '='].index(sym), big=True)
    x, y = ri(5, 12), ri(3, 8)
    X.c(u, f'紅色緞帶 {x} 格長，藍色緞帶比紅色長 {y} 格，藍色緞帶有幾格長？', f'{x + y} 格', [f'{z} 格' for z in (x - y, x + y + 1, y, x) if z > 0 and z != x + y])
    b.sec = 'A2'
    n = ri(3, 8)
    X.c(u, f'〈主角〉排隊買冰淇淋，前面有 {n} 個人，後面有 {n - 1} 個人，這一排一共有幾個人？', f'{2 * n} 個人',
        [f'{x} 個人' for x in (2 * n - 1, 2 * n + 1, n, n - 1) if x != 2 * n])
    n = ri(3, 9)
    X.c(u, f'一盒蛋有 10 顆，{n} 盒有幾顆？', f'{10 * n} 顆', [f'{n} 顆', f'{n + 10} 顆', f'{10 * n + 1} 顆'])

    # ---------- 6 數數看有多少元（u7） ----------
    u = U['u7']

    def greedy(v):
        out = []
        for c in (100, 50, 10, 5, 1):
            while v >= c: out.append(c); v -= c
        return out

    def cs(lst):
        return ','.join(str(x) for x in sorted(lst, reverse=True))

    b.sec = '6-1'
    lst = [10] * ri(0, 3) + [5] * ri(1, 2) + [1] * ri(1, 4); v = sum(lst)
    X.num(u, f'{{{{coins:{cs(lst)}}}}}一共有幾元？', v, [len(lst), v + 1, v - 1, v + 5, v - 5], 0, 200)
    X.c(u, '1 個 10 元可以換幾個 1 元？', '10 個', ['1 個', '5 個', '2 個'])
    X.c(u, '1 個 10 元可以換幾個 5 元？', '2 個', ['10 個', '5 個', '1 個'])
    v = ri(11, 39)
    X.c(u, f'{v} 元最少要用幾個錢幣？', f'{len(greedy(v))} 個', [f'{len(greedy(v)) + d} 個' for d in (1, 2, -1) if len(greedy(v)) + d > 0] + [f'{v} 個'])
    b.sec = '6-2'
    lst = [100] * ri(0, 1) + [50] * ri(0, 1) + [10] * ri(1, 3) + [5] * ri(0, 1) + [1] * ri(0, 3)
    if len(lst) < 3: lst += [1, 1]
    v = sum(lst)
    X.num(u, f'{{{{coins:{cs(lst)}}}}}一共有幾元？', v, [v + 10, v - 10, v + 50, v + 1, len(lst)], 0, 300)
    X.c(u, '1 個 50 元可以換幾個 10 元？', '5 個', ['10 個', '50 個', '2 個'])
    X.c(u, '1 張 100 元可以換幾個 50 元？', '2 個', ['10 個', '5 個', '50 個'])
    v = ri(2, 9) * 10 + pick([0, 5])
    gv = greedy(v); alt = [10] * (v // 10) + ([5] if v % 10 else [])
    good = cs(gv)
    bad = [cs(gv + [1]), cs(gv[:-1]) if len(gv) > 1 else cs([10] * (v // 10 + 1)), cs([10] * (v // 10 + 1))]
    X.c(u, f'哪一組錢是 {v} 元？', f'{{{{coins:{good}}}}}', [f'{{{{coins:{x}}}}}' for x in bad if x != good], col=True)
    b.sec = '6-3'
    p = ri(11, 95); pay = pick([c for c in (50, 100) if c > p])
    X.num(u, f'買一個 {p} 元的玩具，付 {pay} 元，要找回幾元？', pay - p, [pay - p + 10, pay - p - 10, p, pay - p + 1], 0, 200)
    have = ri(20, 60)
    cheap = ri(5, have); pricey = sample(range(have + 1, have + 60), 3)
    names = sample(['✏️ 鉛筆', '📒 筆記本', '🧸 玩偶', '🖍️ 蠟筆', '🎨 水彩'], 4)
    X.c(u, f'〈主角〉有 {have} 元，買得起哪一樣東西？', f'{names[0]} {cheap} 元', [f'{n} {pr} 元' for n, pr in zip(names[1:], pricey)])
    p = ri(12, 48)
    X.c(u, f'一枝筆 {p} 元，下面哪一種付錢方法剛好？', f'{{{{coins:{cs(greedy(p))}}}}}', [f'{{{{coins:{cs(greedy(p + d))}}}}}' for d in (1, -1, 5, 10)], col=True)

    # ---------- 7 幾月幾日星期幾（u8） ----------
    import datetime
    YEAR = 2027

    def wday(m, d): return (datetime.date(YEAR, m, d).weekday() + 1) % 7

    def mdays(m): return (datetime.date(YEAR + (m == 12), m % 12 + 1, 1) - datetime.timedelta(days=1)).day

    u = U['u8']
    b.sec = '7-1'
    m = ri(1, 12); d = ri(2, mdays(m) - 1); w = pick(['明天', '昨天'])
    ans = d + 1 if w == '明天' else d - 1
    X.c(u, f'今天是 {m} 月 {d} 日，{w}是幾月幾日？', f'{m} 月 {ans} 日', [f'{m} 月 {x} 日' for x in (d, d + 1, d - 1, d + 2, d - 2) if x != ans and 1 <= x <= 31][:3] + [f'{m % 12 + 1} 月 {d} 日'])
    k = ri(0, 6); w, dd = pick([('明天', 1), ('後天', 2), ('昨天', -1), ('前天', -2)])
    X.c(u, f'今天是星期{WK[k]}，{w}是星期幾？', f'星期{WK[(k + dd) % 7]}', [f'星期{WK[(k + x) % 7]}' for x in (0, 1, 2, -1, -2, 3) if x != dd])
    X.c(u, '一個星期有幾天？', '7 天', ['5 天', '6 天', '10 天'])
    b.sec = '7-2'
    m = ri(1, 12)
    X.c(u, f'看月曆回答：{{{{cal:{YEAR}:{m}:}}}}{m} 月有幾天？', f'{mdays(m)} 天', [f'{x} 天' for x in (28, 29, 30, 31) if x != mdays(m)])
    m = ri(1, 12); k = ri(0, 6)
    first = [d for d in range(1, 8) if wday(m, d) == k][0]
    X.c(u, f'看月曆回答：{{{{cal:{YEAR}:{m}:}}}}{m} 月的第一個星期{WK[k]}是幾日？', f'{first} 日', [f'{x} 日' for x in (first + 7, first + 1, first - 1 if first > 1 else first + 2, k if k and k != first else first + 14)])
    m = ri(1, 12); d = ri(1, mdays(m)); w = wday(m, d)
    X.c(u, f'看月曆回答：{{{{cal:{YEAR}:{m}:{d}}}}}圈起來的那一天是星期幾？', f'星期{WK[w]}', [f'星期{WK[(w + x) % 7]}' for x in (1, -1, 2, 3)])
    X.c(u, '一年有幾個月？', '12 個月', ['10 個月', '7 個月', '30 個月'])
    b.sec = '7-3'
    m = ri(1, 12); d = ri(1, mdays(m) - 7); k = wday(m, d)
    X.c(u, f'{m} 月 {d} 日是星期{WK[k]}，再過 7 天是星期幾？', f'星期{WK[k]}', [f'星期{WK[(k + x) % 7]}' for x in (1, -1, 2)])
    m = ri(1, 12); d = ri(1, mdays(m) - 10); n = ri(2, 9)
    X.c(u, f'今天是 {m} 月 {d} 日，再過 {n} 天是幾月幾日？', f'{m} 月 {d + n} 日', [f'{m} 月 {x} 日' for x in (d + n + 1, d + n - 1, d + n + 7 if d + n + 7 <= mdays(m) else d - 1 if d > 1 else d + n + 2)])
    m = ri(1, 12); d = ri(8, mdays(m))
    X.c(u, f'{m} 月 {d} 日的前一個星期，是幾月幾日？', f'{m} 月 {d - 7} 日', [f'{m} 月 {x} 日' for x in (d - 1, d + 7 if d + 7 <= mdays(m) else d - 6, d - 8 if d > 8 else d - 6)])

    # ---------- 8 兩位數的加減法（u6） ----------
    u = U['u6']
    b.sec = '8-1'
    a = ri(21, 78); c = ri(2, 9)
    while (a % 10 + c < 10) == coin() or a + c > 99: a = ri(21, 78); c = ri(2, 9)
    s = a + c; carry = a % 10 + c >= 10
    X.num(u, f'{a} + {c} = ？', s, [s - 10 if carry else s + 10, a + c * 10, s + 1, s - 1], 0, 200)
    a = ri(1, 7) * 10; c = ri(1, 9 - a // 10) * 10
    X.num(u, f'{a} + {c} = ？', a + c, [a // 10 + c // 10, a + c + 10, a + c - 10, a + c + 1], 0, 100)
    a = ri(20, 70); c = ri(2, 29)
    while a + c > 99: c = ri(2, 29)
    ns = [a + c]
    while len(ns) < 4:
        x = a + c + pick([1, -1, 10, -10, 2])
        if x not in ns and 0 <= x <= 100: ns.append(x)
    X.c(u, f'哪一個算式的答案是 {a + c}？', f'{a} + {c}', [f'{a} + {x - a}' for x in ns[1:] if x - a > 0] + [f'{a} - {c}' if a >= c else f'{c} + {a + 1}'], big=True)
    b.sec = '8-2'
    a = ri(23, 98); c = ri(2, 9)
    while (a % 10 < c) == coin(): a = ri(23, 98); c = ri(2, 9)
    d = a - c; borrow = a % 10 < c
    X.num(u, f'{a} - {c} = ？', d, [a // 10 * 10 + (c - a % 10) if borrow else d - 10, d + 10 if borrow else d + 1, d - 1, a - c * 10 if a > c * 10 else d + 2], 0, 200)
    a = ri(3, 9) * 10; c = ri(1, a // 10 - 1) * 10
    X.num(u, f'{a} - {c} = ？', a - c, [a // 10 - c // 10, a - c + 10, a - c - 10, a + c], 0, 200)
    a = ri(30, 99); c = ri(2, 9); d = a - c
    X.num(u, f'{a} - □ = {d}，□ 是多少？', c, [d, a, c + 1, c - 1, c + 10], 0, 100)
    b.sec = '8-3'
    a = ri(25, 80); c = ri(5, 19); n1, n2 = sample(['〈主角〉', '小明', '小美', '哥哥'], 2)
    op = pick('+-')
    if op == '+':
        while a + c > 99: a = ri(25, 80)
        q = f'{n1}有 {a} 元，{n2}又給{n1} {c} 元，{n1}現在有幾元？'
        right, wrong = f'{a} + {c} = {a + c}', f'{a} - {c} = {a - c}'
    else:
        q = f'書架上有 {a} 本書，借走了 {c} 本，還剩幾本？'
        right, wrong = f'{a} - {c} = {a - c}', f'{a} + {c} = {a + c}'
    X.c(u, q + '\n哪一個算式是對的？', right, [wrong, right.rsplit('= ', 1)[0] + f'= {(a + c if op == "+" else a - c) + 10}', right.rsplit('= ', 1)[0] + f'= {(a + c if op == "+" else a - c) - 1}'], big=True)
    a, c = ri(30, 60), ri(10, 30); x = a + c
    y = x + pick([0, 1, -1, 10, -10])
    sym = '>' if x > y else '<' if x < y else '='
    X.fixed(u, f'比大小：{a} + {c} ○ {y}，○ 裡要填什麼？', ['>', '<', '='], ['>', '<', '='].index(sym), big=True)
    a = ri(30, 80); c = ri(11, 19); s = a + c
    while s > 99: a = ri(30, 80); s = a + c
    X.num(u, f'□ + {c} = {s}，□ 是多少？', a, [s + c, a + 1, a - 1, a + 10, a - 10], 0, 200)

    # ---------- 9 分類整理（u9） ----------
    u = U['u9']
    b.sec = '9-1'
    GROUPS = {'水果': ['🍎', '🍌', '🍇', '🍓', '🍊'], '動物': ['🐶', '🐱', '🐰', '🐻', '🐸'], '交通工具': ['🚗', '🚌', '🚲', '🚂', '✈️'], '文具': ['✏️', '📏', '✂️', '🖍️', '📒']}
    g1, g2 = sample(list(GROUPS), 2)
    its = sample(GROUPS[g1], 3); odd = pick(GROUPS[g2])
    X.c(u, f'哪一個和其他的不是同一類？', odd, its)
    g1, g2 = sample(list(GROUPS), 2); p, q = ri(2, 5), ri(2, 5)
    its = sh([pick(GROUPS[g1]) for _ in range(p)] + [pick(GROUPS[g2]) for _ in range(q)])
    X.c(u, f'{{{{items:{",".join(its)}}}}}把這些東西分類，{g1}有幾個？', f'{p} 個', [f'{x} 個' for x in (q, p + q, p + 1, p - 1) if x > 0 and x != p])
    g = pick(list(GROUPS))
    X.c(u, f'下面哪一個可以放進「{g}」這一類？', pick(GROUPS[g]), [pick(GROUPS[x]) for x in GROUPS if x != g])
    b.sec = '9-2'
    n = ri(6, 19)
    X.c(u, f'用「正」字畫記：{tally(n)}，表示有幾個？', f'{n} 個', [f'{x} 個' for x in (len(tally(n)), n + 1, n - 1, n + 5) if x != n])
    n = ri(6, 19)
    X.c(u, f'有 {n} 個人，用「正」字畫記要怎麼畫？', tally(n), [tally(x) for x in (n + 1, n - 1, n + 5 if n + 5 <= 24 else n - 5)])
    FR = ['🍎 蘋果', '🍌 香蕉', '🍇 葡萄', '🍓 草莓']
    vs = sample(range(2, 10), 4)
    tb = '水果|' + '|'.join(FR) + ';人數|' + '|'.join(map(str, vs))
    w = pick(['最多', '最少']); i = vs.index(max(vs) if w == '最多' else min(vs))
    X.c(u, f'一年一班喜歡的水果：{{{{tbl:{tb}}}}}{w}人喜歡哪一種水果？', FR[i], FR)
    vs = sample(range(2, 10), 4)
    tb = '水果|' + '|'.join(FR) + ';人數|' + '|'.join(map(str, vs)); i, j = sample(range(4), 2)
    hi_, lo_ = (i, j) if vs[i] > vs[j] else (j, i); d = vs[hi_] - vs[lo_]
    X.c(u, f'一年一班喜歡的水果：{{{{tbl:{tb}}}}}喜歡{FR[hi_][2:]}的比喜歡{FR[lo_][2:]}的多幾個人？', f'{d} 個人',
        [f'{x} 個人' for x in (vs[hi_] + vs[lo_], d + 1, d - 1 if d > 1 else d + 2, vs[hi_]) if x != d])
    PETS = ['🐶', '🐱', '🐰', '🐢']
    vs = sample(range(1, 9), 4); pg = ','.join(f'{k}={v}' for k, v in zip(PETS, vs)); s = sum(vs)
    X.num(u, f'小朋友家裡養的動物（一個 ● 代表 1 家）：{{{{pgraph:{pg}}}}}一共有幾家？', s, [s + 1, s - 1, max(vs), s + 2], 0, 40)

    # ---------- ★ 學習加油讚（二）（u12） ----------
    u = U['u12']
    b.sec = 'B1'
    p = ri(12, 45); pay = 50
    X.c(u, f'買一個 {p} 元的麵包，付 1 個 50 元，要找回幾元？', f'{pay - p} 元', [f'{x} 元' for x in (pay - p + 10, pay - p + 1, p, pay - p - 1) if x > 0 and x != pay - p])
    m = ri(1, 12); d = ri(1, mdays(m) - 14)
    X.c(u, f'今天是 {m} 月 {d} 日，再過 2 個星期是幾月幾日？', f'{m} 月 {d + 14} 日', [f'{m} 月 {x} 日' for x in (d + 2, d + 7, d + 12, d + 15)])
    a = ri(30, 70); c = ri(5, 9); e = ri(2, c)
    X.c(u, f'{a} + {c} - {e} = ？', a + c - e, [a + c + e, a + c - e + 1, a - c - e if a - c - e != a + c - e else a, a + c - e + 10], big=True)
    b.sec = 'B2'
    n = ri(5, 15)
    X.c(u, f'一年一班有 {n} 個男生，畫記表上男生要畫幾個「正」再加幾筆？', f'{n // 5} 個「正」和 {n % 5} 筆' if n % 5 else f'{n // 5} 個「正」',
        [f'{n // 5 + 1} 個「正」' + (f'和 {n % 5} 筆' if n % 5 else ''), f'{n} 個「正」', f'{n // 5} 個「正」和 {n % 5 + 1} 筆'])
    v = ri(31, 95)
    X.c(u, f'〈主角〉存錢筒裡有 {v} 元，是幾個 10 元和幾個 1 元？', f'{v // 10} 個 10 元和 {v % 10} 個 1 元' if v % 10 else f'{v // 10} 個 10 元',
        [f'{v % 10} 個 10 元和 {v // 10} 個 1 元', f'{v} 個 10 元', f'{v // 10} 個 10 元和 {v} 個 1 元'])

    # 每回題型比例（每 10 題）：選擇題（含排順序）至少 3 題，錢幣單元 4 題
    U['u6']['mix'] = {'match': 1, 'tf': 1, 'choice': 3, 'fill': 3, 'write': 2}
    U['u7']['mix'] = {'match': 1, 'tf': 1, 'choice': 4, 'fill': 3, 'write': 1}
    U['u11']['mix'] = {'match': 1, 'draw': 1, 'tf': 1, 'choice': 3, 'fill': 2, 'write': 2}
    return X.n
