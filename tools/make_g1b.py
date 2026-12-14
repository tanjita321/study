# 產生一下題庫 data/g1b.js
# 題目依 108 課綱一年級自行設計；2026-12-05 起單元、小節對齊翰林一下（學校用翰林），見檔案最後的 reorg。
# 2026-12-04 改版：每一題的數字、圖案、時鐘、月曆、錢幣、統計表、連連看內容都隨機產生（見 tools/qtypes.py）。
#   題號、題型、題目順序和以前一樣，舊的作答紀錄還是對得上同一題。
# 題目裡的「〈主角〉」在網頁載入時換成 js/site.js 設定的名字。
# 用法：python3 tools/make_g1b.py
import os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qtypes as QT
from qtypes import lab_time, WK

FRUITS = ['🍎', '🍊', '🍓', '🍌', '🍇', '🍒', '🍪', '🎈', '⭐', '🐟', '🌷', '🍬']
COLORS = ['#f28b82', '#81c995', '#8ab4f8', '#fdd663']
ZH = '零一二三四五六七八九十'
YEAR = 2027


def zh(n):   # 100 以內的國字
    if n == 100: return '一百'
    t, o = divmod(n, 10)
    return (('' if t == 1 else ZH[t]) + '十' if t else '') + (ZH[o] if o else '') if n >= 10 else ZH[n]


def wday(m, d):  # 星期幾（0=星期日）
    return (datetime.date(YEAR, m, d).weekday() + 1) % 7


def mdays(m):
    return (datetime.date(YEAR + (m == 12), m % 12 + 1, 1) - datetime.timedelta(days=1)).day


def greedy(v):   # 用最少個錢幣
    out = []
    for c in (100, 50, 10, 5, 1):
        while v >= c: out.append(c); v -= c
    return out


def cs(lst):
    return ','.join(str(x) for x in sorted(lst, reverse=True))


ADD_T = [
    ('{n}有 {a} 顆彈珠，{m}又送{n} {b} 顆，{n}現在有幾顆彈珠？', '顆', '添加'),
    ('停車場有 {a} 輛車，又開進來 {b} 輛，現在停車場有幾輛車？', '輛', '添加'),
    ('池塘裡有 {a} 隻鴨子，又游來 {b} 隻，現在池塘裡有幾隻鴨子？', '隻', '添加'),
    ('{n}有 {a} 張貼紙，{m}有 {b} 張貼紙，兩個人合起來有幾張貼紙？', '張', '合起來'),
    ('花園裡有 {a} 朵紅花和 {b} 朵白花，一共有幾朵花？', '朵', '合起來'),
    ('一年一班有 {a} 個男生和 {b} 個女生，全班一共有幾個人？', '個', '合起來'),
    ('{n}上午看了 {a} 頁書，下午又看了 {b} 頁，{n}一共看了幾頁？', '頁', '先後合起來'),
    ('{n}有 {a} 枝鉛筆，{m}比{n}多 {b} 枝，{m}有幾枝鉛筆？', '枝', '比多（求多的）'),
    ('紅色緞帶長 {a} 格，藍色緞帶比紅色緞帶長 {b} 格，藍色緞帶長幾格？', '格', '比多（求多的）'),
    ('{n}吃掉 {b} 塊餅乾以後，還剩下 {a} 塊，{n}原來有幾塊餅乾？', '塊', '原來有幾個'),
    ('公車到站後下車 {b} 個人，車上還有 {a} 個人，公車原來有幾個人？', '個', '原來有幾個'),
    ('{n}的存錢筒裡有 {a} 元，媽媽又放進去 {b} 元，存錢筒裡現在有幾元？', '元', '添加'),
]
SUB_T = [
    ('盤子裡有 {a} 顆草莓，{n}吃掉 {b} 顆，盤子裡還剩幾顆？', '顆', '拿走'),
    ('樹上有 {a} 隻麻雀，飛走了 {b} 隻，樹上還剩幾隻？', '隻', '拿走'),
    ('{n}有 {a} 張色紙，送給{m} {b} 張，{n}還剩幾張？', '張', '拿走'),
    ('{n}有 {a} 元，買一個麵包花了 {b} 元，還剩幾元？', '元', '拿走'),
    ('{n}有 {a} 顆彈珠，{m}有 {b} 顆彈珠，{n}比{m}多幾顆？', '顆', '比多少'),
    ('紅色緞帶長 {a} 格，藍色緞帶長 {b} 格，藍色緞帶比紅色緞帶短幾格？', '格', '比少'),
    ('{n}有 {a} 元，{m}比{n}少 {b} 元，{m}有幾元？', '元', '比少（求少的）'),
    ('一盒蠟筆有 {a} 枝，其中 {b} 枝是新的，舊的有幾枝？', '枝', '其中一部分'),
    ('教室裡有 {a} 個小朋友，其中 {b} 個是男生，女生有幾個？', '個', '其中一部分'),
    ('{n}想要收集 {a} 張卡片，現在已經有 {b} 張，還差幾張？', '張', '還差幾個'),
    ('一本故事書有 {a} 頁，{n}已經看了 {b} 頁，還有幾頁沒看？', '頁', '還差幾個'),
    ('{n}跳繩跳了 {a} 下，{m}跳了 {b} 下，{m}比{n}少跳幾下？', '下', '比少'),
]
CHAIN_T = {
    '++': ['停車場有 {a} 輛車。\n開進來 {b} 輛，現在有 {} 輛。\n又開進來 {c} 輛，現在有 {} 輛。',
           '{n}有 {a} 顆彈珠。\n{m}送給{n} {b} 顆，現在有 {} 顆。\n阿嬤又送給{n} {c} 顆，現在有 {} 顆。'],
    '--': ['盤子裡本來有 {a} 顆糖果。\n{n}吃掉 {b} 顆，剩下 {} 顆。\n{m}又吃掉 {c} 顆，剩下 {} 顆。',
           '{n}有 {a} 元。\n買鉛筆花了 {b} 元，剩下 {} 元。\n買橡皮擦又花了 {c} 元，剩下 {} 元。'],
    '+-': ['公車上有 {a} 個人。\n到站後上車 {b} 個人，車上有 {} 個人。\n下一站下車 {c} 個人，車上還有 {} 個人。',
           '{n}有 {a} 元。\n媽媽給{n} {b} 元，現在有 {} 元。\n買一本書花了 {c} 元，剩下 {} 元。'],
    '-+': ['樹上有 {a} 隻小鳥。\n飛走了 {b} 隻，剩下 {} 隻。\n又飛來 {c} 隻，現在有 {} 隻。',
           '冰箱裡有 {a} 瓶牛奶。\n喝掉了 {b} 瓶，剩下 {} 瓶。\n媽媽又買了 {c} 瓶放進去，現在有 {} 瓶。'],
}


def build(b):
    ri, pick, sh, coin = b.ri, b.pick, b.sh, b.coin

    # ---------- 數字範圍 ----------
    def g_carry(op):      # 20 以內進位加法 / 退位減法
        while True:
            a, c = ri(2, 9), ri(2, 9)
            if a + c > 10:
                return (a, c) if op == '+' else (a + c, c)

    def g_20(op):         # 20 以內（含不進位）
        while True:
            if op == '+':
                a, c = ri(2, 15), ri(2, 9)
                if 10 < a + c <= 20: return a, c
            else:
                a, c = ri(11, 20), ri(2, 9)
                if a - c >= 1: return a, c

    def g_2d(op):         # 二位數加減（不進位、不退位）
        while True:
            k = ri(0, 2)
            if k == 0: a, c = ri(21, 89), ri(1, 8)
            elif k == 1: a, c = ri(2, 8) * 10, ri(1, 5) * 10
            else: a, c = ri(21, 79), ri(1, 5) * 10
            if op == '+' and a + c < 100 and (a % 10) + (c % 10) < 10: return a, c
            if op == '-' and a > c and (a % 10) >= (c % 10): return a, c

    def g_mix(op):
        return pick([g_carry, g_20, g_2d])(op)

    def g3_20(ops):
        while True:
            a, c, d = ri(3, 15), ri(2, 9), ri(2, 9)
            x = a + c if ops[0] == '+' else a - c
            y = x + d if ops[1] == '+' else x - d
            if 0 < x <= 20 and 0 <= y <= 20 and (x > 10 or y > 10): return a, c, d, x, y

    def g3_tens(ops):
        while True:
            a, c, d = ri(2, 8) * 10, ri(1, 4) * 10, ri(1, 4) * 10
            x = a + c if ops[0] == '+' else a - c
            y = x + d if ops[1] == '+' else x - d
            if 0 < x < 100 and 0 <= y < 100: return a, c, d, x, y

    def seqfill(seq, ks, pre='', post=''):
        return pre + '，'.join('{}' if i in ks else str(x) for i, x in enumerate(seq)) + post, [seq[i] for i in sorted(ks)]

    def swap(n):
        return (n % 10) * 10 + n // 10

    def tf_eq(u, expr, v, alt):   # 是非題：算式 = 數字，一半對一半錯
        ok = coin(); w = v if ok else pick([x for x in alt if x != v and x >= 0])
        b.tf(u, f'{expr} = {w}', ok)

    # =====================================================================
    # 1 100以內的數
    # =====================================================================
    u = b.unit('u1', '100以內的數', '數到100、十位和個位、比大小', lim=100)
    for n in b.sample(range(11, 100), 4):
        t, o = divmod(n, 10)
        b.fill(u, f'數一數，是多少？{{{{tens:{t}:{o}}}}}{t} 個十和 {o} 個一，是 {{}}', [n])
    for _ in range(3):
        e = pick(['🍬', '🍪', '🖍️', '🍓']); t, o = ri(1, 5), ri(0, 9)
        b.fill(u, f'一包有 10 個。{{{{packs:{e}:{t}:{o}}}}}一共有 {{}} 個', [t * 10 + o])
    for n in b.sample(range(10, 100), 4):
        b.fill(u, f'{n} 是 {{}} 個十和 {{}} 個一', [n // 10, n % 10])
    for n in b.sample(range(10, 100), 3):
        b.fill(u, f'{n} 的十位數字是 {{}}，個位數字是 {{}}', [n // 10, n % 10])
    t, o = ri(1, 9), ri(1, 9); b.fill(u, f'十位是 {t}、個位是 {o} 的數是 {{}}', [t * 10 + o])
    t = ri(1, 9); b.fill(u, f'十位是 {t}、個位是 0 的數是 {{}}', [t * 10])
    t = ri(4, 10); b.fill(u, f'{t} 個十是 {{}}', [t * 10])
    t = ri(3, 9); b.fill(u, f'{t} 個十和 10 個一，合起來是 {{}}', [(t + 1) * 10])
    for _ in range(3):
        s = ri(20, 96); seq = list(range(s, s + 5)); k = ri(1, 4)
        t, a = seqfill(seq, [k], '接著數：'); b.fill(u, t, a)
    s = ri(24, 99); seq = list(range(s, s - 5, -1)); t, a = seqfill(seq, [2], '倒著數：'); b.fill(u, t, a)
    s = ri(1, 6) * 10; seq = [s + 10 * i for i in range(5)]; t, a = seqfill(seq, [2, 4], '10 個 10 個數：'); b.fill(u, t, a)
    s = ri(2, 16) * 5; seq = [s + 5 * i for i in range(5)]; t, a = seqfill(seq, [ri(2, 4)], '5 個 5 個數：'); b.fill(u, t, a)
    s = ri(10, 45) * 2; seq = [s + 2 * i for i in range(5)]; t, a = seqfill(seq, [ri(2, 4)], '2 個 2 個數：'); b.fill(u, t, a)
    s = ri(1, 9) + 10 * ri(0, 5); seq = [s + 10 * i for i in range(5)]; t, a = seqfill(seq, [ri(2, 4)], '10 個 10 個數：'); b.fill(u, t, a)
    n = ri(1, 9) * 10 + 9 if coin() else ri(10, 98); b.fill(u, f'{n} 的後一個數是 {{}}', [n + 1])
    n = ri(2, 10) * 10 if coin() else ri(11, 99); b.fill(u, f'{n} 的前一個數是 {{}}', [n - 1])
    n = ri(11, 98); b.fill(u, f'比 {n} 多 1 的數是 {{}}，比 {n} 少 1 的數是 {{}}', [n + 1, n - 1])
    n = ri(10, 89); b.fill(u, f'比 {n} 多 10 的數是 {{}}', [n + 10])
    n = ri(20, 99); b.fill(u, f'比 {n} 少 10 的數是 {{}}', [n - 10])
    n = ri(10, 97); b.fill(u, f'介於 {n} 和 {n + 2} 中間的數是 {{}}', [n + 1])
    for _ in range(3):
        start = ri(1, 7) * 10 + 1
        A, B_ = b.sample(range(start, start + 30), 2)
        b.fill(u, f'這是百數表的一部分。{{{{hgrid:{start}:3:{A}=A,{B_}=B}}}}A 是 {{}}，B 是 {{}}', [A, B_])
    n = ri(11, 89); w = pick(['下', '上'])
    right = n + 10 if w == '下' else n - 10
    b.choice(u, f'百數表裡，{n} 正{w}方的數是哪一個？', str(right), [str(n + 1), str(n - 10 if w == '下' else n + 10)])
    s = ri(1, 5) * 10; A = pick([x for x in range(s + 1, s + 20) if x % 5])
    b.fill(u, f'數線上的 A 是多少？{{{{nline:{s}:{s + 20}:5:A={A}}}}}A 是 {{}}', [A])
    s = ri(1, 5) * 10; A, B_ = sorted(b.sample([x for x in range(s + 1, s + 20) if x % 5], 2))
    b.fill(u, f'數線上的 A 和 B 是多少？{{{{nline:{s}:{s + 20}:5:A={A},B={B_}}}}}A 是 {{}}，B 是 {{}}', [A, B_])
    for kind in ['swap', 'near', 'eq', 'swap', 'tens']:
        x = ri(12, 98)
        if kind == 'swap': y = swap(x) if x % 10 else x + 1
        elif kind == 'near': y = x + pick([-2, -1, 1, 2])
        elif kind == 'eq': y = x if coin() else x + pick([-10, 10])
        else: y = x + pick([-10, 10])
        y = max(10, min(100, y))
        if coin(): x, y = y, x
        b.cmp(u, f'比大小：{x} ○ {y}，○ 裡要填什麼？', x, y)
    for big in [True, False]:
        x = ri(30, 95) if big else ri(12, 60)
        cands = [swap(x), x - 1, x - 2, x - 10, x - 3, x - 11] if big else [swap(x), x + 1, x + 2, x + 10, x + 3, x + 11]
        cands = [c for c in cands if 10 <= c <= 100 and ((c < x) if big else (c > x))]
        b.choice(u, f'哪一個數最{"大" if big else "小"}？', str(x), b.wrongs(str(x), [str(c) for c in cands], 3))
    x = ri(12, 98)
    while x % 10 == 0 or x // 10 == x % 10: x = ri(12, 98)
    rest = [c for c in b.sample(range(10, 100), 6) if c not in (x, swap(x))][:2]
    b.order_nums(u, '從小排到大，依序點一點', [x, swap(x)] + rest)
    ns = b.sample(range(20, 100), 3)
    b.order_nums(u, '從大排到小，依序點一點', ns + [100 if coin() else ri(10, 19)], desc=True)
    x = ri(12, 98)
    while x % 10 == 0: x = ri(12, 98)
    b.tf(u, f'{x} 和 {swap(x)} 一樣大。', x == swap(x))
    t = ri(1, 10); ok = coin(); b.tf(u, f'{t} 個十是 {t * 10 if ok else t if t < 10 else 10}。', ok or t == 10 and False)
    n = ri(19, 99); ok = coin(); m = n + 1 if ok else pick([n - 1, n + 10])
    b.tf(u, f'{n} 的後一個數是 {m}。', ok)
    n = ri(12, 98)
    while n % 10 == n // 10: n = ri(12, 98)
    ok = coin(); b.tf(u, f'{n} 的十位數字是 {n // 10 if ok else n % 10}。', ok)
    x = ri(12, 98)
    while x % 10 == 0 or x // 10 == x % 10: x = ri(12, 98)
    z = ri(1, 9) * 10
    while z in (x, swap(x)): z = ri(1, 9) * 10
    pairs = [(f'{{{{tens:{n // 10}:{n % 10}}}}}', n) for n in [x, swap(x), z]]
    b.match(u, '連連看：圖和數配一配', b.sh(pairs))
    lo = ri(2, 8) * 10
    b.choice(u, f'哪一個數比 {lo} 大，又比 {lo + 10} 小？', str(ri(lo + 1, lo + 9)), [str(lo - ri(1, 5)), str(lo + 10 + ri(1, 5)), str(lo + 10)])

    # =====================================================================
    # 2 長度
    # =====================================================================
    u = b.unit('u2', '長度', '用一樣的單位量長度、比長短、長度加減', lim=20)
    for n, c in zip(b.sample(range(2, 11), 4), COLORS):
        b.fill(u, f'紙條有幾格長？{{{{gridbar:{n}:{c}:10}}}}有 {{}} 格長', [n])
    for _ in range(3):
        x, y = b.sample(range(2, 11), 2)
        L, S = ('紅色', '藍色') if x > y else ('藍色', '紅色')
        b.fill(u, f'紅色{{{{gridbar:{x}:#f28b82:10}}}}藍色{{{{gridbar:{y}:#8ab4f8:10}}}}{L}比{S}長 {{}} 格', [abs(x - y)])
    for _ in range(2):
        x, y = ri(2, 7), ri(2, 7)
        b.fill(u, f'把紅色和藍色接起來，一共有幾格長？紅色{{{{gridbar:{x}:#f28b82:10}}}}藍色{{{{gridbar:{y}:#8ab4f8:10}}}}一共 {{}} 格長', [x + y])
    for n in b.sample(range(2, 9), 2):
        b.fill(u, f'鉛筆有幾個迴紋針長？{{{{measure:{n}}}}}大約 {{}} 個迴紋針長', [n])
    x, y = ri(6, 10), ri(2, 4)
    b.choice_fixed(u, f'用橡皮擦量書桌，有 {x} 個橡皮擦長；用鉛筆量，只有 {y} 枝鉛筆長。為什麼數字不一樣？',
                   ['橡皮擦和鉛筆一樣長', '鉛筆比橡皮擦長，量到的數字比較少', '書桌變短了'], 1)
    p, q = b.sample(['小明', '小美', '〈主角〉', '哥哥', '妹妹'], 2); t1, t2 = b.sample(['迴紋針', '橡皮擦', '鉛筆', '手掌'], 2)
    b.choice_fixed(u, f'{p}用{t1}量，{q}用{t2}量，兩個人量到的數字可以直接比長短嗎？', ['可以', '不可以，要用一樣的東西量'], 1)
    A, B_ = b.sample(['桌子', '椅子', '書櫃', '門', '窗戶'], 2); R0 = pick(['繩子', '竹竿', '紙條'])
    b.choice_fixed(u, f'{A}比{R0}長，{B_}比{R0}短，{A}和{B_}哪一個比較長？', [A, B_, '一樣長'], 0) if coin() else \
        b.choice_fixed(u, f'{B_}比{R0}短，{A}比{R0}長，{A}和{B_}哪一個比較長？', [A, B_, '一樣長'], 0)
    c3 = b.sample(['紅筆', '藍筆', '綠筆', '黃筆'], 3); w = pick(['長', '短'])
    b.choice_fixed(u, f'{c3[0]}比{c3[1]}長，{c3[1]}比{c3[2]}長，哪一枝最{w}？', c3, 0 if w == '長' else 2)
    p3 = b.sample(['爸爸', '哥哥', '〈主角〉', '媽媽', '姊姊'], 3); w = pick(['矮', '高'])
    b.choice_fixed(u, f'{p3[1]}比{p3[0]}矮，{p3[2]}比{p3[1]}矮，誰最{w}？', p3, 2 if w == '矮' else 0)
    b.choice_fixed(u, '桌子和門沒辦法搬到一起，要怎麼比哪一個比較長？', ['用一條繩子分別量一量', '隨便猜一猜', '不能比'], 0)
    ls = b.sample(range(2, 10), 3)
    b.choice_fixed(u, '用一樣的方格量，哪一條最短？', [f'{{{{gridbar:{l}:{c}:9}}}}' for l, c in zip(ls, ['#f28b82', '#81c995', '#fdd663'])], ls.index(min(ls)), col=True)
    ls = b.sample(range(2, 10), 3)
    b.order(u, '從長排到短，依序點一點', [(l, f'{{{{gridbar:{l}:{c}:9}}}}') for l, c in zip(ls, COLORS)], desc=True)
    b.tf(u, '量長度的時候，要從東西的一端開始，中間不可以有縫。', True)
    b.tf(u, '用大迴紋針量和用小迴紋針量，同一枝鉛筆量到的數字一定一樣。', False)
    x, y = b.sample(range(2, 10), 2); w = pick(['長', '短'])
    b.tf(u, f'{{{{bar:{x}:#f28b82}}}}{{{{bar:{y}:#8ab4f8}}}}紅色比藍色{w}。', (x > y) == (w == '長'))
    n = ri(3, 9); p = pick(['小華', '小明', '〈主角〉'])
    b.fill(u, f'{p}用鉛筆盒量桌子，量了 {n} 個鉛筆盒，還多出一點點。桌子大約是 {{}} 個鉛筆盒長多一點。', [n])
    LEN_ADD = [('紅色緞帶長 {a} 格，藍色緞帶長 {b} 格，兩條接起來一共長幾格？', '格', '接起來'),
               ('{n}的鉛筆有 {a} 個迴紋針長，{m}的鉛筆比{n}的長 {b} 個迴紋針，{m}的鉛筆有幾個迴紋針長？', '個', '比多（求多的）')]
    LEN_SUB = [('一條繩子長 {a} 格，剪掉 {b} 格，還剩幾格？', '格', '拿走'),
               ('黃色紙條長 {a} 格，綠色紙條長 {b} 格，黃色紙條比綠色紙條長幾格？', '格', '比多少')]
    g_len = lambda op: (lambda a, c: (a, c) if op == '+' else (a + c, c))(ri(3, 9), ri(2, 8))
    for t in LEN_ADD: b.story_write(u, t, '+', g_len)
    for t in LEN_SUB: b.story_write(u, t, '-', g_len)

    # =====================================================================
    # 3 20以內的加法（進位）
    # =====================================================================
    u = b.unit('u3', '20以內的加法', '湊十、進位加法、看題目列算式', lim=20)
    big_first = lambda: (lambda p: (max(p), min(p)))(g_carry('+'))
    for a, c in b.distinct(big_first, 3):
        b.fill(u, f'看十格框算算看：{{{{tenframe:{a}:{c}}}}}{a} + {c} = {{}}', [a + c])
    for a, c in b.distinct(big_first, 3):
        need = 10 - a
        b.fill(u, f'用湊十算 {a} + {c}：\n把 {c} 分成 {need} 和 {{}}，\n{a} + {need} = 10，\n10 + {{}} = {{}}', [c - need, c - need, a + c])
    for n in b.sample(range(1, 10), 2):
        b.fill(u, f'10 + {n} = {{}}', [10 + n], big=True)
    for a, c in b.distinct(lambda: g_carry('+'), 10):
        b.fill(u, f'{a} + {c} = {{}}', [a + c], big=True)
    for a, c in b.distinct(lambda: g_carry('+'), 3):
        b.fill(u, f'{a} + {{}} = {a + c}', [c], big=True)
    a, c = g_carry('+'); b.fill(u, f'{{}} + {c} = {a + c}', [a], big=True)
    a, c = g_carry('+')
    if coin(): b.tf(u, f'{a} + {c} = {c} + {a}', True)
    else: b.tf(u, f'{a} + {c} = {c} + {a + pick([-1, 1])}', False)
    a, c = g_carry('+'); tf_eq(u, f'{a} + {c}', a + c, [a + c - 1, a + c + 1, a + c - 10])
    s = ri(11, 17); a = ri(s - 9, 9)
    wr = [f'{x} + {y - x}' for y in (s - 1, s + 1) for x in range(max(2, y - 9), 10) if 2 <= y - x <= 9]
    b.choice(u, f'哪一題的答案是 {s}？', f'{a} + {s - a}', b.wrongs('', wr, 2))
    a, c = g_carry('+'); s = a + c
    alt = [x for x in range(max(2, s - 9), 10) if x not in (a, c) and 2 <= s - x <= 9]
    if not alt: a, c, s, alt = 9, 5, 14, [8, 7, 6]
    x = pick(alt)
    wr = [f'{p} + {y - p}' for y in (s - 1, s + 1) for p in range(max(2, y - 9), 10) if 2 <= y - p <= 9]
    b.choice(u, f'哪一個算式的答案和 {a} + {c} 一樣？', f'{x} + {s - x}', b.wrongs('', wr, 2))
    ps = b.distinct(lambda: g_carry('+'), 4, key=lambda p: p[0] + p[1])
    b.match(u, '連連看：算式和答案', [(f'{a} + {c}', a + c) for a, c in ps])
    a, c = g_carry('+'); r = a + c + pick([-1, 0, 1]); b.cmp(u, f'比大小：{a} + {c} ○ {r}', a + c, r)
    a, c = g_carry('+')
    if coin(): b.cmp(u, f'比大小：{a} + {c} ○ {c} + {a}', 1, 1)
    else:
        x, y = g_carry('+'); b.cmp(u, f'比大小：{a} + {c} ○ {x} + {y}', a + c, x + y)
    a, c = g_carry('+'); r = a + c + pick([-1, 1, 2]); b.cmp(u, f'比大小：{a} + {c} ○ {r}', a + c, r)
    a, c = g_carry('+'); e = pick(['🐥', '🐟']); un = '隻' if e == '🐥' else '條'
    b.fill(u, f'{{{{pics:{e}:{a}}}}} 和 {{{{pics:{e}:{c}}}}} 合起來，一共有 {{}} {un}', [a + c])
    for t in ADD_T: b.story_write(u, t, '+', g_carry)
    for _ in range(3): b.story_pick(u, ADD_T, '+', g_carry)
    for t in CHAIN_T['++']: b.chain(u, t, '++', g3_20)

    # =====================================================================
    # 4 圖形與形體
    # =====================================================================
    u = b.unit('u4', '圖形與形體', '立體形體、堆積木、圖形拼排與規律', lim=20)
    SOL = [('ball', '球'), ('cyl', '圓柱'), ('cube', '正方體'), ('box', '長方體')]
    for key, name in SOL:
        others = [k for k, _ in SOL if k != key]
        opts = sh([key] + b.sample(others, 2))
        b.choice_fixed(u, f'哪一個是{name}？', [f'{{{{solid:{k}}}}}' for k in opts], opts.index(key))
    b.match(u, '連連看：東西的形狀像哪一個？', [(pick(['⚽', '🏀', '🍊']), '{{solid:ball}}'), (pick(['🥫', '🧻']), '{{solid:cyl}}'),
                                         ('🎲', '{{solid:cube}}'), (pick(['📦', '🎁']), '{{solid:box}}')])
    b.choice(u, '哪一個放在斜坡上最容易滾下去？', '{{solid:ball}}', ['{{solid:cube}}', '{{solid:box}}'])
    b.choice(u, '哪一個可以疊得最穩、最高？', '{{solid:cube}}', ['{{solid:ball}}', '{{solid:cyl}}'])
    b.choice(u, '用哪一個的底面描下來，會描出圓形？', '{{solid:cyl}}', ['{{solid:cube}}', '{{solid:box}}'])
    b.choice(u, '正方體的每一面都是什麼形狀？', '正方形', ['圓形', '三角形'])
    b.tf(u, '圓柱躺下來可以滾動。', True)
    b.tf(u, '球有平平的面。', False)
    k = pick([6, 6, 4, 5]); b.tf(u, f'長方體有 {k} 個面。', k == 6)
    for _ in range(4):
        hs = [ri(1, 4) for _ in range(ri(2, 4))]
        b.fill(u, f'一共有幾個積木？{{{{cubes:{",".join(map(str, hs))}}}}}有 {{}} 個', [sum(hs)])
    while True:
        h1 = [ri(1, 3) for _ in range(ri(2, 3))]; h2 = [ri(1, 3) for _ in range(ri(2, 3))]
        if sum(h1) != sum(h2): break
    b.choice_fixed(u, '哪一堆積木比較多？', [f'{{{{cubes:{",".join(map(str, h1))}}}}}', f'{{{{cubes:{",".join(map(str, h2))}}}}}'], 0 if sum(h1) > sum(h2) else 1)
    FIG = {'house': {'triangle': 1, 'square': 2, 'rect': 1, 'circle': 1},
           'rocket': {'triangle': 3, 'rect': 1, 'circle': 2},
           'robot': {'triangle': 1, 'square': 1, 'rect': 5, 'circle': 2}}
    NM = {'triangle': '三角形', 'circle': '圓形', 'rect': '長方形', 'square': '正方形'}
    for _ in range(3):
        fig = pick(list(FIG)); kinds = b.sample(list(FIG[fig]), 2)
        b.fill(u, f'這個圖用了幾個{NM[kinds[0]]}、幾個{NM[kinds[1]]}？{{{{fig:{fig}}}}}{NM[kinds[0]]} {{}} 個，{NM[kinds[1]]} {{}} 個',
               [FIG[fig][kinds[0]], FIG[fig][kinds[1]]])
    b.choice(u, '一張正方形的紙 {{shape:square}} 從一個角剪到對面的角，會變成 2 個什麼形狀？', '三角形', ['圓形', '正方形'])
    b.tf(u, '4 個一樣大的小正方形，可以拼成 1 個大正方形。', True)
    ok = coin(); b.tf(u, f'2 個一樣大的正方形並排，可以拼成 1 個{"長方形" if ok else "三角形"}。', ok)
    for kind in ['ab', 'aab', 'abb']:
        A, B_, C = b.sample(['circle', 'square', 'triangle', 'rect'], 3)
        unit_ = {'ab': [A, B_], 'aab': [A, A, B_], 'abb': [A, B_, B_]}[kind]
        n = ri(len(unit_) + 2, len(unit_) * 2 + 1)
        seq = [unit_[i % len(unit_)] for i in range(n)]; nxt = unit_[n % len(unit_)]
        opts = sh([nxt] + [x for x in (A, B_, C) if x != nxt][:2])
        b.choice_fixed(u, f'照規律，下一個是哪一個圖形？{{{{shapes:{",".join(seq)}}}}}', [f'{{{{shape:{k}}}}}' for k in opts], opts.index(nxt))
    S2 = b.sample([('三角形', 3), ('長方形', 4), ('正方形', 4)], 2); w = pick(['個角', '條邊'])
    b.fill(u, f'{S2[0][0]}有 {{}} {w}，{S2[1][0]}有 {{}} {w}。', [S2[0][1], S2[1][1]])
    n = ri(2, 5); rest = [pick(['rect', 'triangle', 'circle']) for _ in range(ri(3, 4))]
    b.fill(u, f'有幾個正方形？{{{{shapes:{",".join(sh(["square"] * n + rest))}}}}}有 {{}} 個', [n])

    # =====================================================================
    # 5 20以內的減法（退位）
    # =====================================================================
    u = b.unit('u5', '20以內的減法', '退位減法、加減關係、看題目列算式', lim=20)
    for _ in range(2):
        o = ri(1, 8); a = 10 + o; c = ri(o + 1, 9)
        b.fill(u, f'{{{{tenframe:10:{o}}}}}有 {a} 個，拿走 {c} 個，剩下 {{}} 個。', [a - c])
    for a, c in b.distinct(lambda: g_carry('-'), 3):
        b.fill(u, f'用「先拿十」算 {a} - {c}：\n先算 10 - {c} = {{}}，\n再加上 {a - 10}，答案是 {{}}', [10 - c, a - c])
    for a, c in b.distinct(lambda: g_carry('-'), 2):
        o = a - 10
        b.fill(u, f'用「連減」算 {a} - {c}：\n先減 {o} 得到 10，再減 {{}}，答案是 {{}}', [c - o, a - c])
    for a, c in b.distinct(lambda: g_carry('-'), 10):
        b.fill(u, f'{a} - {c} = {{}}', [a - c], big=True)
    a, c = g_carry('-'); b.fill(u, f'{a} - {{}} = {a - c}', [c], big=True)
    a, c = g_carry('-'); b.fill(u, f'{{}} - {c} = {a - c}', [a], big=True)
    x, y = g_carry('+'); b.fill(u, f'因為 {x} + {y} = {x + y}，所以 {x + y} - {y} = {{}}，{x + y} - {x} = {{}}', [x, y])
    x, y = g_carry('+'); b.fill(u, f'因為 {x} + {y} = {x + y}，所以 {x + y} - {y} = {{}}', [x])
    for _ in range(2):
        a, c = g_carry('-'); tf_eq(u, f'{a} - {c}', a - c, [a - c - 1, a - c + 1, a - c + 10])
    d = ri(2, 9); a = ri(max(11, d + 2), min(18, d + 9))
    wr = [f'{x} - {x - y}' for y in (d - 1, d + 1) for x in range(11, 19) if 2 <= x - y <= 9]
    b.choice(u, f'哪一題的答案是 {d}？', f'{a} - {a - d}', b.wrongs('', wr, 2))
    ps = b.distinct(lambda: g_carry('-'), 4, key=lambda p: p[0] - p[1])
    b.match(u, '連連看：算式和答案', [(f'{a} - {c}', a - c) for a, c in ps])
    a, c = g_carry('-'); r = a - c + pick([-1, 0, 1]); b.cmp(u, f'比大小：{a} - {c} ○ {r}', a - c, r)
    a, c = g_carry('-'); x, y = g_carry('-')
    if coin(): x, y = (lambda d: (lambda xx: (xx, xx - d))(ri(max(11, d + 2), min(18, d + 9))))(a - c)
    b.cmp(u, f'比大小：{a} - {c} ○ {x} - {y}', a - c, x - y)
    a, c = g_carry('-'); b.fill(u, f'{{{{pics:🎈:{a}}}}}{a} 個氣球破了 {c} 個，還剩 {{}} 個。', [a - c])
    x = ri(9, 14); y = ri(3, x - 1)
    b.fill(u, f'{{{{pics:🐰:{x}}}}}{{{{pics:🥕:{y}}}}}兔子比紅蘿蔔多 {{}} 個。', [x - y])
    for t in SUB_T: b.story_write(u, t, '-', g_carry)
    for _ in range(3): b.story_pick(u, SUB_T, '-', g_carry)
    for t in CHAIN_T['--']: b.chain(u, t, '--', g3_20)

    # =====================================================================
    # 6 二位數的加減
    # =====================================================================
    u = b.unit('u6', '二位數的加減', '整十的加減、二位數加減一位數（不進位、不退位）', lim=100)
    for _ in range(3):
        x = ri(1, 8); y = ri(1, 9 - x); b.fill(u, f'{x * 10} + {y * 10} = {{}}', [(x + y) * 10], big=True)
    for _ in range(3):
        x = ri(3, 9); y = ri(1, x - 1); b.fill(u, f'{x * 10} - {y * 10} = {{}}', [(x - y) * 10], big=True)
    t = ri(1, 6); k = ri(1, 9 - t); b.fill(u, f'{{{{tens:{t}:0}}}}{t} 個十加 {k} 個十，是 {{}} 個十，就是 {{}}', [t + k, (t + k) * 10])
    t, o = ri(2, 8), ri(1, 7); k = ri(1, 9 - o); b.fill(u, f'{{{{tens:{t}:{o}}}}}{t * 10 + o} 再加 {k} 個一，是 {{}}', [t * 10 + o + k])
    t, o = ri(2, 8), ri(2, 9); k = ri(1, o); b.fill(u, f'{{{{tens:{t}:{o}}}}}{t * 10 + o} 拿走 {k} 個一，是 {{}}', [t * 10 + o - k])
    t, o = ri(1, 6), ri(1, 9); k = ri(1, 8 - t) if t < 8 else 1; b.fill(u, f'{{{{tens:{t}:{o}}}}}{t * 10 + o} 再加 {k} 個十，是 {{}}', [(t + k) * 10 + o])
    for _ in range(4):
        a = ri(2, 9) * 10 + ri(0, 8); c = ri(1, 9 - a % 10); b.fill(u, f'{a} + {c} = {{}}', [a + c], big=True)
    for _ in range(4):
        a = ri(2, 9) * 10 + ri(2, 9); c = ri(1, a % 10); b.fill(u, f'{a} - {c} = {{}}', [a - c], big=True)
    for op in '+-+-':
        if op == '+': a = ri(11, 69); c = ri(1, (99 - a) // 10) * 10
        else: a = ri(31, 99); c = ri(1, a // 10 - 1) * 10
        b.fill(u, f'{a} {op} {c} = {{}}', [a + c if op == '+' else a - c], big=True)
    t = ri(2, 9) * 10; k = ri(1, 9); b.fill(u, f'{t} + {{}} = {t + k}', [k], big=True)
    t = ri(2, 9) * 10; k = ri(1, 9); b.fill(u, f'{t + k} - {{}} = {t}', [k], big=True)
    a = ri(2, 8) * 10 + ri(1, 5); c = ri(1, 9 - a % 10); ok = coin()
    w = a + c if ok else pick([x for x in (a + c * 10, a + c + 10) if x < 100])
    b.tf(u, f'{a} + {c} = {w}', ok)
    x = ri(1, 8); y = ri(1, 9 - x); tf_eq(u, f'{x * 10} + {y * 10}', (x + y) * 10, [(x + y) * 10 + 10, (x + y) * 10 - 10, x + y])
    t, o = ri(2, 8), ri(1, 9)
    b.choice(u, f'哪一題的答案是 {t * 10 + o}？', f'{t * 10} + {o}', [f'{t} + {o}', f'{(t + 1) * 10} - {o}'])
    pairs, seen = [], set()
    for op in '+-+-':
        while True:
            a, c = g_2d(op); v = a + c if op == '+' else a - c
            if v not in seen: break
        seen.add(v); pairs.append((f'{a} {op} {c}', v))
    b.match(u, '連連看：算式和答案', pairs)
    a, c = g_2d('+'); r = (a + c) // 10 * 10 + pick([0, 10]); b.cmp(u, f'比大小：{a} + {c} ○ {r}', a + c, r)
    a, c = g_2d('-'); r = (a - c) // 10 * 10 + pick([0, 10]); b.cmp(u, f'比大小：{a} - {c} ○ {r}', a - c, r)
    TD_ADD = [('一盒鉛筆有 10 枝，{n}有 {a} 枝，又買了 {b} 枝，現在有幾枝？', '枝', '添加'),
              ('{n}有 {a} 元，阿嬤又給{n} {b} 元，{n}現在有幾元？', '元', '添加'),
              ('一年一班有 {a} 本故事書，一年二班有 {b} 本，兩班一共有幾本？', '本', '合起來'),
              ('{n}收集了 {a} 張卡片，{m}比{n}多 {b} 張，{m}收集了幾張？', '張', '比多（求多的）')]
    TD_SUB = [('圖書館有 {a} 本繪本，借出去 {b} 本，還剩幾本？', '本', '拿走'),
              ('{n}有 {a} 元，買玩具花了 {b} 元，還剩幾元？', '元', '拿走'),
              ('果園裡有 {a} 棵蘋果樹，{b} 棵橘子樹，蘋果樹比橘子樹多幾棵？', '棵', '比多少'),
              ('一桶有 {a} 顆球，其中 {b} 顆是藍色的，其他顏色的有幾顆？', '顆', '其中一部分')]
    for t in TD_ADD: b.story_write(u, t, '+', g_2d)
    for t in TD_SUB: b.story_write(u, t, '-', g_2d)
    for _ in range(4): b.story_judge(u, {'+': TD_ADD, '-': TD_SUB}, '?', g_2d)
    b.chain(u, CHAIN_T['+-'][1], '+-', g3_tens)
    b.chain(u, '圖書館有 {a} 本書。\n借出去 {b} 本，剩下 {} 本。\n又買了 {c} 本新書，現在有 {} 本。', '-+', g3_tens)

    # =====================================================================
    # 7 認識錢幣
    # =====================================================================
    u = b.unit('u7', '認識錢幣', '1元、5元、10元、50元、100元，數錢、換錢、付錢、找錢', lim=200)
    for v in sh([1, 5, 10, 50, 100]):
        wr = [x for x in [1, 5, 10, 50, 100] if x != v]
        b.choice(u, f'這是幾元？{{{{coins:{v}}}}}', f'{v} 元', [f'{x} 元' for x in b.sample(wr, 2)])
    for _ in range(6):
        while True:
            lst = [pick([1, 1, 5, 5, 10, 10, 10, 50, 100]) for _ in range(ri(2, 6))]
            if lst.count(100) <= 1 and lst.count(50) <= 2 and sum(lst) <= 200: break
        b.fill(u, f'一共是多少錢？{{{{coins:{cs(lst)}}}}}一共 {{}} 元', [sum(lst)])
    EX = [(10, 1), (10, 5), (50, 10), (5, 1), (100, 10), (100, 50), (50, 5)]
    for big, small in b.sample(EX, 4):
        b.fill(u, f'1 {"張" if big == 100 else "個"} {big} 元可以換 {{}} 個 {small} 元。', [big // small])
    big = pick([100, 50, 10]); s1, s2 = {100: (50, 10), 50: (10, 5), 10: (5, 1)}[big]
    b.fill(u, f'1 {"張" if big == 100 else "個"} {big} 元可以換 {{}} 個 {s1} 元，也可以換 {{}} 個 {s2} 元。', [big // s1, big // s2])

    def other_ways(price, n):   # 同樣錢數、比較多個錢幣的拿法
        base = greedy(price); outs = []
        BREAK = {100: [50, 50], 50: [10] * 5, 10: [5, 5], 5: [1] * 5}
        for _ in range(60):
            cur = list(base)
            for _ in range(ri(1, 2)):
                cands = [c for c in cur if c in BREAK]
                if not cands: break
                c = pick(cands); cur.remove(c); cur += BREAK[c]
            key = cs(cur)
            if key != cs(base) and key not in outs and len(cur) <= 10: outs.append(key)
            if len(outs) >= n: break
        return outs

    for _ in range(3):
        price = ri(12, 98)
        while len(greedy(price)) > 7: price = ri(12, 98)
        right = cs(greedy(price))
        wr = []
        for d in b.sample([-5, -4, -2, -1, 1, 2, 4, 5, 9, 10], 6):
            g = greedy(price + d)
            if price + d > 0 and len(g) <= 7: wr.append(cs(g))
        opts = sh([right] + b.wrongs(right, wr, 2))
        b.choice_fixed(u, f'一個東西 {price} 元，哪一組錢剛好可以付？', [f'{{{{coins:{c}}}}}' for c in opts], opts.index(right), col=True)
    for _ in range(2):
        while True:
            price = ri(11, 99); ow = other_ways(price, 2)
            if len(ow) == 2 and len(greedy(price)) <= 6: break
        right = cs(greedy(price)); opts = sh([right] + ow)
        b.choice_fixed(u, f'付 {price} 元，用最少個錢幣的是哪一組？', [f'{{{{coins:{c}}}}}' for c in opts], opts.index(right), col=True)
    for _ in range(2):
        while True:
            l1 = [pick([1, 5, 10]) for _ in range(ri(2, 5))]; l2 = [pick([1, 5, 10, 50]) for _ in range(ri(1, 5))]
            if sum(l1) != sum(l2) and sum(l2) <= 100: break
        if coin(): l1, l2 = l2, l1
        b.choice_fixed(u, '哪一邊的錢比較多？', [f'{{{{coins:{cs(l1)}}}}}', f'{{{{coins:{cs(l2)}}}}}'], 0 if sum(l1) > sum(l2) else 1, col=True)
    for _ in range(2):
        lst = [pick([1, 5, 10, 10, 50]) for _ in range(ri(2, 4))]; tot = sum(lst)
        item, un = pick([('球', '顆'), ('書', '本'), ('玩具車', '台'), ('筆記本', '本')])
        price = tot + pick([-5, -2, -1, 0, 1, 2, 5]) if tot > 5 else tot + pick([1, 2, 0])
        b.tf(u, f'〈主角〉有 {{{{coins:{cs(lst)}}}}}，夠買一{un} {price} 元的{item}。', tot >= price)
    big, small = pick([(5, 1), (10, 5), (10, 1), (50, 10)]); k = big // small; ok = coin(); kk = k if ok else k + pick([-1, 1])
    b.tf(u, f'{kk} 個 {small} 元和 1 個 {big} 元一樣多。', kk == k)
    for P in [10, 50, 20, 100]:
        x = ri(P // 2, P - 1) if P <= 20 else ri(P // 10 // 2, P // 10 - 1) * 10 + (0 if P == 100 else pick([0, 5]))
        item = pick({10: ['橡皮擦', '貼紙'], 50: ['筆記本', '色筆'], 20: ['鉛筆', '尺'], 100: ['便當', '故事書']}[P])
        b.fill(u, f'拿 {P} 元買 {x} 元的{item}，可以找回 {{}} 元。', [P - x])
    MONEY_ADD = [('一枝鉛筆 {a} 元，一個橡皮擦 {b} 元，兩樣一起買要付幾元？', '元', '合起來'),
                 ('{n}有 {a} 元，爸爸又給{n} {b} 元，{n}現在有幾元？', '元', '添加'),
                 ('一個麵包 {a} 元，一瓶牛奶比麵包貴 {b} 元，一瓶牛奶幾元？', '元', '比多（求多的）')]
    MONEY_SUB = [('{n}有 {a} 元，買一個 {b} 元的玩具後，還剩幾元？', '元', '拿走'),
                 ('一本書 {a} 元，一枝筆 {b} 元，書比筆貴幾元？', '元', '比多少'),
                 ('一盒蠟筆 {a} 元，{n}已經存了 {b} 元，還差幾元才夠買？', '元', '還差幾個')]
    g_money = lambda op: pick([g_carry, g_2d])(op)
    for t in MONEY_ADD: b.story_write(u, t, '+', g_money)
    for t in MONEY_SUB: b.story_write(u, t, '-', g_money)
    b.chain(u, CHAIN_T['+-'][1], '+-', g3_tens)
    b.chain(u, CHAIN_T['--'][1], '--', g3_tens)

    # =====================================================================
    # 8 時間與日期
    # =====================================================================
    u = b.unit('u8', '時間與日期', '月曆、星期、昨天今天明天、上午下午、整點半點', lim=31)
    m = ri(1, 12); b.fill(u, f'看月曆回答：{{{{cal:{YEAR}:{m}:}}}}{m} 月有 {{}} 天。', [mdays(m)])
    m = ri(1, 12); d = ri(1, mdays(m)); w = wday(m, d)
    b.choice(u, f'看月曆回答：{{{{cal:{YEAR}:{m}:{d}}}}}{m} 月 {d} 日是星期幾？', f'星期{WK[w]}', [f'星期{WK[(w + k) % 7]}' for k in b.sample([1, 6, 2, 5], 2)])
    m = ri(1, 12); k = ri(0, 6)
    b.fill(u, f'看月曆回答：{{{{cal:{YEAR}:{m}:}}}}{m} 月有 {{}} 個星期{WK[k]}。', [sum(1 for d in range(1, mdays(m) + 1) if wday(m, d) == k)])
    m = ri(1, 12); d = ri(1, mdays(m) - 7)
    b.fill(u, f'看月曆回答：{{{{cal:{YEAR}:{m}:{d}}}}}{m} 月 {d} 日再過 7 天，是 {m} 月 {{}} 日。', [d + 7])
    m = ri(1, 12); d = ri(2, mdays(m) - 1); w = pick(['前', '後'])
    b.fill(u, f'看月曆回答：{{{{cal:{YEAR}:{m}:{d}}}}}圈起來的是 {m} 月 {{}} 日，它的{w}一天是 {m} 月 {{}} 日。', [d, d - 1 if w == '前' else d + 1])
    m = ri(1, 12); k = ri(0, 6); fs = [d for d in range(1, 8) if wday(m, d) == k]
    b.fill(u, f'看月曆回答：{{{{cal:{YEAR}:{m}:}}}}{m} 月的第一個星期{WK[k]}是 {m} 月 {{}} 日。', [fs[0]])
    b.fill(u, '一個星期有 {} 天。', [7])
    b.fill(u, '一年有 {} 個月。', [12])
    k = ri(0, 6); b.choice(u, f'星期{WK[k]}的後一天是星期幾？', f'星期{WK[(k + 1) % 7]}', [f'星期{WK[(k + 6) % 7]}', f'星期{WK[(k + 2) % 7]}'])
    k = ri(0, 6); b.choice(u, f'星期{WK[k]}的前一天是星期幾？', f'星期{WK[(k + 6) % 7]}', [f'星期{WK[(k + 1) % 7]}', f'星期{WK[(k + 5) % 7]}'])
    m = ri(1, 12); d = ri(2, mdays(m) - 1)
    b.fill(u, f'今天是 {m} 月 {d} 日，明天是 {m} 月 {{}} 日，昨天是 {m} 月 {{}} 日。', [d + 1, d - 1])
    m = ri(1, 12); d = ri(1, mdays(m) - 2); w = pick(['後天', '前天']) if d > 2 else '後天'
    b.fill(u, f'今天是 {m} 月 {d} 日，{w}是 {m} 月 {{}} 日。', [d + 2 if w == '後天' else d - 2])
    k = ri(0, 6); b.choice(u, f'今天是星期{WK[k]}，明天是星期幾？', f'星期{WK[(k + 1) % 7]}', [f'星期{WK[(k + 6) % 7]}', f'星期{WK[(k + 2) % 7]}'])
    k = ri(0, 6); b.choice(u, f'今天是星期{WK[k]}，昨天是星期幾？', f'星期{WK[(k + 6) % 7]}', [f'星期{WK[(k + 1) % 7]}', f'星期{WK[(k + 5) % 7]}'])
    b.choice(u, '早上起床吃早餐，大多是在什麼時候？', '上午', ['下午', '晚上'])
    b.choice(u, '下課回家寫功課，太陽還沒下山，是什麼時候？', '下午', ['上午', '半夜'])
    b.order(u, '一天中，先做的排前面，依序點一點', [(1, '🌅 起床'), (2, pick(['🍱 吃午餐', '😴 睡午覺'])), (3, '🎒 放學回家'), (4, '🛏️ 睡覺')])
    b.order(u, '依照時間先後，依序點一點', [(1, f'上午 {ri(7, 10)} 點'), (2, '中午 12 點'), (3, f'下午 {ri(1, 5)} 點'), (4, f'晚上 {ri(7, 10)} 點')])
    for h, m in b.distinct(lambda: (ri(1, 12), pick([0, 30])), 4):
        b.choice(u, f'時鐘上是幾點？{{{{clock:{h}:{m}}}}}', lab_time(h, m), [lab_time(h % 12 + 1, m), lab_time(h, 30 - m)])
    w = pick(['上午', '下午', '中午']); h = {'上午': ri(6, 11), '下午': ri(1, 5), '中午': 12}[w]; m = pick([0, 30])
    opts = sh([(h, m), ((h + 10) % 12 + 1, m), (h, 30 - m)])
    b.choice_fixed(u, f'〈主角〉{w} {lab_time(h, m)}{pick(["出門上學", "吃點心", "去公園"]) if w != "中午" else "吃午餐"}，哪一個時鐘是 {lab_time(h, m)}？',
                   [f'{{{{clock:{x}:{y}}}}}' for x, y in opts], opts.index((h, m)))
    h = ri(1, 12); ok = coin(); b.tf(u, f'時鐘的短針指著 {h}，長針指著 12，是 {h if ok else h % 12 + 1} 點。', ok)
    h = ri(1, 11); ok = coin()
    b.tf(u, f'{h} 點半的時候，短針指在 {h} 和 {h + 1} 的中間。' if ok else f'{h} 點半的時候，短針剛好指著 {pick([h, h + 1])}。', ok)
    k = ri(0, 6); w = pick(['下一天', '前一天']); ok = coin()
    right = (k + 1) % 7 if w == '下一天' else (k + 6) % 7; z = right if ok else ((k + 6) % 7 if w == '下一天' else (k + 1) % 7)
    b.tf(u, f'星期{WK[k]}的{w}是星期{WK[z]}。', ok)
    tms = b.distinct(lambda: (ri(1, 12), pick([0, 30])), 3)
    b.match(u, '連連看：時鐘和時間', [(f'{{{{clock:{h}:{m}}}}}', lab_time(h, m)) for h, m in tms])

    # =====================================================================
    # 9 分類與統計
    # =====================================================================
    u = b.unit('u9', '分類與統計', '分類、數一數、看統計表和統計圖', lim=40)
    CATS = {'水果': ['🍎', '🍌', '🍇', '🍓', '🍊', '🍉'], '車子': ['🚗', '🚌', '🚲', '🚕', '🚂'],
            '文具': ['✏️', '📏', '📕', '🖍️', '✂️'], '動物': ['🐶', '🐱', '🐰', '🐻', '🐟', '🐥']}
    for _ in range(4):
        c1, c2 = b.sample(list(CATS), 2); odd = pick(CATS[c2]); opts = sh(b.sample(CATS[c1], 3) + [odd])
        b.choice_fixed(u, '哪一個和其他的不是同一類？', opts, opts.index(odd))
    for kinds, un in [(['🍎', '🍌', '🍇'], '個'), (['🐶', '🐱', '🐰'], '隻')]:
        ns = [ri(1, 5) for _ in kinds]; it = sh([k for k, n in zip(kinds, ns) for _ in range(n)])
        b.fill(u, f'數一數：{{{{items:{",".join(it)}}}}}' + '，'.join(f'{k} 有 {{}} {un}' for k in kinds), ns)
    nc, nt = ri(1, 5), ri(1, 4); seq = sh(['circle'] * nc + ['triangle'] * nt + ['square'] * ri(1, 3))
    b.fill(u, f'依照形狀分一分：{{{{shapes:{",".join(seq)}}}}}圓形有 {{}} 個，三角形有 {{}} 個', [nc, nt])
    b.choice_fixed(u, '第一堆：{{items:🔴,🍎,🍓}}\n第二堆：{{items:🔵,🐳,💙}}\n這是依照什麼分的？', ['顏色', '大小', '形狀'], 0)
    b.choice_fixed(u, '第一堆：{{items:🍎,🍌,🍇}}\n第二堆：{{items:🚗,🚌,🚲}}\n這是依照什麼分的？', ['顏色', '是不是可以吃的', '大小'], 1)
    FR = ['🍎 蘋果', '🍌 香蕉', '🍇 葡萄', '🍊 橘子']

    def fruit_tbl():
        vs = b.sample(range(2, 10), 4)
        return vs, '水果|' + '|'.join(FR) + ';人數|' + '|'.join(map(str, vs))
    vs, tb = fruit_tbl(); i = vs.index(max(vs))
    b.choice(u, f'一年一班喜歡的水果：{{{{tbl:{tb}}}}}最多人喜歡哪一種水果？', FR[i], b.sample([f for j, f in enumerate(FR) if j != i], 2))
    vs, tb = fruit_tbl(); i, j = b.sample(range(4), 2)
    if vs[i] < vs[j]: i, j = j, i
    b.fill(u, f'一年一班喜歡的水果：{{{{tbl:{tb}}}}}喜歡{FR[i][2:]}的比喜歡{FR[j][2:]}的多 {{}} 人。', [vs[i] - vs[j]])
    vs, tb = fruit_tbl(); i, j = sorted(b.sample(range(4), 2))
    b.fill(u, f'一年一班喜歡的水果：{{{{tbl:{tb}}}}}喜歡{FR[i][2:]}和{FR[j][2:]}的一共有 {{}} 人。', [vs[i] + vs[j]])
    vs, tb = fruit_tbl(); i = vs.index(min(vs))
    b.choice(u, f'一年一班喜歡的水果：{{{{tbl:{tb}}}}}最少人喜歡哪一種水果？', FR[i], b.sample([f for j, f in enumerate(FR) if j != i], 2))
    PETS = ['🐶', '🐱', '🐰', '🐢']

    def pet_graph():
        vs = b.sample(range(1, 9), 4)
        return vs, ','.join(f'{k}={v}' for k, v in zip(PETS, vs))
    vs, pg = pet_graph(); i, j = b.sample(range(4), 2)
    b.fill(u, f'小朋友家裡養的動物（一個 ● 代表 1 家）：{{{{pgraph:{pg}}}}}養 {PETS[i]} 的有 {{}} 家，養 {PETS[j]} 的有 {{}} 家。', [vs[i], vs[j]])
    vs, pg = pet_graph(); w = pick(['最多', '最少']); i = vs.index(max(vs) if w == '最多' else min(vs))
    b.choice(u, f'小朋友家裡養的動物（一個 ● 代表 1 家）：{{{{pgraph:{pg}}}}}養哪一種動物的{w}？', PETS[i], b.sample([p for j, p in enumerate(PETS) if j != i], 2))
    vs, pg = pet_graph(); i, j = b.sample(range(4), 2)
    if vs[i] < vs[j]: i, j = j, i
    b.fill(u, f'小朋友家裡養的動物（一個 ● 代表 1 家）：{{{{pgraph:{pg}}}}}養 {PETS[i]} 的比養 {PETS[j]} 的多 {{}} 家。', [vs[i] - vs[j]])
    WX = ['晴天 ☀️', '陰天 ☁️', '雨天 🌧️']

    def wx_tbl():
        vs = b.sample(range(2, 13), 3)
        return vs, '天氣|' + '|'.join(WX) + ';天數|' + '|'.join(map(str, vs))
    vs, tb3 = wx_tbl(); i, j = b.sample(range(3), 2)
    if vs[i] < vs[j]: i, j = j, i
    b.fill(u, f'〈主角〉記錄了 {sum(vs)} 天的天氣：{{{{tbl:{tb3}}}}}{WX[i][:2]}比{WX[j][:2]}多 {{}} 天。', [vs[i] - vs[j]])
    vs, tb3 = wx_tbl(); i = ri(0, 2); w = pick(['最多', '最少'])
    b.tf(u, f'〈主角〉記錄了 {sum(vs)} 天的天氣：{{{{tbl:{tb3}}}}}{WX[i][:2]}的天數{w}。', vs[i] == (max(vs) if w == '最多' else min(vs)))
    VEH = ['🚗', '🚌', '🚲']; vs = b.sample(range(2, 10), 3); i = ri(0, 2)
    b.fill(u, f'{{{{pgraph:{",".join(f"{k}={v}" for k, v in zip(VEH, vs))}}}}}一個 ● 代表 1 輛，{VEH[i]} 有 {{}} 輛，一共有 {{}} 輛車。', [vs[i], sum(vs)])

    # =====================================================================
    # 10 加減總複習（判斷加減、列算式、連續情境）
    # =====================================================================
    u = b.unit('u10', '加減總複習', '判斷用加法還是減法、列算式、連續情境', lim=100)
    # 人數、動物這類不適合用很大的數，只有錢、頁數、卡片、彈珠等才出二位數
    BIG_OK = ('元', '頁', '張', '顆', '枝')

    def mixed_q(kind):
        op = pick('+-'); t = pick(ADD_T if op == '+' else SUB_T)
        gen = g_mix if t[1] in BIG_OK else pick([g_carry, g_20])
        getattr(b, kind)(u, t, op, gen)
    for _ in range(8): mixed_q('story_judge')
    for _ in range(14): mixed_q('story_write')
    for _ in range(2): mixed_q('story_pick')
    for _ in range(4):
        op = pick('+-'); a, c = pick([g_carry, g_2d])(op); v = a + c if op == '+' else a - c
        b.choice_fixed(u, f'{a} ○ {c} = {v}，○ 裡要填什麼？', ['+', '-'], 0 if op == '+' else 1, big=True)
    for op in '-+':
        a, c = g_carry(op); v = a + c if op == '+' else a - c
        e, un, gone, more = pick([('糖', '顆', '吃掉', '又買了'), ('鳥', '隻', '飛走了', '又飛來'), ('貼紙', '張', '送走', '又拿到')])
        right = f'有 {a} {un}{e}，{gone} {c} {un}' if op == '-' else f'有 {a} {un}{e}，{more} {c} {un}'
        wrong = f'有 {a} {un}{e}，{more} {c} {un}' if op == '-' else f'有 {a} {un}{e}，{gone} {c} {un}'
        b.choice(u, f'哪一個故事可以用 {a} {op} {c} = {v} 來算？', right, [wrong])
    for ops in ['+-', '-+', '++', '--']:
        b.chain(u, CHAIN_T[ops][0], ops, g3_20)
    b.chain(u, CHAIN_T['+-'][1], '+-', g3_tens)
    b.chain(u, CHAIN_T['-+'][1], '-+', g3_20)
    for gen in [g_carry, g_carry, g_2d]:
        op = pick('+-'); a, c = gen(op); v = a + c if op == '+' else a - c
        r = v + (pick([-1, 0, 1]) if gen is g_carry else pick([-10, 0, 10]))
        b.cmp(u, f'比大小：{a} {op} {c} ○ {r}', v, r)

    # ---------- 連連看、畫圖題、是非題補充與題型比例（2026-12-04 新增）----------
    U = {x['id']: x for x in b.units}

    def g15(op):   # 畫○用：11～15 以內，進位/退位
        while True:
            a, c = ri(3, 9), ri(2, 9)
            if 10 < a + c <= 15: return (a, c) if op == '+' else (a + c, c)

    u = U['u1']; u['mix'] = QT.MIX_NUM
    x = ri(12, 98)
    while x % 10 == 0 or x // 10 == x % 10: x = ri(12, 98)
    t = ri(1, 9) * 10
    while t in (x, swap(x)): t = ri(1, 9) * 10
    b.match(u, '連連看：十和一', b.sh([(f'{x // 10} 個十和 {x % 10} 個一', x), (f'{swap(x) // 10} 個十和 {swap(x) % 10} 個一', swap(x)), (f'{t // 10} 個十', t)]
                                       + [('10 個十', 100)]))
    x = ri(12, 98)
    while x % 10 == 0 or x // 10 == x % 10: x = ri(12, 98)
    t = ri(2, 9) * 10
    while t in (x, swap(x)): t = ri(2, 9) * 10
    b.match(u, '連連看：國字和數字', b.sh([(zh(x), x), (zh(swap(x)), swap(x)), (zh(t), t)]))
    ns = b.sample([n for n in range(20, 101) if n % 10 in (0, 9)], 3)
    b.match(u, '連連看：算一算是多少？', [(f'比 {n - 1} 多 1' if n % 10 == 0 else f'比 {n + 1} 少 1', n) for n in ns])
    for lo, hi in [(31, 39), (41, 49), (23, 45), (31, 48)]:
        b.ring(u, lo, hi)
    n = ri(12, 98)
    while n % 10 == n // 10: n = ri(12, 98)
    w = pick(['十', '個']); ok = coin(); d = (n // 10 if w == '十' else n % 10) if ok else (n % 10 if w == '十' else n // 10)
    b.tf(u, f'{n} 的{w}位是 {d}。', ok)
    x = ri(12, 98)
    while x % 10 == 0 or x // 10 == x % 10: x = ri(12, 98)
    w = pick(['大', '小']); b.tf(u, f'{x} 比 {swap(x)} {w}。', (x > swap(x)) == (w == '大'))
    ok = coin(); b.tf(u, f'100 是 {10 if ok else pick([9, 100])} 個十。', ok)

    u = U['u2']; u['mix'] = QT.MIX_MEASURE
    b.match(u, '連連看：紙條有幾格長？', [(f'{{{{gridbar:{n}:{c}:9}}}}', f'{n} 格') for n, c in zip(b.sample(range(2, 10), 3), COLORS)])
    pairs, seen = [], set()
    while len(pairs) < 3:
        op = pick('+-')
        if op == '+': x, y = ri(2, 9), ri(2, 9)
        else: x = ri(5, 12); y = ri(1, x - 1)
        v = x + y if op == '+' else x - y
        if v in seen: continue
        seen.add(v); pairs.append((f'{x} 格 {op} {y} 格', f'{v} 格'))
    b.match(u, '連連看：長度算一算', pairs)
    b.match(u, '連連看：用迴紋針量，有幾個長？', [(f'{{{{measure:{n}}}}}', f'{n} 個') for n in b.sample(range(2, 8), 3)])
    b.tf(u, '用不一樣長的東西量，量出來的數字不能直接比。', True)

    u = U['u3']; u['mix'] = QT.MIX_CALC
    ps = b.distinct(lambda: g_carry('+'), 4, key=lambda p: p[0] + p[1])
    b.match(u, '連連看：算式和答案', [(f'{a} + {c}', a + c) for a, c in ps])
    ps = b.distinct(lambda: g_carry('+'), 3, key=lambda p: p[0] + p[1])
    b.match(u, '連連看：湊十，答案一樣的配一對', [(f'{a} + {c}', f'10 + {a + c - 10}') for a, c in ps])
    ps = b.distinct(lambda: g_carry('+'), 3, key=lambda p: p[0] + p[1])
    b.match(u, '連連看：圖和算式配一配', [(f'{{{{tenframe:{max(a, c)}:{min(a, c)}}}}}', f'{max(a, c)} + {min(a, c)}') for a, c in ps])
    for t in b.sample(QT.DRAW_ADD, 3): b.draw_add(u, t, g15)
    for _ in range(2):
        a, c = g_carry('+'); tf_eq(u, f'{a} + {c}', a + c, [a + c - 1, a + c + 1])
    a, c = g_carry('+'); ok = coin(); r = a + c - 10 if ok else a + c - 10 + pick([-1, 1])
    b.tf(u, f'{a} + {c} 可以想成 10 + {r}。', ok)

    u = U['u4']; u['mix'] = QT.MIX_CONCEPT
    piles = b.distinct(lambda: tuple(ri(1, 3) for _ in range(ri(2, 3))), 3, key=sum)
    b.match(u, '連連看：有幾個積木？', [(f'{{{{cubes:{",".join(map(str, h))}}}}}', f'{sum(h)} 個') for h in piles])
    b.match(u, '連連看：有幾個角？', [('{{shape:triangle}}', '3 個角'), (f'{{{{shape:{pick(["rect", "square"])}}}}}', '4 個角'), ('{{shape:circle}}', '沒有角')])
    b.match(u, '連連看：會不會滾？', [('{{solid:ball}}', '怎麼放都會滾'), ('{{solid:cyl}}', '躺下來會滾'), (f'{{{{solid:{pick(["cube", "box"])}}}}}', '不會滾')])

    u = U['u5']; u['mix'] = QT.MIX_CALC
    ps = b.distinct(lambda: g_carry('-'), 4, key=lambda p: p[0] - p[1])
    b.match(u, '連連看：算式和答案', [(f'{a} - {c}', a - c) for a, c in ps])
    ps = b.distinct(lambda: g_carry('+'), 3, key=lambda p: p[0] + p[1])
    b.match(u, '連連看：同一家的加法和減法', [(f'{x} + {y} = {x + y}', f'{x + y} - {x} = {y}') for x, y in ps])
    pairs, seen = [], set()
    while len(pairs) < 3:
        a, c = g_carry('-'); d = a - c
        if d in seen: continue
        z = ri(d + 1, 10); seen.add(d); pairs.append((f'{a} - {c}', f'{z} - {z - d}'))
    b.match(u, '連連看：答案一樣的配一對', pairs)
    for t in b.sample(QT.DRAW_SUB, 3): b.draw_sub(u, t, g15)
    for _ in range(2):
        a, c = g_carry('-'); tf_eq(u, f'{a} - {c}', a - c, [a - c - 1, a - c + 1])
    x, y = g_carry('+'); ok = coin(); z = x if ok else x + pick([-1, 1])
    b.tf(u, f'{x + y} - {y} = {x}，所以 {z} + {y} = {x + y}。', ok)

    u = U['u6']; u['mix'] = {'match': 1, 'tf': 1, 'choice': 2, 'fill': 3, 'write': 3}
    for _ in range(2):
        pairs, seen = [], set()
        for op in sh('++--'):
            while True:
                a, c = g_2d(op); v = a + c if op == '+' else a - c
                if v not in seen: break
            seen.add(v); pairs.append((f'{a} {op} {c}', v))
        b.match(u, '連連看：算式和答案', pairs)
    pairs, seen = [], set()
    while len(pairs) < 3:
        op = pick('+-')
        if op == '+': x = ri(1, 7); y = ri(1, 9 - x); v = x + y
        else: x = ri(3, 9); y = ri(1, x - 1); v = x - y
        if v in seen: continue
        seen.add(v); pairs.append((f'{x} 個十 {op} {y} 個十', v * 10))
    b.match(u, '連連看：整十算一算', pairs)
    x = ri(1, 8); y = ri(1, 9 - x); tf_eq(u, f'{x * 10} + {y * 10}', (x + y) * 10, [(x + y) * 10 + 10, (x + y) * 10 - 10])
    t, o = ri(2, 9), ri(1, 9); ok = coin()
    b.tf(u, f'{t * 10 + o} - {o} = {t * 10 if ok else t * 10 - 1}', ok)
    a, c = g_2d('+'); tf_eq(u, f'{a} + {c}', a + c, [a + c + 1, a + c - 1, a + c + 10])

    u = U['u7']; u['mix'] = QT.MIX_MEASURE

    def coin_sets(k, mx=100):
        def one():
            while True:
                l = tuple(sorted([pick([1, 5, 10, 10, 50]) for _ in range(ri(2, 4))], reverse=True))
                if sum(l) < mx and l.count(50) <= 1: return l
        return b.distinct(one, k, key=sum)
    b.match(u, '連連看：一共有幾元？', [(f'{{{{coins:{cs(l)}}}}}', f'{sum(l)} 元') for l in coin_sets(3)] + [('{{coins:100}}', '100 元')] if coin()
            else [(f'{{{{coins:{cs(l)}}}}}', f'{sum(l)} 元') for l in coin_sets(4)])
    EQ = [(10, [5, 5]), (50, [10] * 5), (5, [1] * 5), (10, [5, 1, 1, 1, 1, 1]), (50, [10, 10, 10, 10, 5, 5]), (100, [50, 50]), (100, [50, 10, 10, 10, 10, 10])]
    pairs, seen = [], set()
    for big, sm in b.sh(EQ):
        if big in seen: continue
        seen.add(big); pairs.append((f'{{{{coins:{big}}}}}', f'{{{{coins:{cs(sm)}}}}}'))
        if len(pairs) == 3: break
    b.match(u, '連連看：一樣多的錢配一對', pairs)
    b.match(u, '連連看：一共有幾元？', [(f'{{{{coins:{cs(l)}}}}}', f'{sum(l)} 元') for l in coin_sets(3)])
    big, small = pick([(10, 5), (10, 1), (50, 10), (5, 1)]); k = big // small; ok = coin(); kk = k if ok else k + pick([-1, 1])
    b.tf(u, f'{kk} 個 {small} 元和 1 個 {big} 元一樣多。', ok)

    u = U['u8']; u['mix'] = QT.MIX_CONCEPT
    tms = b.distinct(lambda: (ri(1, 12), pick([0, 30])), 3)
    b.match(u, '連連看：時鐘和時間', [(f'{{{{clock:{h}:{m}}}}}', lab_time(h, m)) for h, m in tms])
    pairs, seen = [], set()
    for _ in range(30):
        k = ri(0, 6); w = pick(['明天', '昨天']); r = (k + 1) % 7 if w == '明天' else (k + 6) % 7
        if r in seen: continue
        seen.add(r); pairs.append((f'今天星期{WK[k]}，{w}是', f'星期{WK[r]}'))
        if len(pairs) == 3: break
    b.match(u, '連連看：星期幾？', pairs)
    b.match(u, '連連看：什麼時候做這件事？', [(pick(['🍳 吃早餐', '🌅 起床']), '早上'), (pick(['🌙 看星星', '🛏️ 睡覺']), '晚上'), ('🍱 吃午餐', '中午')])
    ok = coin(); b.tf(u, f'一個星期有 {7 if ok else pick([5, 6, 10])} 天。', ok)

    u = U['u9']; u['mix'] = QT.MIX_CONCEPT
    cats = b.sample([('🍎', '水果'), ('🍌', '水果'), ('🐶', '動物'), ('🐱', '動物'), ('🚗', '車子'), ('🚌', '車子'), ('🌷', '花'), ('🌻', '花')], 8)
    pairs, seen = [], set()
    for e, c in cats:
        if c in seen: continue
        seen.add(c); pairs.append((e, c))
    b.match(u, '連連看：分一分，是哪一類？', pairs)
    FE = ['🍎', '🍌', '🍇']; vs = b.sample(range(2, 9), 3)
    b.match(u, f'連連看：看統計圖{{{{pgraph:{",".join(f"{k}={v}" for k, v in zip(FE, vs))}}}}}', [(k, f'{v} 個') for k, v in zip(FE, vs)])
    b.match(u, '連連看：牠們住在哪裡？', b.sh([(pick(['🐟', '🐙', '🐬']), '在水裡游'), (pick(['🐦', '🦅']), '在天上飛'), (pick(['🐶', '🐰', '🐘']), '在地上跑')]))
    vs = b.sample(range(2, 9), 3); i = ri(0, 2); w = pick(['最多', '最少'])
    b.tf(u, f'看統計圖{{{{pgraph:{",".join(f"{k}={v}" for k, v in zip(FE, vs))}}}}}{FE[i]} {w}。', vs[i] == (max(vs) if w == '最多' else min(vs)))
    vs = b.sample(range(2, 9), 3); i, j = b.sample(range(3), 2); w = pick(['多', '少'])
    b.tf(u, f'看統計圖{{{{pgraph:{",".join(f"{k}={v}" for k, v in zip(FE, vs))}}}}}{FE[i]} 比 {FE[j]} {w}。', (vs[i] > vs[j]) == (w == '多'))
    c1, c2 = b.sample(['動物', '水果', '車子'], 2); ok = coin()
    pool = {'動物': ['🐱', '🐶', '🐰', '🐻'], '水果': ['🍎', '🍌', '🍇', '🍓'], '車子': ['🚗', '🚌', '🚲', '🚕']}
    it = b.sample(pool[c1], 3) if ok else b.sample(pool[c1], 2) + [pick(pool[c2])]
    b.tf(u, f'{"、".join(sh(it))} 都是{c1}。', ok)

    u = U['u10']; u['mix'] = QT.MIX_CALC
    pairs, seen = [], set()
    for gen, op in sh([(g_carry, '+'), (g_carry, '-'), (g_2d, '+'), (g_2d, '-')]):
        while True:
            a, c = gen(op); v = a + c if op == '+' else a - c
            if v not in seen: break
        seen.add(v); pairs.append((f'{a} {op} {c}', v))
    b.match(u, '連連看：算式和答案', pairs)
    sts = [('有 {a} 顆糖，吃掉 {b} 顆', '-'), ('有 {a} 隻鳥，又飛來 {b} 隻', '+'), ('哥哥 {a} 張，弟弟 {b} 張，哥哥多幾張？', '-'), ('有 {a} 個人，又上車 {b} 個', '+')]
    pairs, seen = [], set()
    for t, op in b.sample(sts, 3):
        while True:
            x, y = g_carry(op)
            if (x, y, op) not in seen: break
        seen.add((x, y, op)); pairs.append((t.replace('{a}', str(x)).replace('{b}', str(y)), f'{x} {op} {y}'))
    b.match(u, '連連看：故事和算式配一配', pairs)
    pairs, seen = [], set()
    while len(pairs) < 3:
        op = pick('+-'); a, c = g_carry(op); v = a + c if op == '+' else a - c
        if v in seen: continue
        op2 = pick('+-'); x, y = g_carry(op2)
        for _ in range(100):
            x, y = g_carry(op2)
            if (x + y if op2 == '+' else x - y) == v and (x, y) != (a, c): break
        else:
            continue
        seen.add(v); pairs.append((f'{a} {op} {c}', f'{x} {op2} {y}'))
    b.match(u, '連連看：答案一樣的配一對', pairs)
    b.draw_add(u, pick(QT.DRAW_ADD), g15)
    b.draw_sub(u, pick(QT.DRAW_SUB), g15)
    op = pick('+-'); a, c = g_carry(op); ok = coin()
    w = ('減法' if op == '-' else '加法') if ok else ('加法' if op == '-' else '減法')
    b.tf(u, f'有 {a} 個人，{"下車" if op == "-" else "又上車"} {c} 個人，要用{w}算。', ok)
    a, c = g_carry('+'); tf_eq(u, f'{a} + {c}', a + c, [a + c + 1, a + c - 1])
    x = ri(1, 8); y = ri(1, 9 - x); tf_eq(u, f'{x * 10} + {y * 10}', (x + y) * 10, [(x + y) * 10 + 10, (x + y) * 10 - 10])

    # =====================================================================
    # 2026-12-05 對齊翰林一下（依一上課本目錄的「一下學習重點」和 114 學年學校課程計畫的翰林一下小節）
    # 補各小節的題目，最後照課本單元、小節重新排列（題號不變）
    # =====================================================================
    def g_c2(op):   # 兩位數加減一位數，要進位／退位
        while True:
            a, c = ri(21, 89), ri(2, 9)
            if a % 10 == 0: continue
            if op == '+' and a % 10 + c >= 10 and a + c < 100: return a, c
            if op == '-' and a % 10 < c: return a, c

    def tally(n):   # 畫記：一個「正」是 5
        return '正' * (n // 5) + ['', '一', '丅', '下', '止'][n % 5]

    u = U['u3']
    b.sec = '1-2'
    a, c = g_carry('+'); b.fill(u, f'{a} + {c} = {c} + {{}}', [a], big=True)
    a, c = g_carry('+')
    if coin(): b.tf(u, f'{a} + {c} 和 {c} + {a} 的答案一樣。', True)
    else: b.tf(u, f'{a} + {c} 和 {c} + {a + 1} 的答案一樣。', False)
    ps = b.distinct(lambda: g_carry('+'), 3, key=lambda p: p[0] + p[1])
    b.match(u, '連連看：前後交換，答案一樣的配一對', [(f'{a} + {c}', f'{c} + {a}') for a, c in ps])
    while True:
        a, c = g_carry('+')
        if a != c: break
    b.choice(u, f'哪一個算式的答案和 {a} + {c} 一樣？', f'{c} + {a}', [f'{c} + {a + 1}', f'{c - 1} + {a}'])
    a, c = g_carry('+'); b.fill(u, f'{a} + {c} = {a + c}，所以 {c} + {a} = {{}}', [a + c])
    b.sec = '1-3'
    for _ in range(2):
        a = ri(4, 9); c = ri(max(2, 11 - a), 7)
        b.fill(u, f'看規律填填看：\n{a} + {c} = {a + c}\n{a} + {c + 1} = {{}}\n{a} + {c + 2} = {{}}', [a + c + 1, a + c + 2])
    a = ri(3, 8); c = ri(max(2, 11 - a), 9)
    b.fill(u, f'看規律填填看：\n{a} + {c} = {a + c}\n{a + 1} + {c} = {{}}\n{a + 2} + {c} = {{}}', [a + c + 1, a + c + 2])
    b.choice(u, '一個加數不變，另一個加數多 1，答案會怎樣？', '多 1', ['少 1', '一樣'])
    a, c = g_carry('+'); ok = coin(); w = a + c + 1 if ok else a + c
    if a + c + 1 <= 20: b.tf(u, f'{a} + {c} = {a + c}，所以 {a} + {c + 1} = {w}。', ok)
    else: b.tf(u, f'{a} + {c} = {a + c}，所以 {a} + {c - 1} = {a + c - 1 if ok else a + c}。', ok)

    u = U['u5']
    b.sec = '3-3'
    for _ in range(2):
        a = ri(12, 16); c = ri(max(2, a - 9), 7)
        b.fill(u, f'看規律填填看：\n{a} - {c} = {a - c}\n{a} - {c + 1} = {{}}\n{a} - {c + 2} = {{}}', [a - c - 1, a - c - 2])
    b.choice(u, '被減數不變，減數多 1，答案會怎樣？', '少 1', ['多 1', '一樣'])
    a = ri(12, 17); c = ri(a - 9, 8); ok = coin()
    b.tf(u, f'{a} - {c} = {a - c}，所以 {a + 1} - {c} = {a - c + 1 if ok else a - c - 1}。', ok)
    a = ri(11, 17); c = ri(a - 9, 8)
    b.fill(u, f'{a} - {c} = {{}}，{a + 1} - {c + 1} = {{}}', [a - c, a - c])

    b.sec = '3-2'
    CMP_T = [t for t in SUB_T if t[2].startswith('比')]
    for _ in range(2): b.story_write(u, CMP_T, '-', g_carry)
    x, y = sorted(b.sample(range(4, 19), 2), reverse=True); A, B_ = b.two()
    b.fill(u, f'{A}有 {x} 張卡片，{B_}有 {y} 張卡片，{A}比{B_}多 {{}} 張，{B_}比{A}少 {{}} 張。', [x - y, x - y])

    u = U['u8']
    b.sec = '7-2'
    m = ri(1, 12); b.choice(u, f'看月曆回答：{{{{cal:{YEAR}:{m}:}}}}{m} 月 1 日是星期幾？', f'星期{WK[wday(m, 1)]}', [f'星期{WK[(wday(m, 1) + k) % 7]}' for k in b.sample([1, 6, 2], 2)])
    m = ri(1, 12); k = ri(0, 6); fs = [d for d in range(1, mdays(m) + 1) if wday(m, d) == k]
    b.fill(u, f'看月曆回答：{{{{cal:{YEAR}:{m}:}}}}{m} 月的第二個星期{WK[k]}是 {m} 月 {{}} 日。', [fs[1]])
    m = ri(1, 12); b.fill(u, f'看月曆回答：{{{{cal:{YEAR}:{m}:}}}}{m} 月的最後一天是 {m} 月 {{}} 日。', [mdays(m)])

    u = U['u4']
    b.sec = '5-1'
    b.choice(u, '用長方體 {{solid:box}} 最大的一面描下來，會描出什麼形狀？', '長方形', ['圓形', '三角形'])
    b.tf(u, '把正方形的紙對摺，可以摺出 2 個一樣大的長方形。', True)
    b.choice(u, '用球 {{solid:ball}} 可以描出圖形嗎？', '不能，球沒有平平的面', ['可以描出正方形', '可以描出三角形'])
    key, name = pick([('square', '正方形'), ('triangle', '三角形'), ('circle', '圓形')])
    b.choice(u, f'照著 {{{{shape:{key}}}}} 描下來，會得到形狀、大小都一樣的什麼？', name, [n for k, n in [('square', '正方形'), ('triangle', '三角形'), ('circle', '圓形')] if k != key])

    u = U['u7']
    b.sec = '6-1'
    v = pick([1, 5, 10]); b.choice(u, f'這是幾元？{{{{coins:{v}}}}}', f'{v} 元', [f'{x} 元' for x in (1, 5, 10) if x != v])
    for _ in range(2):
        while True:
            lst = [pick([1, 5, 10]) for _ in range(ri(3, 6))]
            if len(set(lst)) >= 2: break
        b.fill(u, f'一共是多少錢？{{{{coins:{cs(lst)}}}}}一共 {{}} 元', [sum(lst)])
    b.fill(u, '1 個 10 元可以換 {} 個 1 元。', [10])
    ok = coin(); b.tf(u, f'{2 if ok else 3} 個 5 元和 1 個 10 元一樣多。', ok)
    tots = b.sample(range(6, 31), 3)
    b.match(u, '連連看：一共有幾元？', [(f'{{{{coins:{cs(greedy(t))}}}}}', f'{t} 元') for t in tots])

    u = U['u8']
    b.sec = '7-1'
    for _ in range(2):
        m = ri(1, 12); d = ri(1, mdays(m)); w = wday(m, d)
        b.fill(u, f'看日曆回答：{{{{day:{m}:{d}:{w}}}}}這一天是 {{}} 月 {{}} 日。', [m, d])
    m = ri(1, 12); d = ri(1, mdays(m)); w = wday(m, d)
    b.choice(u, f'看日曆回答：{{{{day:{m}:{d}:{w}}}}}這一天是星期幾？', f'星期{WK[w]}', [f'星期{WK[(w + k) % 7]}' for k in b.sample([1, 6, 2], 2)])
    m = ri(1, 12); d = ri(2, mdays(m) - 1); w = wday(m, d)
    b.fill(u, f'今天的日曆是 {{{{day:{m}:{d}:{w}}}}}明天是 {m} 月 {{}} 日，昨天是 {m} 月 {{}} 日。', [d + 1, d - 1])
    m = ri(1, 12); d = ri(2, mdays(m) - 1); w = wday(m, d)
    b.choice(u, f'今天的日曆是 {{{{day:{m}:{d}:{w}}}}}明天是星期幾？', f'星期{WK[(w + 1) % 7]}', [f'星期{WK[(w + 6) % 7]}', f'星期{WK[w]}'])
    b.sec = '7-3'
    m = ri(1, 12); ds = sorted(b.sample(range(1, mdays(m) + 1), 4))
    b.order(u, '日期從早排到晚，依序點一點', [(d, f'{m} 月 {d} 日') for d in ds])
    (m1, d1), (m2, d2) = b.distinct(lambda: (lambda m: (m, ri(1, mdays(m))))(ri(1, 12)), 2)
    w = pick(['早', '晚'])
    b.choice_fixed(u, f'{m1} 月 {d1} 日和 {m2} 月 {d2} 日，哪一天比較{w}？', [f'{m1} 月 {d1} 日', f'{m2} 月 {d2} 日'], 0 if ((m1, d1) < (m2, d2)) == (w == '早') else 1)
    m = ri(1, 12); d = ri(1, mdays(m) - 7); w = wday(m, d)
    b.fill(u, f'看月曆回答：{{{{cal:{YEAR}:{m}:{d}}}}}{m} 月 {d} 日是星期{WK[w]}，下一個星期{WK[w]}是 {m} 月 {{}} 日。', [d + 7])
    m = ri(1, 12); d = ri(1, mdays(m)); w = wday(m, d)
    b.choice(u, f'看月曆回答：{{{{cal:{YEAR}:{m}:{d}}}}}〈主角〉的生日是圈起來的那一天，是星期幾？', f'星期{WK[w]}', [f'星期{WK[(w + k) % 7]}' for k in b.sample([1, 6], 2)])
    m = ri(1, 12); d = ri(1, mdays(m) - 3); k = ri(2, 3)
    b.fill(u, f'今天是 {m} 月 {d} 日，再過 {k} 天是 {m} 月 {{}} 日。', [d + k])

    u = U['u6']
    b.sec = '8-1'
    for a, c in b.distinct(lambda: g_c2('+'), 3):
        b.fill(u, f'{a} + {c} = {{}}', [a + c], big=True)
    a, c = g_c2('+'); b.fill(u, f'{{{{tens:{a // 10}:{a % 10}}}}}{a} 再加 {c} 個一，一共是 {{}}', [a + c])
    a, c = g_c2('+'); b.add(u, type='write', q=b.nm(f'{{n}}有 {a} 張貼紙，又買了 {c} 張，現在有幾張貼紙？') + '\n請寫算式和答案。', a=a + c, op='+', unit='張')
    a, c = g_c2('+'); tf_eq(u, f'{a} + {c}', a + c, [a + c - 10, a + c + 10, a + c + 1])
    b.sec = '8-2'
    for a, c in b.distinct(lambda: g_c2('-'), 3):
        b.fill(u, f'{a} - {c} = {{}}', [a - c], big=True)
    a, c = g_c2('-'); b.fill(u, f'{{{{tens:{a // 10}:{a % 10}}}}}{a} 拿走 {c} 個一（先把 1 個十換成 10 個一），剩下 {{}}', [a - c])
    a, c = g_c2('-'); b.add(u, type='write', q=b.nm(f'{{n}}有 {a} 元，買文具花了 {c} 元，還剩幾元？') + '\n請寫算式和答案。', a=a - c, op='-', unit='元')
    a, c = g_c2('-'); tf_eq(u, f'{a} - {c}', a - c, [a - c + 10, a - c - 1, a - c + 1])

    u = U['u9']
    b.sec = '9-2'
    b.fill(u, '用畫記記錄時，一個「正」代表 {} 個。', [5])
    for _ in range(2):
        n = ri(6, 19); b.fill(u, f'畫記「{tally(n)}」代表 {{}} 個。', [n])
    x, y = b.sample(range(4, 16), 2); A, B_ = b.sample(['🍎 蘋果', '🍌 香蕉', '🍇 葡萄', '🍊 橘子'], 2)
    b.choice_fixed(u, f'喜歡{A}的畫記是「{tally(x)}」，喜歡{B_}的畫記是「{tally(y)}」，喜歡哪一種的人比較多？', [A, B_], 0 if x > y else 1)
    ns = b.sample(range(3, 13), 3)
    b.match(u, '連連看：畫記和數字', [(f'「{tally(n)}」', n) for n in ns])

    # ---------- 學習加油讚（一）：1～5 單元綜合 ----------
    u = b.unit('u11', '學習加油讚（一）', '', lim=100)
    b.sec = 'A1'
    b.story_write(u, {'+': ADD_T, '-': SUB_T}, '+', g_carry)
    b.story_write(u, {'+': ADD_T, '-': SUB_T}, '-', g_carry)
    b.story_judge(u, {'+': ADD_T, '-': SUB_T}, '?', g_carry)
    n = ri(11, 89); b.fill(u, f'{n} 的十位是 {{}}，比 {n} 多 10 的數是 {{}}', [n // 10, n + 10])
    x, y = sorted(b.sample(range(2, 10), 2), reverse=True)
    b.fill(u, f'紅色{{{{gridbar:{x}:#f28b82:10}}}}藍色{{{{gridbar:{y}:#8ab4f8:10}}}}兩條接起來一共 {{}} 格，紅色比藍色長 {{}} 格', [x + y, x - y])
    b.chain(u, CHAIN_T['+-'][0], '+-', g3_20)
    hs = [ri(1, 4) for _ in range(ri(2, 4))]; k = ri(1, 3)
    b.fill(u, f'{{{{cubes:{",".join(map(str, hs))}}}}}一共有 {{}} 個積木，再放 {k} 個就是 {{}} 個', [sum(hs), sum(hs) + k])
    b.sec = 'A2'
    b.fill(u, '一盒鉛筆有 10 枝，3 盒和 4 枝，一共有 {} 枝。', [34])
    n = ri(25, 30); k = ri(1, 5); b.fill(u, f'班上有 {n} 個小朋友，今天有 {k} 個請假，來上學的有 {{}} 個。', [n - k])
    b.choice(u, '哪一個東西的形狀像圓柱？', '🥫 罐頭', ['⚽ 足球', '🎲 骰子'])
    n = ri(20, 98); b.fill(u, f'故事書看完第 {n} 頁，下一頁是第 {{}} 頁。', [n + 1])
    x = ri(3, 9); b.fill(u, f'〈主角〉的鉛筆有 {x} 個迴紋針長，橡皮擦有 2 個迴紋針長，鉛筆比橡皮擦長 {{}} 個迴紋針。', [x - 2])
    u['mix'] = {'match': 1, 'draw': 1, 'tf': 1, 'choice': 2, 'fill': 3, 'write': 2}

    # ---------- 學習加油讚（二）：6～9 單元綜合 ----------
    u = b.unit('u12', '學習加油讚（二）', '', lim=200)
    b.sec = 'B1'
    while True:
        lst = [pick([1, 5, 10, 10, 50]) for _ in range(ri(2, 4))]
        if 20 <= sum(lst) <= 99: break
    p = ri(5, sum(lst) - 1)
    b.fill(u, f'〈主角〉有 {{{{coins:{cs(lst)}}}}}一共 {{}} 元，買一個 {p} 元的東西，還剩 {{}} 元。', [sum(lst), sum(lst) - p])
    b.story_write(u, {'+': TD_ADD, '-': TD_SUB}, '+', g_c2)
    b.story_write(u, {'+': TD_ADD, '-': TD_SUB}, '-', g_c2)
    m = ri(1, 12); d = ri(1, mdays(m) - 7); w = wday(m, d)
    b.fill(u, f'今天是 {m} 月 {d} 日星期{WK[w]}，再過 7 天又是星期{WK[w]}，那一天是 {m} 月 {{}} 日。', [d + 7])
    b.chain(u, CHAIN_T['--'][1], '--', g3_tens)
    x, y, z = b.sample(range(3, 13), 3)
    b.fill(u, f'喜歡的顏色：紅色「{tally(x)}」，藍色「{tally(y)}」，綠色「{tally(z)}」\n紅色有 {{}} 人，三種一共有 {{}} 人。', [x, x + y + z])
    b.sec = 'B2'
    b.fill(u, '一個星期有 7 天，2 個星期有 {} 天。', [14])
    a, c = ri(20, 60), ri(10, 39)
    b.choice_fixed(u, f'一本故事書 {a} 元，一盒色筆 {c} 元，哪一樣比較貴？', ['故事書', '色筆', '一樣貴'], 0 if a > c else 1 if a < c else 2)
    n = ri(2, 4); b.fill(u, f'〈主角〉每天存 10 元，存了 {n} 天，一共存了 {{}} 元。', [10 * n])
    m = ri(1, 12); b.fill(u, f'{m} 月過完，下一個月是 {{}} 月。', [m % 12 + 1])
    u['mix'] = QT.MIX_CALC

    # 2026-12-14 v1.25：每個單元補一批隨機選擇題（tools/more_choice.py），加在各單元最後
    import more_choice
    more_choice.add_1b(b)

    b.sec = None
    QT.reorg(b, [
        dict(id='u3', num='1', title='20以內的加法', lim=20, secs=[('1-1', '基本加法'), ('1-2', '5＋6和6＋5'), ('1-3', '加法算式的規律')]),
        dict(id='u2', num='2', title='長度', lim=20, secs=[('2-1', '量長度，比一比'), ('2-2', '長度的合成和分解')]),
        dict(id='u5', num='3', title='20以內的減法', lim=20, secs=[('3-1', '基本減法'), ('3-2', '比比看'), ('3-3', '減法算式的規律')]),
        dict(id='u1', num='4', title='100以內的數', lim=100, secs=[('4-1', '數到100'), ('4-2', '認識十位和個位'), ('4-3', '數的大小比較'), ('4-4', '百數表')]),
        dict(id='u4', num='5', title='形狀與形體', lim=20, secs=[('5-1', '做圖形'), ('5-2', '拼圖形'), ('5-3', '堆形體')]),
        dict(id='u11', num='★', title='學習加油讚（一）', desc='1～5 單元綜合複習', lim=100, secs=[('A1', '綜合與應用'), ('A2', '生活中找數學')],
             pool=['u3', 'u2', 'u5', 'u1', 'u4'], poolSec='A1'),
        dict(id='u7', num='6', title='數數看有多少元', lim=200, secs=[('6-1', '1、5、10元'), ('6-2', '50、100元'), ('6-3', '怎麼付錢')]),
        dict(id='u8', num='7', title='幾月幾日星期幾', lim=31, secs=[('7-1', '認識日曆'), ('7-2', '認識月曆'), ('7-3', '月曆的應用')]),
        dict(id='u6', num='8', title='兩位數的加減法', lim=100, secs=[('8-1', '兩位數的加法'), ('8-2', '兩位數的減法'), ('8-3', '加一加，減一減')]),
        dict(id='u9', num='9', title='分類整理', lim=40, secs=[('9-1', '分類'), ('9-2', '記錄')]),
        dict(id='u12', num='★', title='學習加油讚（二）', desc='6～9 單元綜合複習', lim=200, secs=[('B1', '綜合與應用'), ('B2', '生活中找數學')],
             pool=['u7', 'u8', 'u6', 'u9'], poolSec='B1'),
        dict(id='old', num='', title='不在課本範圍的舊題', hidden=True, lim=200, secs=[('X', '')]),
    ], {
        'u3': {'1-1': '1-22,24,25,27,28,30-49,51-57', '1-2': '23,26,29', '1-3': '50'},
        'u2': {'2-1': '1-7,10-23,28,30,31', '2-2': '8,9,24-27,29'},
        'u5': {'3-1': '1-19,22-28,30-33,37-40,42-47,50-54', '3-2': '29,34-36,41', '3-3': '20,21,48,49,55'},
        'u1': {'4-1': '1-7,17-29,32,37,38,49,50,52,54-60,63', '4-2': '8-16,51,61', '4-3': '39-48,53,62', '4-4': '30,31,33-36'},
        'u4': {'5-1': '8,9,21,27,28,30', '5-2': '18-20,22-26', '5-3': '1-7,10-17,29,31'},
        'u7': {'6-1': '13,15,26,42', '6-2': '1-12,14,16,22,23,39-41', '6-3': '17-21,24,25,27-38'},
        'u8': {'7-1': '7,9-14,26,29,31', '7-2': '1-3,6,8', '7-3': '4,5', 'X': '15-25,27,28,30'},
        'u6': {'8-1': '1-3,7,8,10-14,19,21,23,25,26,31-34,48,50', '8-2': '4-6,9,15-18,20,22,24,35-38,49', '8-3': '27-30,39-47'},
        'u10': {'8-3': '1-47'},
        'u9': {'9-1': '1-9,20,22,25', '9-2': '10-19,21,23,24'},
    })


units = QT.build_bank('1b', build, seed=20261203)
out = os.path.join(os.path.dirname(__file__), '..', 'data', 'g1b.js')
QT.write_bank(out, '1b', '一年級下學期', units,
              '/* 一年級下學期題庫：由 tools/make_g1b.py 產生，請改那個檔案再重新產生。\n'
              '   每題的 variants 是不同組的數字／內容，練習時隨機挑一組。\n'
              '   題型 type：tf 是非、choice 選擇、fill 填空（{} 是要填的格子）、match 連連看、order 排順序、write 手寫算式、draw 畫○、ring 十個一圈\n'
              '   圖示：{{coins:50,10}} {{tenframe:9:4}} {{cubes:3,2}} {{solid:cyl}} {{fig:house}} {{gridbar:5:顏色:10}} {{nline:30:50:5:A=38}}\n'
              '         {{split:8:3:□}} {{packs:🍬:3:4}} {{items:🍎,🍌}} {{cal:2027:3:10}} {{tbl:a|b;c|d}} {{pgraph:🍎=5}} {{hgrid:41:3:45=A}} {{shelf:🍎,🍌;🐶}} */\n')
QT.stats(units)

# 模擬考（2026-12-05）：期中考 1～5 單元＋加油讚一，期末考 6～9 單元＋加油讚二（翰林一下單元順序，等拿到課本再對）
# v1.18 小複習（small: True，題數跟家長設定）與一下總複習（review: True，每單元平均、即時對答案）
EXAMS = [
    {'id': 'r1', 'title': '小複習：第 1～3 單元', 'desc': '20以內的加法、長度、20以內的減法', 'review': True, 'small': True, 'n': 10, 'units': ['u3', 'u2', 'u5']},
    {'id': 'r2', 'title': '小複習：第 4～5 單元', 'desc': '100以內的數、形狀與形體', 'review': True, 'small': True, 'n': 10, 'units': ['u1', 'u4']},
    {'id': 'r3', 'title': '小複習：第 6～7 單元', 'desc': '數數看有多少元、幾月幾日星期幾', 'review': True, 'small': True, 'n': 10, 'units': ['u7', 'u8']},
    {'id': 'r4', 'title': '小複習：第 8～9 單元', 'desc': '兩位數的加減法、分類整理', 'review': True, 'small': True, 'n': 10, 'units': ['u6', 'u9']},
    {'id': 'mid', 'title': '期中模擬考', 'spread': True, 'desc': '第 1～5 單元（20以內的加減、長度、100以內的數、形狀與形體）', 'n': 20,
     'units': ['u3', 'u2', 'u5', 'u1', 'u4', 'u11'], 'mix': {'tf': 2, 'choice': 6, 'fill': 6, 'match': 2, 'draw': 1, 'write': 3}},
    {'id': 'final', 'title': '期末模擬考', 'spread': True, 'desc': '第 6～9 單元（錢幣、日期、兩位數加減、分類整理）', 'n': 20,
     'units': ['u7', 'u8', 'u6', 'u9', 'u12'], 'mix': {'tf': 2, 'choice': 7, 'fill': 6, 'match': 2, 'write': 3}},
    {'id': 'review', 'title': '一下總複習', 'desc': '全冊 9 個單元和加油讚，每個單元平均出題，每題馬上對答案', 'n': 20, 'review': True,
     'units': ['u3', 'u2', 'u5', 'u1', 'u4', 'u11', 'u7', 'u8', 'u6', 'u9', 'u12']},
]
import json as _json
with open(out, 'a', encoding='utf-8') as f:
    f.write('window.QBANK["1b"].exams = ' + _json.dumps(EXAMS, ensure_ascii=False) + ';\n')

