# 產生一上題庫 data/g1a.js
# 2026-12-04 改版：每一題的數字、圖案、時鐘、連連看內容都隨機產生（見 tools/qtypes.py 的說明）。
#   題號、題型、題目順序和以前一樣，舊的作答紀錄還是對得上同一題。
# 題目裡的「〈主角〉」在網頁載入時換成 js/site.js 設定的名字（家用版在 js/site-local.js 改）。
# 用法：python3 tools/make_g1a.py
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qtypes as QT
from qtypes import lab_time

FRUITS = ['🍎', '🍊', '🍓', '🍌', '🍇', '🍒', '🥕', '🍪', '🎈', '⭐', '🐟', '🌷']
ANIMALS = ['🐶', '🐱', '🐰', '🐻', '🐼', '🐸', '🐷', '🐥', '🐵', '🦁']
VEHICLES = ['🚗', '🚌', '🚲', '🚀', '🚂', '🚁', '🚕', '⛵']
NAMES = ['〈主角〉', '小明', '妹妹', '哥哥', '小美', '阿嬤', '爸爸', '媽媽']
COLORS = ['#f28b82', '#81c995', '#fdd663', '#8ab4f8']
ZH = '零一二三四五六七八九十'
SHAPES = [('triangle', '三角形', 3), ('square', '正方形', 4), ('rect', '長方形', 4)]


def build(b):
    R = b.R
    ri, pick, sh, coin = b.ri, b.pick, b.sh, b.coin

    def g10(op):   # 10 以內加減
        if op == '+':
            a = ri(1, 7); return a, ri(1, 10 - a)
        a = ri(4, 10); return a, ri(1, a - 1)

    def seq_q(lo, hi, n, word):
        start = ri(lo, hi); seq = list(range(start, start + n)); k = ri(1, n - 1)
        return f'{word}' + '，'.join('{}' if i == k else str(x) for i, x in enumerate(seq)), seq[k]

    def add_pairs(k, lo_sum, hi_sum):   # k 個加法，答案都不一樣
        out = []
        sums = b.sample(range(lo_sum, hi_sum + 1), k)
        for s in sums:
            a = ri(max(1, s - 9), min(9, s - 1))
            out.append((a, s - a, s))
        return out

    def sub_pairs(k, lo, hi):           # k 個減法，答案都不一樣
        out = []
        for d in b.sample(range(0, 10), k):
            a = ri(max(d, lo), hi); out.append((a, a - d, d))
        return out

    # ---------- 1 數到10 ----------
    u = b.unit('u1', '數到10', '數一數、認識0到10、比多少', lim=10)
    for n in b.sample(range(1, 6), 3) + b.sample(range(6, 11), 3):   # 前 3 題 1～5、後 3 題 6～10（翰林 1-1、1-2）
        b.fill(u, f'數一數，有幾個？{{{{pics:{pick(FRUITS)}:{n}}}}}一共有 {{}} 個', [n])
    b.fill(u, '盤子裡沒有東西，是 {} 個。{{pics:🍽️:1}}', [0])
    for _ in range(3):
        t, a = seq_q(0, 6, 4, '接著數數看：'); b.fill(u, t, [a])
    s = ri(4, 10)
    b.fill(u, f'倒著數：{s}，{s-1}，{s-2}，{{}}，{s-4}', [s - 3])
    for _ in range(2):
        n = ri(2, 9); e = pick(FRUITS)
        opts = sh([n, n - 1, n + 1])
        b.choice_fixed(u, f'哪一組有 {n} 個？', [f'{{{{pics:{e}:{k}}}}}' for k in opts], opts.index(n))
    for word, big in [('多', True), ('少', False)]:
        x, y = b.sample(range(2, 11), 2); e = pick(FRUITS)
        ans = (x > y) == big
        b.choice_fixed(u, f'哪一盤比較{word}？', [f'{{{{pics:{e}:{x}}}}}', f'{{{{pics:{e}:{y}}}}}'], 0 if ans else 1)
    x, y = b.sample(range(1, 11), 2); e = pick(FRUITS)
    w = pick(['多', '少'])
    b.tf(u, f'{{{{pics:{e}:{x}}}}}比{{{{pics:{e}:{y}}}}}{w}。', (x > y) == (w == '多'))
    x, y = b.sample(range(0, 11), 2); w = pick(['大', '小'])
    b.tf(u, f'{x} 比 {y} {w}。', (x > y) == (w == '大'))
    n = ri(0, 9); w = pick(['下一個', '前一個'])
    right = n + 1 if w == '下一個' else n - 1
    m = right if coin() or right < 0 else pick([x for x in (n - 1, n + 1, n + 2) if x != right and 0 <= x <= 10])
    b.tf(u, f'{n} 的{w}數是 {m}。', m == right)
    ns = b.sample(range(1, 11), 4); dot = pick(['●', '⭐', '🔵'])
    b.match(u, '連連看：數字和數量配一配', [(n, f'{{{{pics:{dot}:{n}}}}}') for n in ns])
    b.order_nums(u, '從小排到大，依序點一點', b.sample(range(0, 11), 5))

    # ---------- 2 比長短 ----------
    u = b.unit('u2', '比長短', '直接比較、用迴紋針量長度', lim=10)
    for _ in range(3):
        x, y = b.sample(range(2, 10), 2)
        b.choice_fixed(u, '哪一條比較長？', [f'{{{{bar:{x}:#f28b82}}}}', f'{{{{bar:{y}:#8ab4f8}}}}'], 0 if x > y else 1, col=True)
    for _ in range(2):
        lens = b.sample(range(2, 10), 3)
        b.choice_fixed(u, '哪一條最短？', [f'{{{{bar:{l}:{c}}}}}' for l, c in zip(lens, COLORS)], lens.index(min(lens)), col=True)
    for n in b.sample(range(2, 9), 4):
        b.fill(u, f'鉛筆有幾個迴紋針長？{{{{measure:{n}}}}}大約 {{}} 個迴紋針長', [n])
    b.tf(u, '比長短的時候，兩樣東西的一端要對齊。', True)
    x, y = b.sample(range(2, 10), 2); w = pick(['長', '短'])
    b.tf(u, f'{{{{bar:{x}:#f28b82}}}}{{{{bar:{y}:#8ab4f8}}}}紅色的比藍色的{w}。', (x > y) == (w == '長'))
    x, y = ri(2, 9), ri(2, 9)
    b.choice_fixed(u, f'紅色有 {x} 個迴紋針長，藍色有 {y} 個迴紋針長，哪一條比較長？', ['紅色', '藍色', '一樣長'], 0 if x > y else 1 if x < y else 2)
    x, y = b.sample(range(2, 10), 2)
    b.choice_fixed(u, f'用一樣的迴紋針量，鉛筆 {x} 個長，橡皮擦 {y} 個長，誰比較短？', ['鉛筆', '橡皮擦'], 0 if x < y else 1)
    x, y = sorted(b.sample(range(2, 10), 2), reverse=True)
    b.fill(u, f'黃色有 {x} 個迴紋針長，綠色有 {y} 個迴紋針長，黃色比綠色長 {{}} 個迴紋針。', [x - y])

    # ---------- 3 順序與位置 ----------
    u = b.unit('u3', '順序與位置', '第幾個、前後左右', lim=10)
    for _ in range(4):
        row = b.sample(ANIMALS, 6); k = ri(0, 5)
        b.choice(u, f'從左邊數來第 {k+1} 個是誰？{{{{row:{",".join(row)}}}}}', row[k], b.sample([x for j, x in enumerate(row) if j != k], 2))
    for _ in range(3):
        row = b.sample(ANIMALS, 6); k = ri(0, 5)
        b.fill(u, f'{row[k]} 從左邊數來排第幾個？{{{{row:{",".join(row)}}}}}第 {{}} 個', [k + 1])
    for _ in range(2):
        row = b.sample(ANIMALS, 6); k = ri(0, 5)
        b.fill(u, f'{row[k]} 從右邊數來排第幾個？{{{{row:{",".join(row)}}}}}第 {{}} 個', [6 - k])
    k = ri(1, 8)
    b.fill(u, f'小朋友排隊，〈主角〉前面有 {k} 個人，〈主角〉排第 {{}} 個。', [k + 1])
    k = ri(2, 9); n = pick(['小明', '小美', '哥哥', '妹妹'])
    b.fill(u, f'排隊的小朋友，從前面數來第 {k} 個是{n}，{n}前面有 {{}} 個人。', [k - 1])
    k = ri(2, 9)
    b.choice_fixed(u, f'「{k}個」和「第{k}個」一樣嗎？', ['一樣', '不一樣'], 1)
    row = b.sample(ANIMALS, 3); side = pick(['左', '右'])
    other = row[0] if coin() else row[2]
    b.tf(u, f'{{{{row:{",".join(row)}}}}}{row[1]} 的{side}邊是 {other}。', (other == row[0]) == (side == '左'))
    row = b.sample(FRUITS, 4); i, j = b.sample(range(4), 2); side = pick(['左', '右'])
    b.tf(u, f'{{{{row:{",".join(row)}}}}}{row[i]} 在 {row[j]} 的{side}邊。', (i < j) == (side == '左'))
    row = b.sample(VEHICLES, 4); side = pick(['左', '右'])
    ans = row[0] if side == '左' else row[3]
    b.choice(u, f'哪一個在最{side}邊？{{{{row:{",".join(row)}}}}}', ans, b.sample(row[1:3], 2))

    # ---------- 4 分與合 ----------
    u = b.unit('u4', '分與合', '10以內的分解與合成', lim=10)
    tps = b.distinct(lambda: (lambda t: (t, ri(1, t - 1)))(ri(4, 10)), 8)
    for i, (t, p) in enumerate(tps):
        if i % 2 == 0: b.fill(u, f'{t} 可以分成 {p} 和 {{}}', [t - p])
        else: b.fill(u, f'{p} 和 {{}} 合起來是 {t}', [t - p])
    t = ri(5, 10); p = ri(1, t - 1); e = pick(['🍬', '🍪', '🍓'])
    b.fill(u, f'{{{{pics:{e}:{t}}}}}{t} 顆分給兩個人，哥哥拿 {p} 顆，弟弟拿 {{}} 顆。', [t - p])
    t = ri(4, 10); p1, p2 = sorted(b.sample(range(1, t), 2))
    b.fill(u, f'{t} 可以分成 {p1} 和 {{}}，也可以分成 {p2} 和 {{}}', [t - p1, t - p2])
    ls = b.sample(range(1, 10), 4)
    b.match(u, '連連看：合起來是 10 的配一對', [(l, 10 - l) for l in ls])
    t = ri(5, 9); ls = b.sample(range(1, t), 4)
    b.match(u, f'連連看：合起來是 {t} 的配一對', [(l, t - l) for l in ls])
    t = ri(5, 10); p = ri(1, t - 1)
    wr = []
    for _ in range(50):
        s2 = t + pick([-1, 1, 2, -2]); q1 = ri(1, max(1, s2 - 1)) if s2 > 1 else 0
        if 0 < q1 < s2 and s2 != t: wr.append(f'{q1} 和 {s2 - q1}')
    b.choice(u, f'{t} 可以分成哪兩個數？', f'{p} 和 {t - p}', b.wrongs(f'{p} 和 {t - p}', wr, 2))
    for _ in range(2):
        t = ri(4, 10); p = ri(1, t - 1); ok = coin()
        r = t - p if ok else pick([x for x in (t - p - 1, t - p + 1) if x >= 0])
        b.tf(u, f'{t} 可以分成 {p} 和 {r}。', ok)

    # ---------- 5 認識形狀 ----------
    u = b.unit('u5', '認識形狀', '平面圖形與立體形狀', lim=10)
    shapes = [('triangle', '三角形'), ('circle', '圓形'), ('square', '正方形'), ('rect', '長方形')]
    for key, name in shapes:
        others = [k for k, _ in shapes if k != key]
        opts = sh([key] + b.sample(others, 2))
        b.choice_fixed(u, f'哪一個是{name}？', [f'{{{{shape:{k}}}}}' for k in opts], opts.index(key))
    b.match(u, '連連看：圖形和名稱', [(f'{{{{shape:{k}}}}}', n) for k, n in b.sample(shapes, 4)])
    for key, name in [('triangle', '三角形'), ('circle', '圓形')]:
        n = ri(1, 5); rest = [pick([k for k, _ in shapes if k != key]) for _ in range(ri(2, 4))]
        seq = sh([key] * n + rest)
        b.fill(u, f'有幾個{name}？{{{{shapes:{",".join(seq)}}}}}有 {{}} 個', [n])
    for _ in range(2):
        key, name, n = pick(SHAPES); w = pick(['個角', '條邊'])
        b.fill(u, f'{name}有 {{}} {w}。{{{{shape:{key}}}}}', [n])
    b.choice_fixed(u, '哪一個最容易滾動？', ['⚽ 球', '📦 箱子', '🧊 方塊'], 0)
    b.choice_fixed(u, '哪一個的形狀像箱子（長方體）？', ['🥫 罐頭', '📦 紙箱', '🏀 籃球'], 1)
    b.choice_fixed(u, '罐頭 🥫 的形狀像哪一個？', ['球', '圓柱', '箱子'], 1)
    b.tf(u, '圓形沒有角。', True)
    key, name, n = pick(SHAPES); m = n if coin() else (7 - n); w = pick(['個角', '條邊'])
    b.tf(u, f'{name}有 {m} {w}。', m == n)
    b.tf(u, '球可以疊得很高很穩。', False)

    # ---------- 6 加法 ----------
    u = b.unit('u6', '10以內的加法', '加法算式、看題目列算式', lim=10)
    for a_, b_ in b.distinct(lambda: g10('+'), 8):
        b.fill(u, f'{a_} + {b_} = {{}}', [a_ + b_], big=True)
    n = ri(1, 10)
    b.fill(u, f'0 + {n} = {{}}' if coin() else f'{n} + 0 = {{}}', [n], big=True)
    a_, b_ = g10('+'); b.fill(u, f'{a_} + {{}} = {a_ + b_}', [b_], big=True)
    a_, b_ = g10('+'); b.fill(u, f'{{}} + {b_} = {a_ + b_}', [a_], big=True)
    a_, b_ = g10('+'); e = pick(FRUITS)
    b.fill(u, f'{{{{pics:{e}:{a_}}}}} 和 {{{{pics:{e}:{b_}}}}} 合起來，{a_} + {b_} = {{}}', [a_ + b_])
    for tpl, unit_ in [('{n}有 {a} 顆蘋果，媽媽又給{n} {b} 顆，{n}一共有幾顆？', '顆'),
                       ('樹上有 {a} 隻小鳥，又飛來 {b} 隻，現在有幾隻？', '隻'),
                       ('{n}看了 {a} 本書，又看了 {b} 本，一共看了幾本？', '本'),
                       ('盒子裡有 {a} 枝紅筆和 {b} 枝藍筆，一共有幾枝筆？', '枝')]:
        a_, b_ = ri(2, 6), ri(1, 4)
        b.add(u, type='write', q=tpl.replace('{n}', pick(NAMES)).replace('{a}', str(a_)).replace('{b}', str(b_)) + '\n請寫算式和答案。', a=a_ + b_, op='+', unit=unit_)
    a_, b_ = g10('+')
    if coin(): b.tf(u, f'{a_} + {b_} = {b_} + {a_}', True)
    else:
        c_ = pick([x for x in (b_ - 1, b_ + 1) if x >= 0 and x != a_]); b.tf(u, f'{a_} + {b_} = {c_} + {a_}', False)
    a_, b_ = g10('+'); ok = coin(); s = a_ + b_ if ok else pick([x for x in (a_ + b_ - 1, a_ + b_ + 1) if x <= 10 and x != a_ + b_])
    b.tf(u, f'{a_} + {b_} = {s}', ok)
    s = ri(4, 10); a_ = ri(1, s - 1)
    wr = [f'{x} + {y - x}' for y in (s - 1, s + 1) if 2 <= y <= 10 for x in range(1, y)]
    b.choice(u, f'哪一題的答案是 {s}？', f'{a_} + {s - a_}', b.wrongs('', wr, 2))
    b.match(u, '連連看：算式和答案', [(f'{x} + {y}', s) for x, y, s in add_pairs(4, 2, 10)])

    # ---------- 7 減法 ----------
    u = b.unit('u7', '10以內的減法', '減法算式、看題目列算式', lim=10)
    for a_, b_ in b.distinct(lambda: (lambda a: (a, ri(1, a)))(ri(3, 10)), 8):
        b.fill(u, f'{a_} - {b_} = {{}}', [a_ - b_], big=True)
    n = ri(1, 10); b.fill(u, f'{n} - 0 = {{}}', [n], big=True)
    a_, b_ = g10('-'); b.fill(u, f'{a_} - {{}} = {a_ - b_}', [b_], big=True)
    a_, b_ = g10('-'); b.fill(u, f'{{}} - {b_} = {a_ - b_}', [a_], big=True)
    a_, b_ = g10('-')
    b.fill(u, f'{{{{pics:🎈:{a_}}}}}{a_} 個氣球飛走了 {b_} 個，還剩 {{}} 個。', [a_ - b_])
    for tpl, unit_ in [('{n}有 {a} 顆糖，吃掉 {b} 顆，還剩幾顆？', '顆'),
                       ('池塘裡有 {a} 隻青蛙，跳走了 {b} 隻，還剩幾隻？', '隻'),
                       ('{n}有 {a} 元，買文具花了 {b} 元，還剩幾元？', '元'),
                       ('紅色花有 {a} 朵，黃色花有 {b} 朵，紅色花比黃色花多幾朵？', '朵')]:
        a_ = ri(6, 10); b_ = ri(1, a_ - 2)
        b.add(u, type='write', q=tpl.replace('{n}', pick(NAMES)).replace('{a}', str(a_)).replace('{b}', str(b_)) + '\n請寫算式和答案。', a=a_ - b_, op='-', unit=unit_)
    n = ri(1, 10)
    if coin(): b.tf(u, f'{n} - {n} = 0', True)
    else: b.tf(u, f'{n} - {n} = {n}', False)
    a_, b_ = g10('-'); ok = coin(); d = a_ - b_ if ok else pick([x for x in (a_ - b_ - 1, a_ - b_ + 1) if x >= 0])
    b.tf(u, f'{a_} - {b_} = {d}', ok)
    d = ri(1, 7); a_ = ri(d + 1, 10)
    wr = [f'{x} - {x - y}' for y in (d - 1, d + 1) if y >= 0 for x in range(max(y + 1, 3), 11)]
    b.choice(u, f'哪一題的答案是 {d}？', f'{a_} - {a_ - d}', b.wrongs('', wr, 2))
    b.match(u, '連連看：算式和答案', [(f'{a} - {c}', d) for a, c, d in sub_pairs(4, 3, 10)])

    # ---------- 8 數到30 ----------
    u = b.unit('u8', '數到30', '十和一、30以內數的順序與大小', lim=30)
    for n in b.sample(range(10, 21), 2) + b.sample(range(21, 31), 2):   # 前 2 題 20 以內（8-1）、後 2 題 21～30（8-2）
        t, o = divmod(n, 10)
        b.fill(u, f'{{{{tens:{t}:{o}}}}}{t} 個十和 {o} 個一是 {{}}', [n])
    for n in [ri(11, 19)] + b.sample(range(21, 31), 2):
        b.fill(u, f'{n} 是 {{}} 個十和 {{}} 個一', [n // 10, n % 10])
    for _ in range(3):
        t, a = seq_q(10, 26, 5, '接著數：'); b.fill(u, t, [a])
    s = ri(0, 4) * 2; seq = [s + 2 * i for i in range(6)]; k = ri(3, 4)
    b.fill(u, '，'.join('{}' if i == k else str(x) for i, x in enumerate(seq)) + '（2 個 2 個數）', [seq[k]])
    s = ri(0, 1) * 5; seq = [s + 5 * i for i in range(1, 6) if s + 5 * i <= 30][:5]; k = ri(2, len(seq) - 1)
    b.fill(u, '，'.join('{}' if i == k else str(x) for i, x in enumerate(seq)) + '（5 個 5 個數）', [seq[k]])
    for kind in ['>', '<', '?', '?']:
        x = ri(10, 30); y = x if kind == '?' and coin() else ri(10, 30)
        if kind == '>' and x <= y: x, y = max(x, y) + (x == y), min(x, y)
        if kind == '<' and x >= y: x, y = min(x, y), max(x, y) + (x == y)
        b.cmp(u, f'比大小：{x} ○ {y}，○ 裡要填什麼？', x, y)
    ns = b.sample(range(10, 31), 3)
    b.choice(u, '哪一個數最大？', str(max(ns)), [str(x) for x in ns if x != max(ns)])
    b.order_nums(u, '從小排到大，依序點一點', b.sample(range(10, 31), 4))
    n = ri(11, 30); w = pick(['前一個', '後一個']) if n < 30 else '前一個'
    right = n - 1 if w == '前一個' else n + 1; m = right if coin() else (n + 1 if w == '前一個' else n - 1)
    b.tf(u, f'{n} 的{w}數是 {m}。', m == right)
    t1, o1 = ri(1, 2), ri(1, 9); x, y = t1 * 10 + o1, o1 * 10 + t1
    if y > 30 or x == y: y = ri(10, 30)
    w = pick(['大', '小'])
    if x != y: b.tf(u, f'{x} 比 {y} {w}。', (x > y) == (w == '大'))
    else: b.tf(u, f'{x} 比 {y + 1} {w}。', w == '小')

    # ---------- 9 認識時鐘 ----------
    u = b.unit('u9', '認識時鐘', '整點和半點', lim=12)
    tms = b.distinct(lambda: (ri(1, 12), 0), 3) + b.distinct(lambda: (ri(1, 12), 30), 3)   # 前 3 題整點（9-2）、後 3 題半點（9-3）
    for h, m in tms:
        wr = {lab_time(h % 12 + 1, m), lab_time(h, 30 - m), lab_time((h + 5) % 12 + 1, m), lab_time((h + 10) % 12 + 1, m)}
        if m == 30: wr.add(lab_time(h % 12 + 1, 30))
        b.choice(u, f'現在是幾點？{{{{clock:{h}:{m}}}}}', lab_time(h, m), b.wrongs(lab_time(h, m), sorted(wr), 2))
    for m in [0, 30]:
        h = ri(1, 12)
        cand = [f'{{{{clock:{x}:{y}}}}}' for x, y in [(h % 12 + 1, m), ((h + 10) % 12 + 1, m), (h, 30 - m)]]
        b.choice(u, f'哪一個時鐘是 {lab_time(h, m)}？', f'{{{{clock:{h}:{m}}}}}', b.sample(cand, 2))
    h = ri(1, 12); b.fill(u, f'短針指著 {h}，長針指著 12，是 {{}} 點。', [h])
    h = ri(1, 12); b.fill(u, f'{{{{clock:{h}:0}}}}現在是 {{}} 點。', [h])
    h = ri(1, 12); b.fill(u, f'{{{{clock:{h}:30}}}}現在是 {{}} 點半。', [h])
    b.tf(u, '整點的時候，長針指著 12。', True)
    ok = coin(); b.tf(u, f'半點的時候，長針指著 {6 if ok else pick([3, 9, 12])}。', ok)
    tms = b.distinct(lambda: (ri(1, 12), pick([0, 30])), 3)
    b.match(u, '連連看：時鐘和時間', [(f'{{{{clock:{h}:{m}}}}}', lab_time(h, m)) for h, m in tms])

    # ---------- 10 總複習 ----------
    u = b.unit('u10', '加減總複習', '判斷用加法還是減法、列算式', lim=10)
    for op in '+-+-+-':
        a_, b_ = g10(op)
        b.fill(u, f'{a_} {op} {b_} = {{}}', [a_ + b_ if op == '+' else a_ - b_], big=True)
    x = ri(1, 4); y = ri(1, 4); z = ri(1, 10 - x - y) if x + y < 10 else 0
    b.fill(u, f'{x} + {y} + {z} = {{}}', [x + y + z], big=True)
    x = ri(5, 10); y = ri(1, 4); z = ri(1, x - y)
    b.fill(u, f'{x} - {y} - {z} = {{}}', [x - y - z], big=True)
    a_, b_ = g10('-'); b.add(u, type='write', q=f'公車上有 {a_} 個人，到站後下車 {b_} 個人，車上還有幾個人？\n請寫算式和答案。', a=a_ - b_, op='-', unit='人')
    a_, b_ = g10('+'); b.add(u, type='write', q=f'〈主角〉有 {a_} 張貼紙，姊姊又送她 {b_} 張，〈主角〉現在有幾張貼紙？\n請寫算式和答案。', a=a_ + b_, op='+', unit='張')
    a_, b_ = g10('-'); b.add(u, type='write', q=f'籃子裡有 {a_} 顆橘子，拿走 {b_} 顆，還剩幾顆？\n請寫算式和答案。', a=a_ - b_, op='-', unit='顆')
    for op in '+-?':
        op = pick('+-') if op == '?' else op
        a_, b_ = g10(op); v = a_ + b_ if op == '+' else a_ - b_
        r = max(0, min(10, v + pick([-1, 0, 1, 2, -2])))
        b.cmp(u, f'比大小：{a_} {op} {b_} ○ {r}', v, r)
    a_, b_ = g10('+'); v = a_ + b_; ok = coin()
    w = v if ok else pick([x for x in (v - 1, v + 1) if 0 <= x <= 9])
    c_ = ri(max(w, 1), 10); b.tf(u, f'{a_} + {b_} 和 {c_} - {c_ - w} 的答案一樣。', ok)
    a_, b_ = g10('-'); v = a_ - b_; c_ = ri(0, 5); d_ = ri(0, 5)
    w = pick(['大', '小'])
    if v == c_ + d_: d_ += 1
    b.tf(u, f'{a_} - {b_} 比 {c_} + {d_} {w}。', (v > c_ + d_) == (w == '大'))
    a_, b_ = sorted(b.sample(range(1, 11), 2), reverse=True)
    b.choice(u, f'哥哥有 {a_} 顆球，弟弟有 {b_} 顆球，哥哥比弟弟多幾顆？', f'{a_ - b_} 顆', b.wrongs(f'{a_ - b_} 顆', [f'{b_} 顆', f'{a_ + b_} 顆', f'{a_} 顆', f'{a_ - b_ + 1} 顆'], 2))

    # ---------- 加減應用題加強（2026-12-02 新增）----------
    ADD_T = [
        ('{n}有 {a} 個橡皮擦，{m}有 {b} 個橡皮擦，兩個人合起來有幾個？', '個', '合起來'),
        ('籃子裡有 {a} 顆橘子，{n}又放進去 {b} 顆，現在籃子裡有幾顆？', '顆', '又放進去'),
        ('公園裡有 {a} 隻小狗在玩，又跑來 {b} 隻，現在有幾隻小狗？', '隻', '又來了'),
        ('{n}有 {a} 張貼紙，{m}比{n}多 {b} 張，{m}有幾張貼紙？', '張', '比多'),
        ('花瓶裡有 {a} 朵紅花和 {b} 朵黃花，一共有幾朵花？', '朵', '兩種合起來'),
        ('{n}早上吃了 {a} 顆葡萄，下午又吃了 {b} 顆，一共吃了幾顆？', '顆', '先後合起來'),
        ('停車場有 {a} 輛車，又開進來 {b} 輛，現在有幾輛車？', '輛', '又來了'),
        ('書架上層有 {a} 本書，下層有 {b} 本書，書架上一共有幾本書？', '本', '兩種合起來'),
        ('{n}吃掉 {b} 塊餅乾以後，還剩下 {a} 塊，{n}原來有幾塊餅乾？', '塊', '原來有幾個'),
        ('魚缸裡有 {a} 條金魚，{n}又買了 {b} 條放進去，現在魚缸裡有幾條金魚？', '條', '又放進去'),
        ('{n}拍了 {a} 下球，{m}比{n}多拍 {b} 下，{m}拍了幾下？', '下', '比多'),
        ('教室裡有 {a} 個男生和 {b} 個女生，一共有幾個小朋友？', '個', '兩種合起來'),
        ('{n}有 {a} 元，媽媽又給{n} {b} 元，{n}現在有幾元？', '元', '又給'),
        ('樹上有 {a} 顆蘋果，地上有 {b} 顆蘋果，一共有幾顆蘋果？', '顆', '兩種合起來'),
    ]
    SUB_T = [
        ('盤子裡有 {a} 塊餅乾，{n}吃掉 {b} 塊，盤子裡還剩幾塊？', '塊', '拿走'),
        ('電線上有 {a} 隻小鳥，飛走了 {b} 隻，還剩幾隻？', '隻', '離開'),
        ('{n}有 {a} 枝鉛筆，送給{m} {b} 枝，{n}還剩幾枝？', '枝', '送走'),
        ('{n}有 {a} 顆彈珠，{m}有 {b} 顆彈珠，{n}比{m}多幾顆？', '顆', '比多少'),
        ('紅色氣球有 {a} 個，藍色氣球有 {b} 個，藍色氣球比紅色氣球少幾個？', '個', '比少'),
        ('教室裡有 {a} 個小朋友，其中 {b} 個是男生，女生有幾個？', '個', '其中一部分'),
        ('{n}想收集 {a} 張卡片，現在已經有 {b} 張，還差幾張？', '張', '還差幾個'),
        ('{n}有 {a} 元，{m}比{n}少 {b} 元，{m}有幾元？', '元', '比少'),
        ('公車上有 {a} 個人，到站後下車 {b} 個人，車上還有幾個人？', '人', '離開'),
        ('一盒雞蛋有 {a} 顆，不小心打破了 {b} 顆，沒有破的有幾顆？', '顆', '其中一部分'),
        ('{n}有 {a} 張色紙，做勞作用掉 {b} 張，還剩幾張？', '張', '用掉'),
        ('池塘裡有 {a} 隻鴨子，其中 {b} 隻在岸上，在水裡的有幾隻？', '隻', '其中一部分'),
        ('{n}跳繩跳了 {a} 下，{m}跳了 {b} 下，{m}比{n}少跳幾下？', '下', '比少'),
        ('冰箱裡有 {a} 瓶牛奶，喝掉了 {b} 瓶，還剩幾瓶？', '瓶', '拿走'),
    ]
    BOTH = {'+': ADD_T, '-': SUB_T}
    CHAIN_T = {
        '++': ['停車場有 {a} 輛車。\n開進來 {b} 輛，現在有 {} 輛。\n又開進來 {c} 輛，現在有 {} 輛。',
               '書架上有 {a} 本書。\n爸爸放上去 {b} 本，現在有 {} 本。\n媽媽又放上去 {c} 本，現在有 {} 本。',
               '{n}有 {a} 顆彈珠。\n{m}送給{n} {b} 顆，現在有 {} 顆。\n阿嬤又送給{n} {c} 顆，現在有 {} 顆。'],
        '--': ['盤子裡本來有 {a} 顆糖果。\n{n}吃掉 {b} 顆，剩下 {} 顆。\n又吃掉 {c} 顆，剩下 {} 顆。',
               '籃子裡有 {a} 顆蘋果。\n{n}拿走 {b} 顆，剩下 {} 顆。\n{m}又拿走 {c} 顆，剩下 {} 顆。',
               '{n}有 {a} 張色紙。\n做花用掉 {b} 張，剩下 {} 張。\n做星星又用掉 {c} 張，剩下 {} 張。'],
        '+-': ['公車上有 {a} 個人。\n到站後上車 {b} 個人，車上有 {} 個人。\n下一站下車 {c} 個人，車上還有 {} 個人。',
               '{n}有 {a} 元。\n媽媽給{n} {b} 元，現在有 {} 元。\n買鉛筆花了 {c} 元，剩下 {} 元。'],
        '-+': ['樹上有 {a} 隻小鳥。\n飛走了 {b} 隻，剩下 {} 隻。\n又飛來 {c} 隻，現在有 {} 隻。',
               '冰箱裡有 {a} 瓶牛奶。\n喝掉了 {b} 瓶，剩下 {} 瓶。\n媽媽又買了 {c} 瓶放進去，現在有 {} 瓶。'],
    }

    def g3(ops):
        while True:
            a = ri(1, 10); b_ = ri(1, 6); c = ri(1, 6)
            x = a + b_ if ops[0] == '+' else a - b_
            y = x + c if ops[1] == '+' else x - c
            if 0 < x <= 10 and 0 <= y <= 10 and (ops[0] == '+' or a >= 4):
                return a, b_, c, x, y

    U = {x['id']: x for x in b.units}
    u6, u7, u10 = U['u6'], U['u7'], U['u10']
    for t in ADD_T: b.story_write(u6, t, '+', g10)
    for _ in range(3): b.story_pick(u6, ADD_T, '+', g10)
    for t in CHAIN_T['++']: b.chain(u6, t, '++', g3)
    for t in SUB_T: b.story_write(u7, t, '-', g10)
    for _ in range(3): b.story_pick(u7, SUB_T, '-', g10)
    for t in CHAIN_T['--']: b.chain(u7, t, '--', g3)
    # 總複習：加減混在一起，每次隨機出加法或減法的情境
    for _ in range(8): b.story_judge(u10, BOTH, '?', g10)
    for _ in range(14): b.story_write(u10, BOTH, '?', g10)
    for _ in range(4): b.story_pick(u10, BOTH, '?', g10)
    for ops in ['+-', '-+']:
        for t in CHAIN_T[ops]: b.chain(u10, t, ops, g3)
    b.chain(u10, CHAIN_T['--'][0], '--', g3)
    b.chain(u10, CHAIN_T['++'][0], '++', g3)

    # ---------- 一上補充題型（2026-12-02 第二次新增）----------
    u = U['u1']
    n = ri(1, 9); b.fill(u, f'比 {n} 多 1 的數是 {{}}，比 {n} 少 1 的數是 {{}}', [n + 1, n - 1])
    n = ri(0, 8); d = ri(1, 10 - n) if n < 10 else 1; d = min(d, 3); b.fill(u, f'比 {n} 多 {d} 的數是 {{}}', [n + d])
    n = ri(3, 10); d = ri(1, 3); b.fill(u, f'比 {n} 少 {d} 的數是 {{}}', [n - d])
    n = ri(0, 8); b.fill(u, f'{n} 和 {n + 2} 中間的數是 {{}}', [n + 1])
    for A, B_, an, bn, wA, wB in [('🐰', '🥕', '兔子', '紅蘿蔔', '隻', '根'), ('🐶', '🦴', '小狗', '骨頭', '隻', '根')]:
        x, y = b.sample(range(2, 11), 2)
        if coin(): b.fill(u, f'{{{{pics:{A}:{x}}}}}\n{{{{pics:{B_}:{y}}}}}\n一{wA}{an}配一{wB}{bn}，' + (f'{an}比{bn}多 {{}} {wA}' if x > y else f'{bn}比{an}多 {{}} {wB}'), [abs(x - y)])
        else: b.fill(u, f'{{{{pics:{A}:{x}}}}}\n{{{{pics:{B_}:{y}}}}}\n一{wA}{an}配一{wB}{bn}，' + (f'{bn}比{an}少 {{}} {wB}' if x > y else f'{an}比{bn}少 {{}} {wA}'), [abs(x - y)])
    p, q = ri(1, 5), ri(1, 5); it = sh(['🐱'] * p + ['🐶'] * q)
    b.fill(u, f'數一數：{{{{items:{",".join(it)}}}}}🐱 有 {{}} 隻，🐶 有 {{}} 隻', [p, q])
    n = ri(1, 8); b.choice(u, f'哪一個數比 {n} 大，又比 {n + 2} 小？', str(n + 1), [str(n), str(n + 2)] if coin() else [str(n - 1 if n > 0 else n + 3), str(n + 2)])
    b.tf(u, '0 表示一個都沒有。', True)
    b.order_nums(u, '從大排到小，依序點一點', b.sample(range(0, 11), 5), desc=True)

    u = U['u2']
    p3 = b.sample(['〈主角〉', '小美', '小明', '哥哥', '妹妹'], 3)
    w = pick(['高', '矮'])
    b.choice(u, f'{p3[0]}比{p3[1]}高，{p3[1]}比{p3[2]}高，誰最{"矮" if w == "矮" else "高"}？', p3[2] if w == '矮' else p3[0], [p3[1], p3[0] if w == '矮' else p3[2]])
    p3 = b.sample(['〈主角〉', '姊姊', '弟弟', '哥哥', '妹妹'], 3)
    b.choice(u, f'{p3[0]}比{p3[1]}長得高，{p3[1]}比{p3[2]}長得高，誰最高？', p3[0], p3[1:])
    n = ri(2, 9); b.fill(u, f'紙條有幾格長？{{{{gridbar:{n}:{pick(COLORS)}:10}}}}有 {{}} 格長', [n])
    x, y = sorted(b.sample(range(2, 10), 2), reverse=True)
    b.fill(u, f'紅色{{{{gridbar:{x}:#f28b82:10}}}}藍色{{{{gridbar:{y}:#8ab4f8:10}}}}紅色比藍色長 {{}} 格', [x - y])
    b.tf(u, '彎彎的繩子要拉直，才能比長短。', True)
    b.choice(u, '比長短的時候，哪一種方法是對的？', '一端對齊，再看另一端', ['隨便放著看', '只看哪一條比較粗'])
    ls = b.sample(range(2, 9), 3)
    b.order(u, '從長排到短，依序點一點', [(l, f'{{{{bar:{l}:{c}}}}}') for l, c in zip(ls, COLORS)], desc=True)

    u = U['u3']
    rows = [b.sample(FRUITS, 3), b.sample(ANIMALS, 3), b.sample(VEHICLES, 3)]
    SH = ';'.join(','.join(r) for r in rows)
    j = ri(0, 2); b.choice(u, f'看架子回答：{{{{shelf:{SH}}}}}{rows[1][j]} 的上面是什麼？', rows[0][j], [rows[2][j], rows[1][(j + 1) % 3]])
    j = ri(0, 2); b.choice(u, f'看架子回答：{{{{shelf:{SH}}}}}{rows[1][j]} 的下面是什麼？', rows[2][j], [rows[0][j], rows[1][(j + 2) % 3]])
    j = ri(0, 2); others = [x for x in rows[2] if x != rows[2][j]]
    b.choice(u, f'看架子回答：{{{{shelf:{SH}}}}}最下面一層，從左邊數來第 {j + 1} 個是什麼？', rows[2][j], [others[0], rows[1][j]])
    i = ri(0, 2); e = pick(rows[i])
    b.fill(u, f'看架子回答：{{{{shelf:{SH}}}}}{e} 在從上面數來第 {{}} 層', [i + 1])
    f_, k_ = ri(1, 4), ri(1, 4)
    b.fill(u, f'小朋友排成一排，〈主角〉前面有 {f_} 個人，後面有 {k_} 個人，這一排一共有 {{}} 個人。', [f_ + k_ + 1])
    k = ri(2, 6); g = ri(1, 2)
    b.fill(u, f'小明排第 {k} 個，小美排在小明後面，中間隔 {g} 個人，小美排第 {{}} 個。', [k + g + 1])
    row = b.sample(ANIMALS, 5); k = ri(0, 4)
    b.fill(u, f'{{{{row:{",".join(row)}}}}}{row[k]} 從左邊數來是第 {k + 1} 個，從右邊數來是第 {{}} 個', [5 - k])

    u = U['u4']
    for pos in ['r', 'l', 't', 'r']:
        t = ri(4, 10); l = ri(1, t - 1); r = t - l
        if pos == 'r': b.fill(u, f'看分合圖：{{{{split:{t}:{l}:□}}}}? 是 {{}}', [r])
        elif pos == 'l': b.fill(u, f'看分合圖：{{{{split:{t}:□:{r}}}}}? 是 {{}}', [l])
        else: b.fill(u, f'看分合圖：{{{{split:□:{l}:{r}}}}}? 是 {{}}', [t])
    l = ri(1, 9)
    wr = [f'{x} 和 {y}' for x in range(1, 10) for y in range(1, 10) if x + y in (8, 9, 11)]
    b.choice(u, '哪一組合起來是 10？', f'{l} 和 {10 - l}', b.wrongs('', wr, 2))
    p1, p2 = b.sample(range(1, 10), 2)
    b.fill(u, f'10 可以分成 {p1} 和 {{}}，也可以分成 {p2} 和 {{}}', [10 - p1, 10 - p2])
    t = ri(5, 10); p = ri(1, t - 1)
    b.fill(u, f'{{{{pics:🍓:{t}}}}}{t} 顆草莓放在兩個盤子，一個盤子 {p} 顆，另一個盤子 {{}} 顆', [t - p])

    u = U['u5']
    b.choice(u, '哪一個是球？', '{{solid:ball}}', ['{{solid:cyl}}', '{{solid:box}}'])
    b.choice(u, '哪一個的形狀和罐頭 🥫 一樣？', '{{solid:cyl}}', ['{{solid:ball}}', '{{solid:cube}}'])
    b.choice(u, '哪一個像箱子 📦 的形狀？', '{{solid:box}}', ['{{solid:ball}}', '{{solid:cyl}}'])
    for kind in ['ab', 'aab']:
        A, B_, C = b.sample(['circle', 'square', 'triangle', 'rect'], 3)
        unit_ = [A, B_] if kind == 'ab' else [A, A, B_]
        n = ri(len(unit_) + 2, len(unit_) * 2 + 1)
        seq = [unit_[i % len(unit_)] for i in range(n)]; nxt = unit_[n % len(unit_)]
        opts = sh([nxt] + [x for x in (A, B_, C) if x != nxt][:2])
        b.choice_fixed(u, f'照規律，下一個是哪一個圖形？{{{{shapes:{",".join(seq)}}}}}', [f'{{{{shape:{k}}}}}' for k in opts], opts.index(nxt))
    b.fill(u, '這個圖用了幾個三角形？{{fig:rocket}}有 {} 個', [3])
    b.fill(u, '這個圖用了幾個圓形？{{fig:robot}}有 {} 個', [2])
    key, name, n = pick(SHAPES)
    others = [f'{{{{shape:{k}}}}}' for k, _, m in SHAPES if m != n] + ['{{shape:circle}}']
    b.choice(u, f'哪一個圖形有 {n} 個角？', f'{{{{shape:{key}}}}}', b.wrongs('', others, 2) if len(set(others)) >= 2 else others)
    key, name, n = pick(SHAPES + [('circle', '圓形', 0)]); m = n if coin() else pick([x for x in (0, 3, 4) if x != n])
    b.tf(u, f'{name}有 {m} 個角。' if m else f'{name}沒有角。', m == n)

    u = U['u6']
    for e, un in b.sample([('🐟', '條'), ('🌷', '朵'), ('🐥', '隻'), ('🍎', '顆'), ('🎈', '個')], 3):
        a_, b_ = g10('+')
        b.add(u, type='write', q=f'看圖寫加法算式：\n{{{{pics:{e}:{a_}}}}} 和 {{{{pics:{e}:{b_}}}}}\n合起來有幾{un}？請寫算式和答案。', a=a_ + b_, op='+', unit=un)
    b.tf(u, '任何數加 0，答案還是原來的數。', True)
    a_, b_ = b.sample(range(1, 6), 2); b.fill(u, f'{a_} + {b_} = {b_} + {{}}', [a_], big=True)
    a_, b_ = g10('+'); s = a_ + b_
    if s < 3: a_, b_, s = 2, 2, 4
    c_ = pick([x for x in range(1, s) if x != a_ and x != b_] or [1])
    wr = [f'{x} + {y}' for x in range(1, 9) for y in range(1, 9) if x + y in (s - 1, s + 1) and x + y <= 10]
    b.choice(u, f'哪一個算式的答案和 {a_} + {b_} 一樣？', f'{c_} + {s - c_}', b.wrongs('', wr, 2))

    u = U['u7']
    a_, b_ = g10('-'); e = pick(['🍪', '🍬'])
    b.add(u, type='write', q=f'看圖寫減法算式：\n有 {{{{pics:{e}:{a_}}}}}\n吃掉了 {{{{pics:{e}:{b_}}}}}\n還剩幾{"塊" if e == "🍪" else "顆"}？請寫算式和答案。', a=a_ - b_, op='-', unit='塊' if e == '🍪' else '顆')
    a_, b_ = g10('-'); e = pick(['🎈', '🐦'])
    b.add(u, type='write', q=f'看圖寫減法算式：\n有 {{{{pics:{e}:{a_}}}}}\n飛走了 {{{{pics:{e}:{b_}}}}}\n還剩幾{"個" if e == "🎈" else "隻"}？請寫算式和答案。', a=a_ - b_, op='-', unit='個' if e == '🎈' else '隻')
    x, y = sorted(b.sample(range(1, 11), 2), reverse=True)
    b.add(u, type='write', q=f'{{{{pics:🐥:{x}}}}}\n{{{{pics:🐸:{y}}}}}\n🐥 比 🐸 多幾隻？請寫算式和答案。', a=x - y, op='-', unit='隻')
    x, y = sorted(b.sample(range(1, 11), 2))
    b.add(u, type='write', q=f'{{{{pics:🍎:{x}}}}}\n{{{{pics:🍊:{y}}}}}\n🍎 比 🍊 少幾顆？請寫算式和答案。', a=y - x, op='-', unit='顆')
    b.tf(u, '一個數減掉自己，答案是 0。', True)
    n = ri(1, 10); b.fill(u, f'{n} - {{}} = {n}', [0], big=True)

    u = U['u8']
    st = pick([0, 10]); A, B_ = sorted(b.sample([x for x in range(st + 1, st + 21) if x % 5], 2))
    b.fill(u, f'數線上的 A 和 B 是多少？{{{{nline:{st}:{st + 20}:5:A={A},B={B_}}}}}A 是 {{}}，B 是 {{}}', [A, B_])
    t, o = ri(1, 2), ri(1, 9); e = pick(['🍬', '🍪', '🍓'])
    b.fill(u, f'一包有 10 顆。{{{{packs:{e}:{t}:{o}}}}}一共有 {{}} 顆', [t * 10 + o])
    n = ri(10, 26); b.fill(u, f'比 {n} 大、比 {n + 3} 小的數有 {n + 1} 和 {{}}', [n + 2])
    n = ri(10, 26); x = ri(n + 1, n + 2)
    b.choice(u, f'哪一個數在 {n} 和 {n + 3} 中間？', str(x), [str(n - 1), str(n + 4)])
    t = ri(1, 3); b.fill(u, f'{t} 個十是 {{}}', [t * 10])

    u = U['u9']
    b.order(u, '早上的事情，先做的排前面，依序點一點', [(1, '🌅 起床'), (2, '🪥 刷牙'), (3, '🍳 吃早餐'), (4, '🎒 上學')])
    h = ri(1, 11)
    b.choice(u, f'{h} 點半的時候，短針指在哪裡？', f'{h} 和 {h + 1} 的中間', [f'剛好指著 {h}', f'剛好指著 {h + 1}'])
    h = ri(1, 12)
    b.choice(u, f'哪一個時鐘是 {h} 點半？', f'{{{{clock:{h}:30}}}}', [f'{{{{clock:{h}:0}}}}', f'{{{{clock:{(h + 10) % 12 + 1}:30}}}}'])
    b.tf(u, '長針比短針長。', True)

    u = U['u10']
    for op in '+--' if coin() else '+-+':
        a_, b_ = g10(op); v = a_ + b_ if op == '+' else a_ - b_
        if op == '+' and v == a_ - b_: b_ += 0
        b.choice_fixed(u, f'{a_} ○ {b_} = {v}，○ 裡要填什麼？', ['+', '-'], 0 if op == '+' else 1, big=True)
    for op in '-+':
        a_, b_ = g10(op); v = a_ + b_ if op == '+' else a_ - b_
        e, un, nn = pick([('糖', '顆', '吃掉'), ('鳥', '隻', '飛走了'), ('球', '顆', '送走')])
        add_s = {'糖': '又買了', '鳥': '又飛來', '球': '又買了'}[e]
        right = f'有 {a_} {un}{e}，{nn} {b_} {un}' if op == '-' else f'有 {a_} {un}{e}，{add_s} {b_} {un}'
        wrong = f'有 {a_} {un}{e}，{add_s} {b_} {un}' if op == '-' else f'有 {a_} {un}{e}，{nn} {b_} {un}'
        b.choice(u, f'哪一個故事可以用 {a_} {op} {b_} = {v} 來算？', right, [wrong])
    a_, b_ = g10('+'); c_, d_ = g10('-')
    b.cmp(u, f'比大小：{a_} + {b_} ○ {c_} - {d_}', a_ + b_, c_ - d_)

    # ---------- 連連看、畫圖題、是非題補充與題型比例（2026-12-04 新增）----------
    u = U['u1']; u['mix'] = QT.MIX_NUM
    ns = b.sample(range(1, 11), 4); es = b.sample(ANIMALS, 4)
    b.match(u, '連連看：數一數，和數字配一配', [(f'{{{{pics:{e}:{n}}}}}', n) for e, n in zip(es, ns)])
    b.match(u, '連連看：數字和國字配一配', [(n, ZH[n]) for n in b.sample(range(1, 11), 4)])
    b.match(u, '連連看：十格框裡有幾個？', [(f'{{{{tenframe:{n}:0}}}}', n) for n in b.sample(range(1, 11), 4)])
    pairs = []
    for r in b.sample(range(0, 11), 4):
        d = ri(1, 2)
        if r - d >= 0 and (r + d > 10 or coin()): pairs.append((f'比 {r - d} 多 {d}', r))
        else: pairs.append((f'比 {r + d} 少 {d}', r))
    b.match(u, '連連看：算一算是多少？', pairs)
    b.draw_count(u, 3, 10)
    b.draw_count(u, 3, 10)
    b.draw_more(u, 2, 6)
    x, y = b.sample(range(0, 11), 2); w = pick(['大', '小'])
    b.tf(u, f'{x} 比 {y} {w}。', (x > y) == (w == '大'))
    n = ri(2, 9); e = pick(FRUITS); m = n if coin() else n + pick([-1, 1])
    b.tf(u, f'{{{{pics:{e}:{n}}}}}有 {m} 個。', m == n)
    n = ri(1, 10); m = n - 1 if coin() else pick([x for x in (n + 1, n - 2) if 0 <= x <= 10])
    b.tf(u, f'{n} 的前一個數是 {m}。', m == n - 1)

    u = U['u2']; u['mix'] = QT.MIX_CONCEPT
    b.match(u, '連連看：紙條有幾格長？', [(f'{{{{gridbar:{n}:{c}:9}}}}', f'{n} 格') for n, c in zip(b.sample(range(2, 10), 3), COLORS)])
    b.match(u, '連連看：用迴紋針量，有幾個長？', [(f'{{{{measure:{n}}}}}', f'{n} 個') for n in b.sample(range(2, 8), 3)])
    b.match(u, '連連看：意思相反的配一對', b.sample([('高', '矮'), ('長', '短'), ('多', '少'), ('大', '小'), ('胖', '瘦')], 4))
    b.tf(u, '比長短的時候，要把一端對齊。', True)
    x, y = b.sample(range(2, 9), 2); w = pick(['長', '短'])
    b.tf(u, f'紅色{{{{gridbar:{x}:#f28b82:9}}}}藍色{{{{gridbar:{y}:#8ab4f8:9}}}}紅色比藍色{w}。', (x > y) == (w == '長'))

    u = U['u3']; u['mix'] = QT.MIX_CONCEPT
    row = b.sample(ANIMALS, 4)
    lab = [('左', 1), ('左', 2), ('左', 3), ('右', 1), ('右', 2), ('右', 3)]
    pairs, used = [], set()
    for s_, k in b.sh(lab):
        e = row[k - 1] if s_ == '左' else row[4 - k]
        if e in used: continue
        used.add(e); pairs.append((f'{s_}邊數來第 {k} 個', e))
        if len(pairs) == 4: break
    b.match(u, f'連連看：看這一排{{{{row:{",".join(row)}}}}}', pairs)
    b.match(u, '連連看：意思相反的配一對', b.sample([('上', '下'), ('前', '後'), ('左', '右'), ('裡', '外')], 3))
    rows = [b.sample(FRUITS, 3), b.sample(ANIMALS, 3), b.sample(VEHICLES, 3)]
    SH2 = ';'.join(','.join(r) for r in rows)
    cells = b.sample([(i, j) for i in range(3) for j in range(3)], 3)
    b.match(u, f'連連看：看架子{{{{shelf:{SH2}}}}}', [(f'第 {i + 1} 層第 {j + 1} 個', rows[i][j]) for i, j in cells])
    row = b.sample(ANIMALS, 5); k = ri(0, 4)
    b.tf(u, f'{{{{row:{",".join(row)}}}}}{row[k]} 在正中間。', k == 2)
    row = b.sample(ANIMALS, 5); k = ri(0, 4); m = ri(1, 5)
    b.tf(u, f'{{{{row:{",".join(row)}}}}}{row[k]} 從右邊數來是第 {m} 個。', 5 - k == m)

    u = U['u4']; u['mix'] = {'match': 2, 'tf': 2, 'choice': 2, 'fill': 4}
    for _ in range(3):
        t = ri(5, 10); ls = b.sample(range(0 if t == 5 else 1, t + (t == 5)), 4)
        b.match(u, f'連連看：合起來是 {t} 的配一對', [(l, t - l) for l in ls])
    for _ in range(2):
        t = ri(4, 10); p = ri(1, t - 1); ok = coin()
        r = t - p if ok else pick([x for x in (t - p - 1, t - p + 1) if x >= 0])
        b.tf(u, f'{t} 可以分成 {p} 和 {r}。', ok)
    x = ri(1, 9); ok = coin(); y = 10 - x if ok else pick([v for v in (9 - x, 11 - x) if v >= 0])
    b.tf(u, f'{x} 和 {y} 合起來是 10。', ok)

    u = U['u5']; u['mix'] = QT.MIX_CONCEPT
    b.match(u, '連連看：有幾個角？', [('{{shape:triangle}}', '3 個角'), (f'{{{{shape:{pick(["square", "rect"])}}}}}', '4 個角'), ('{{shape:circle}}', '沒有角')])
    b.match(u, '連連看：東西的形狀像哪一個？', [(pick(['🎁', '📦']), '{{solid:box}}'), (pick(['🥫', '🧻']), '{{solid:cyl}}'), (pick(['⚽', '🏀', '🍊']), '{{solid:ball}}')])
    b.match(u, '連連看：會不會滾？', [('{{solid:ball}}', '怎麼放都會滾'), ('{{solid:cyl}}', '躺下來會滾'), (f'{{{{solid:{pick(["box", "cube"])}}}}}', '不會滾')])

    u = U['u6']; u['mix'] = QT.MIX_CALC
    for _ in range(2):
        b.match(u, '連連看：算式和答案', [(f'{x} + {y}', s) for x, y, s in add_pairs(4, 2, 10)])
    ps = b.distinct(lambda: (ri(1, 7), ri(1, 3)), 3, key=lambda p: p[0] + p[1])
    b.match(u, '連連看：圖和算式配一配', [(f'{{{{tenframe:{x}:{y}}}}}', f'{x} + {y}') for x, y in ps])
    pairs = []
    for x, y, s in add_pairs(4, 3, 10):
        z = pick([v for v in range(1, s) if v != x and v != y] or [s - 1]); pairs.append((f'{x} + {y}', f'{z} + {s - z}'))
    b.match(u, '連連看：答案一樣的配一對', pairs)
    sts = [('有 {a} 隻鳥，又飛來 {b} 隻'), ('有 {a} 顆糖，又買了 {b} 顆'), ('{a} 個男生和 {b} 個女生'), ('有 {a} 條魚，又游來 {b} 條')]
    ps = b.distinct(lambda: g10('+'), 3)
    b.match(u, '連連看：故事和算式配一配', [(t.replace('{a}', str(x)).replace('{b}', str(y)), f'{x} + {y}') for t, (x, y) in zip(b.sample(sts, 3), ps)])
    for t in QT.DRAW_ADD: b.draw_add(u, t, g10)
    for _ in range(2):
        a_, b_ = g10('+'); ok = coin(); s = a_ + b_ if ok else pick([x for x in (a_ + b_ - 1, a_ + b_ + 1) if x <= 10 and x != a_ + b_])
        b.tf(u, f'{a_} + {b_} = {s}', ok)
    a_, b_ = b.sample(range(1, 9), 2)
    if a_ + b_ > 10: a_, b_ = a_ // 2 + 1, b_ // 2
    if coin(): b.tf(u, f'{a_} + {b_} 和 {b_} + {a_} 的答案一樣。', True)
    else: b.tf(u, f'{a_} + {b_} 和 {a_} + {b_ + 1} 的答案一樣。', False)

    u = U['u7']; u['mix'] = QT.MIX_CALC
    for _ in range(2):
        b.match(u, '連連看：算式和答案', [(f'{a} - {c}', d) for a, c, d in sub_pairs(4, 2, 10)])
    pairs = []
    for a, c, d in sub_pairs(4, 3, 10):
        z = pick([v for v in range(d + 1, 11) if v != a] or [d]); pairs.append((f'{a} - {c}', f'{z} - {z - d}'))
    b.match(u, '連連看：答案一樣的配一對', pairs)
    sts = ['有 {a} 顆糖，吃掉 {b} 顆', '有 {a} 隻鳥，飛走 {b} 隻', '有 {a} 個人，下車 {b} 個', '有 {a} 個氣球，破了 {b} 個']
    ps = b.distinct(lambda: g10('-'), 3)
    b.match(u, '連連看：故事和算式配一配', [(t.replace('{a}', str(x)).replace('{b}', str(y)), f'{x} - {y}') for t, (x, y) in zip(b.sample(sts, 3), ps)])
    ps = b.distinct(lambda: (lambda x: (x, ri(1, 9 - x)))(ri(1, 8)), 3, key=lambda p: p[0] + p[1])
    b.match(u, '連連看：同一家的加法和減法', [(f'{x} + {y} = {x + y}', f'{x + y} - {y} = {x}') for x, y in ps])
    for t in QT.DRAW_SUB: b.draw_sub(u, t, g10)
    for _ in range(2):
        a_, b_ = g10('-'); ok = coin(); d = a_ - b_ if ok else pick([x for x in (a_ - b_ - 1, a_ - b_ + 1) if x >= 0])
        b.tf(u, f'{a_} - {b_} = {d}', ok)
    n = ri(1, 10); ok = coin()
    b.tf(u, f'{n} - 0 = {n if ok else 0}', ok)

    u = U['u8']; u['mix'] = QT.MIX_NUM
    b.match(u, '連連看：圖和數配一配', [(f'{{{{tens:{n // 10}:{n % 10}}}}}', n) for n in b.sample(range(10, 31), 3)])
    b.match(u, '連連看：十和一', [((f'{n // 10} 個十和 {n % 10} 個一' if n % 10 else f'{n // 10} 個十'), n) for n in b.sample(range(10, 31), 3)])
    e = pick(['🍬', '🍪', '🍓'])
    b.match(u, '連連看：一包有 10 顆', [(f'{{{{packs:{e}:{n // 10}:{n % 10}}}}}', n) for n in b.sample(range(11, 30), 3)])
    for lo, hi in [(21, 29), (11, 19), (21, 29), (11, 29), (21, 29)]:
        b.ring(u, lo, hi)
    x, y = b.sample(range(10, 31), 2); w = pick(['大', '小'])
    b.tf(u, f'{x} 比 {y} {w}。', (x > y) == (w == '大'))
    t, o = ri(1, 2), ri(0, 9); ok = coin(); n = t * 10 + o if ok else o * 10 + t if o * 10 + t != t * 10 + o and o <= 3 else t * 10 + o + 1
    b.tf(u, f'{t} 個十和 {o} 個一是 {n}。', n == t * 10 + o)
    n = ri(11, 30); m = n - 1 if coin() else n + 1
    b.tf(u, f'{n} 的前一個數是 {m}。', m == n - 1)

    u = U['u9']; u['mix'] = QT.MIX_CONCEPT
    for _ in range(2):
        tms = b.distinct(lambda: (ri(1, 12), pick([0, 30])), 3)
        b.match(u, '連連看：時鐘和時間', [(f'{{{{clock:{h}:{m}}}}}', lab_time(h, m)) for h, m in tms])
    b.match(u, '連連看：什麼時候做這件事？', [('🌅 起床', f'早上 {ri(6, 7)} 點'), (pick(['🍱 吃午餐', '😴 睡午覺']), '中午 12 點'), ('🛏️ 睡覺', f'晚上 {ri(8, 10)} 點')])
    h = ri(1, 12); m = pick([0, 30]); ok = coin()
    b.tf(u, f'{{{{clock:{h}:{m}}}}}是 {lab_time(h, m) if ok else lab_time(h, 30 - m)}。', ok)
    h = ri(1, 12); m = pick([0, 30]); ok = coin()
    b.tf(u, f'{{{{clock:{h}:{m}}}}}是 {lab_time(h, m) if ok else lab_time(h % 12 + 1, m)}。', ok)

    u = U['u10']; u['mix'] = QT.MIX_CALC
    pairs, seen = [], set()
    while len(pairs) < 4:
        op = '+-'[len(pairs) % 2]; x, y = g10(op); v = x + y if op == '+' else x - y
        if v in seen: continue
        seen.add(v); pairs.append((f'{x} {op} {y}', v))
    b.match(u, '連連看：算式和答案', pairs)
    pairs = []
    for v in b.sample(range(0, 11), 4):
        k = ri(0, 2)
        if k == 0 and v >= 1: d = ri(1, min(3, v)); pairs.append((f'比 {v + d} 少 {d}' if v + d <= 10 else f'比 {v - d} 多 {d}', v))
        elif k == 1 and v >= 1: x = ri(0, v); pairs.append((f'{x} 和 {v - x} 合起來', v))
        else: x = ri(v, 10); pairs.append((f'{x} 減掉 {x - v}', v))
    b.match(u, '連連看：算一算是多少？', pairs)
    sts = [('有 {a} 隻鴨，又游來 {b} 隻', '+'), ('有 {a} 顆球，送走 {b} 顆', '-'), ('有 {a} 個男生和 {b} 個女生', '+'), ('有 {a} 塊餅乾，吃掉 {b} 塊', '-')]
    pairs, seen = [], set()
    for t, op in b.sample(sts, 3):
        while True:
            x, y = g10(op)
            if (x, y, op) not in seen: break
        seen.add((x, y, op)); pairs.append((t.replace('{a}', str(x)).replace('{b}', str(y)), f'{x} {op} {y}'))
    b.match(u, '連連看：故事和算式配一配', pairs)
    b.draw_add(u, pick(QT.DRAW_ADD), g10)
    b.draw_sub(u, pick(QT.DRAW_SUB), g10)
    b.draw_add(u, pick(QT.DRAW_ADD), g10)
    a_, b_ = g10('+'); s = a_ + b_; ok = coin(); c_ = ri(s, 10) if s <= 10 else 10
    w = s if ok else (s + 1 if s < 10 else s - 1)
    c_ = max(c_, w)
    b.tf(u, f'{a_} + {b_} = {c_} - {c_ - w}', ok)
    a_, b_ = g10('-'); e = pick(['糖', '餅乾']); un = '顆' if e == '糖' else '塊'
    if coin(): b.tf(u, f'有 {a_} {un}{e}，吃掉 {b_} {un}，要用加法算。', False)
    else: b.tf(u, f'有 {a_} {un}{e}，又買了 {b_} {un}，要用加法算。', True)

    # =====================================================================
    # 2026-12-05 對齊翰林一上：補各小節的題目，最後照課本單元、小節重新排列（題號不變）
    # =====================================================================
    RED, GRN, BLU, YEL = '#f28b82', '#81c995', '#8ab4f8', '#fdd663'
    CN = [('紅色', RED), ('綠色', GRN), ('藍色', BLU), ('黃色', YEL)]

    u = U['u1']
    b.sec = '1-1'
    for n in b.sample(range(1, 6), 2):
        b.fill(u, f'數一數，有幾隻？{{{{pics:{pick(ANIMALS)}:{n}}}}}有 {{}} 隻', [n])
    n = ri(1, 5); e = pick(FRUITS); opts = sh([n] + b.sample([x for x in range(1, 6) if x != n], 2))
    b.choice_fixed(u, f'哪一組有 {n} 個？', [f'{{{{pics:{e}:{k}}}}}' for k in opts], opts.index(n))
    b.match(u, '連連看：1～5，數量和數字配一配', [(f'{{{{pics:{e}:{k}}}}}', k) for e, k in zip(b.sample(FRUITS, 4), b.sample(range(1, 6), 4))])
    n = ri(1, 5); m = n if coin() else pick([x for x in (n - 1, n + 1) if 1 <= x <= 5]); e = pick(ANIMALS)
    b.tf(u, f'{{{{pics:{e}:{n}}}}}有 {m} 隻。', m == n)
    k = ri(1, 3); b.fill(u, '從 1 數到 5：' + '，'.join('{}' if i == k else str(i + 1) for i in range(5)), [k + 1])
    b.sec = '1-2'
    for n in b.sample(range(6, 11), 2):
        b.fill(u, f'十格框裡有幾個？{{{{tenframe:{n}:0}}}}有 {{}} 個', [n])
    n = ri(6, 10); e = pick(FRUITS); opts = sh([n] + b.sample([x for x in range(6, 11) if x != n], 2))
    b.choice_fixed(u, f'哪一組有 {n} 個？', [f'{{{{pics:{e}:{k}}}}}' for k in opts], opts.index(n))
    b.match(u, '連連看：6～10，數量和數字配一配', [(f'{{{{pics:{e}:{k}}}}}', k) for e, k in zip(b.sample(FRUITS, 4), b.sample(range(6, 11), 4))])
    b.match(u, '連連看：數字和國字配一配', [(n, ZH[n]) for n in b.sample(range(6, 11), 4)])
    n = ri(6, 10); m = n if coin() else pick([x for x in (n - 1, n + 1) if 6 <= x <= 10])
    b.tf(u, f'{{{{tenframe:{n}:0}}}}十格框裡有 {m} 個。', m == n)
    k = ri(1, 3); b.fill(u, '從 6 數到 10：' + '，'.join('{}' if i == k else str(i + 6) for i in range(5)), [k + 6])
    b.sec = '1-3'
    n = ri(3, 9); b.fill(u, f'{{{{pics:🧒:{n}}}}}每個小朋友拿 1 顆球，要準備 {{}} 顆球。', [n])
    n = ri(3, 9); x = n + pick([-1, 0, 1]) if n < 9 else n + pick([-1, 0])
    b.choice_fixed(u, f'{{{{pics:🐰:{n}}}}}\n{{{{pics:🥕:{x}}}}}\n一隻兔子配一根紅蘿蔔，夠不夠？', ['剛好夠', '不夠', '還多出來'], 0 if x == n else 1 if x < n else 2)
    ns = b.sample(range(1, 11), 3)
    b.match(u, '連連看：點點和數字配一配', [(f'{{{{pics:●:{k}}}}}', k) for k in ns])
    b.draw_count(u, 1, 5)

    u = U['u2']
    b.sec = '2-2'
    for w in ['高', '矮']:
        hs = b.sample(range(3, 9), 3); cs3 = b.sample(CN, 3)
        k = hs.index(max(hs) if w == '高' else min(hs))
        b.choice_fixed(u, f'哪一根柱子最{w}？{{{{talls:{",".join(f"{h}:{c}" for h, (_, c) in zip(hs, cs3))}}}}}', [nm for nm, _ in cs3], k)
    for w in ['厚', '薄']:
        ts = b.sample(range(2, 9), 3); cs3 = b.sample(CN, 3)
        k = ts.index(max(ts) if w == '厚' else min(ts))
        b.choice_fixed(u, f'哪一本書最{w}？{{{{books:{",".join(f"{t}:{c}" for t, (_, c) in zip(ts, cs3))}}}}}', [nm for nm, _ in cs3], k)
    x, y = b.sample(range(1, 6), 2)
    b.choice_fixed(u, '哪一疊積木比較高？', [f'{{{{cubes:{x}}}}}', f'{{{{cubes:{y}}}}}'], 0 if x > y else 1)
    hs = b.sample(range(3, 9), 2); w = pick(['高', '矮'])
    b.tf(u, f'{{{{talls:{hs[0]}:{RED},{hs[1]}:{BLU}}}}}紅色柱子比藍色柱子{w}。', (hs[0] > hs[1]) == (w == '高'))
    ts = b.sample(range(2, 9), 2); w = pick(['厚', '薄'])
    b.tf(u, f'{{{{books:{ts[0]}:{GRN},{ts[1]}:{YEL}}}}}綠色的書比黃色的書{w}。', (ts[0] > ts[1]) == (w == '厚'))
    b.tf(u, '比高矮的時候，要站在同一個平面上，腳底對齊。', True)
    p3 = b.sample(['紅色', '藍色', '黃色', '綠色'], 3); w = pick(['厚', '薄'])
    b.choice(u, f'{p3[0]}的書比{p3[1]}的書厚，{p3[1]}的書比{p3[2]}的書厚，哪一本最{w}？', p3[0] if w == '厚' else p3[2], [p3[1], p3[2] if w == '厚' else p3[0]])
    b.match(u, '連連看：意思相反的配一對', [('高', '矮'), ('厚', '薄'), ('長', '短')])

    u = U['u4']
    b.sec = '4-3'
    n = ri(2, 9); e, un, nm = pick([('🍬', '顆', '糖果'), ('🍪', '塊', '餅乾'), ('🍓', '顆', '草莓')])
    b.fill(u, f'盤子裡有 {n} {un}{nm}{{{{pics:{e}:{n}}}}}全部吃光了，盤子裡剩下 {{}} {un}。', [0])
    n = ri(2, 10); ok = coin(); b.tf(u, f'{n} 可以分成 {n} 和 {0 if ok else 1}。', ok)
    n = ri(1, 10); b.fill(u, f'0 和 {n} 合起來是 {{}}', [n])
    n = ri(2, 10); b.fill(u, f'看分合圖：{{{{split:{n}:{n}:□}}}}? 是 {{}}', [0])
    b.choice(u, '哪一個數比 1 小？', '0', b.sample(['2', '3', '5', '10'], 2))
    b.order_nums(u, '從小排到大，依序點一點', [0] + b.sample(range(1, 11), 3))
    x = ri(1, 10); ok = coin(); w = '大' if ok else '小'
    b.tf(u, f'{x} 比 0 {w}。', ok)

    b.sec = '4-4'
    t = ri(5, 10); l = ri(1, t - 1)
    b.fill(u, f'看分合圖：{{{{split:{t}:{l}:□}}}}? 是 {{}}；{t} 可以分成 {l} 和 {{}}', [t - l, t - l])
    t = ri(4, 10); ls = b.sample(range(0, t + 1), 3)
    b.match(u, f'連連看：{t} 可以分成幾和幾？', [(f'{l} 和 □', f'□ 是 {t - l}') for l in ls])
    t = ri(5, 10); l = ri(1, t - 1); ok = coin(); r = t - l if ok else t - l + pick([-1, 1])
    b.tf(u, f'{{{{split:{t}:{l}:{r}}}}}這個分合圖是對的。', ok)
    t = ri(4, 10); l = ri(1, t - 1)
    b.choice(u, f'{t} 分成 {l} 和幾？', str(t - l), [str(x) for x in b.sample([v for v in range(0, 11) if v != t - l and abs(v - (t - l)) <= 3], 2)])

    u = U['u5']
    b.sec = '5-1'
    GRP = {'ball': ['⚽', '🏀', '🍊', '🌍', '🎾'], 'box': ['📦', '🎁', '🧃', '🧱'], 'cyl': ['🥫', '🧻', '🥤', '🕯️']}
    for _ in range(2):
        A, B_ = b.sample(list(GRP), 2); same = b.sample(GRP[A], 3); odd = pick(GRP[B_])
        b.choice(u, '哪一個的形狀和其他的不一樣？', odd, same)
    p, q = ri(1, 4), ri(1, 4); it = sh(b.sample(GRP['ball'], p) + b.sample(GRP['box'], q))
    b.fill(u, f'分一分：{{{{items:{",".join(it)}}}}}像球的有 {{}} 個，像盒子的有 {{}} 個', [p, q])
    b.choice(u, '要把東西疊得高高的，最下面放哪一個最穩？', '{{solid:box}}', ['{{solid:ball}}', '{{solid:cyl}}'])
    ok = coin(); b.tf(u, '罐子（圓柱）站著放，上面可以再疊東西。' if ok else '球的上面可以再疊一個球，疊得很穩。', ok)
    b.sec = '5-3'
    b.choice(u, '2 個一樣大的正方形並排，可以拼成什麼形狀？', '長方形', ['三角形', '圓形'])
    b.fill(u, '這個房子用了幾個正方形？{{fig:house}}有 {} 個', [1])   # 只有窗戶是正方形，牆面 100×70 是長方形
    b.fill(u, '這個機器人用了幾個長方形？{{fig:robot}}有 {} 個', [5])
    b.tf(u, '4 個一樣大的小正方形，可以拼成 1 個大正方形。', True)

    u = U['u6']
    b.sec = '6-2'
    n = ri(1, 10); b.fill(u, f'0 + {n} = {{}}', [n], big=True)
    n = ri(1, 10); b.fill(u, f'{n} + 0 = {{}}', [n], big=True)
    n = ri(1, 9); ok = coin(); b.tf(u, f'{n} + 0 = {n if ok else n + 1}', ok)
    b.match(u, '連連看：算式和答案', [((f'{x} + 0' if coin() else f'0 + {x}'), x) for x in b.sample(range(0, 11), 4)])
    n = ri(2, 9); b.fill(u, f'盒子裡有 {n} 顆彈珠，{pick(NAMES)}又放進去 0 顆，盒子裡有 {{}} 顆。\n算式：{n} + 0 = {{}}', [n, n])
    n = ri(2, 9); b.choice(u, f'哪一題的答案是 {n}？', f'{n} + 0', [f'{n} + 1', f'0 + {n - 1}'])

    u = U['u7']
    b.sec = '7-2'
    n = ri(1, 10); b.fill(u, f'{n} - {n} = {{}}', [0], big=True)
    n = ri(1, 10); b.fill(u, f'{n} - 0 = {{}}', [n], big=True)
    n = ri(2, 9); e, un, nm = pick([('🍬', '顆', '糖果'), ('🍪', '塊', '餅乾'), ('🎈', '個', '氣球')])
    b.fill(u, f'{{{{pics:{e}:{n}}}}}有 {n} {un}{nm}，全部都{"吃掉" if nm != "氣球" else "飛走"}了，還剩幾{un}？\n算式：{n} - {n} = {{}}', [0])
    n = ri(1, 10); ok = coin(); b.tf(u, f'{n} - 0 = {n if ok else 0}', ok)
    pairs = [(f'{x} - 0', x) for x in b.sample(range(1, 11), 3)]; z = ri(1, 10); pairs.append((f'{z} - {z}', 0))
    b.match(u, '連連看：算式和答案', b.sh(pairs))
    n = ri(2, 9); b.choice(u, '哪一題的答案是 0？', f'{n} - {n}', [f'{n} - 0', f'{n} + 0'])

    u = U['u8']
    b.sec = '8-1'
    for n in b.sample(range(11, 21), 2):
        b.fill(u, f'數一數，有幾個？{{{{pics:{pick(FRUITS)}:{n}}}}}一共有 {{}} 個', [n])
    t, a = seq_q(10, 16, 5, '接著數：'); b.fill(u, t, [a])
    b.match(u, '連連看：圖和數配一配', [(f'{{{{tens:1:{n % 10}}}}}', n) for n in b.sample(range(11, 20), 3)])
    o = ri(1, 9); b.fill(u, f'10 和 {o} 合起來是 {{}}', [10 + o])
    n = ri(11, 19); ok = coin(); m = n if ok else n + pick([-1, 1])
    b.tf(u, f'{{{{tens:1:{n - 10}}}}}一共是 {m}。', ok)

    u = U['u9']
    SEQS = [['🌱 種下種子', '🌿 長出葉子', '🌷 開花'], ['🥚 蛋', '🐣 小雞破殼', '🐔 長成大雞'],
            ['🛁 洗澡', '👕 穿衣服', '🛏️ 睡覺'], ['🧦 穿襪子', '👟 穿鞋子', '🚶 出門']]
    b.sec = '9-1'
    for _ in range(2):
        sq = pick(SEQS); b.order(u, '先發生的排前面，依序點一點', [(i, x) for i, x in enumerate(sq)])
    sq = pick(SEQS); i, j = sorted(b.sample(range(3), 2))
    b.choice(u, f'「{sq[i]}」和「{sq[j]}」，哪一件事先發生？', sq[i], [sq[j]])
    sq = pick(SEQS); i, j = b.sample(range(3), 2)
    b.tf(u, f'「{sq[i]}」在「{sq[j]}」的前面。', i < j)
    b.sec = '9-4'
    h = ri(6, 7); b.choice(u, f'{{{{clock:{h}:0}}}}早上 {h} 點，〈主角〉在做什麼最合理？', '🌅 起床', ['🛏️ 睡覺', '🌙 看月亮'])
    b.choice(u, '吃午餐大約是什麼時候？', '中午 12 點', ['早上 6 點', '晚上 10 點'])
    h = ri(6, 8); b.fill(u, f'〈主角〉早上 {h} 點起床，那時候短針指著 {{}}，長針指著 {{}}。', [h, 12])
    ok = coin(); b.tf(u, '晚上 9 點，大部分的小朋友準備睡覺。' if ok else '晚上 9 點，大部分的小朋友準備去上學。', ok)
    b.match(u, '連連看：〈主角〉的一天', [('🌅 起床', '早上'), ('🍱 吃午餐', '中午'), ('🛏️ 睡覺', '晚上')])
    b.sec = '9-5'
    for _ in range(2):
        (h1, m1), (h2, m2) = b.distinct(lambda: (ri(1, 11), pick([0, 30])), 2)
        w = pick(['早', '晚'])
        early = (h1, m1) < (h2, m2)
        b.choice_fixed(u, f'{lab_time(h1, m1)}和{lab_time(h2, m2)}，哪一個時間比較{w}？', [lab_time(h1, m1), lab_time(h2, m2)], 0 if early == (w == '早') else 1)
    h = ri(1, 11); ok = coin(); b.tf(u, f'{h} 點半比 {h} 點{"晚" if ok else "早"}。', ok)
    h = ri(6, 7); n1, n2 = b.sample(['小明', '小美', '哥哥', '妹妹'], 2)
    b.choice(u, f'{n1} {h} 點起床，{n2} {h} 點半起床，誰比較早起床？', n1, [n2])
    tms = b.distinct(lambda: (ri(1, 11), pick([0, 30])), 3)
    b.order(u, '時間從早排到晚，依序點一點', [(h * 60 + m, f'{{{{clock:{h}:{m}}}}}') for h, m in tms])

    # ---------- 學習加油讚（一）：1～5 單元綜合，另外有自己的綜合題和生活題 ----------
    u = b.unit('u11', '學習加油讚（一）', '', lim=10)
    b.sec = 'A1'
    for _ in range(2):
        n = ri(4, 9); p = ri(1, n - 1)
        b.fill(u, f'{n} 可以分成 {p} 和 {{}}；比 {n} 多 1 的數是 {{}}', [n - p, n + 1])
    p, q = b.sample(range(1, 6), 2); it = sh(['triangle'] * p + ['circle'] * q)
    b.fill(u, f'{{{{shapes:{",".join(it)}}}}}三角形有 {{}} 個，圓形有 {{}} 個，{"三角形比圓形" if p > q else "圓形比三角形"}多 {{}} 個', [p, q, abs(p - q)])
    k = ri(2, 6); ok = coin()
    b.tf(u, f'排隊時，〈主角〉排第 {k} 個，〈主角〉前面有 {k - 1 if ok else k} 個人。', ok)
    hs = b.sample(range(2, 9), 3); cs3 = b.sample(CN, 3)
    b.fill(u, f'{{{{talls:{",".join(f"{h}:{c}" for h, (_, c) in zip(hs, cs3))}}}}}從左邊數來，最高的是第 {{}} 根，最矮的是第 {{}} 根', [hs.index(max(hs)) + 1, hs.index(min(hs)) + 1])
    row = b.sample(ANIMALS, 6); k = ri(1, 4)
    b.fill(u, f'{{{{row:{",".join(row)}}}}}{row[k]} 的左邊有 {{}} 隻動物，右邊有 {{}} 隻動物', [k, 5 - k])
    b.draw_count(u, 4, 10)
    b.sec = 'A2'
    b.fill(u, '一雙筷子有 {} 枝。', [2])
    b.fill(u, '一隻手有 {} 根手指頭，兩隻手一共有 {} 根手指頭。', [5, 10])
    b.fill(u, '紅綠燈有紅、黃、綠，一共有 {} 種顏色的燈。', [3])
    b.choice(u, '骰子 🎲 的形狀像哪一個？', '{{solid:cube}}', ['{{solid:ball}}', '{{solid:cyl}}'])
    b.choice(u, '哪一個東西的形狀像球？', '🍊 橘子', ['📦 紙箱', '🥫 罐頭'])
    n = ri(3, 8); b.fill(u, f'家裡有 {n} 個人，吃飯時每人一個碗，要拿 {{}} 個碗。', [n])
    k = ri(2, 4); b.fill(u, f'〈主角〉住在 {k} 樓，往上再走 1 層樓是 {{}} 樓。', [k + 1])
    b.tf(u, '量身高的時候，要脫掉鞋子，腳跟靠牆站直。', True)
    u['mix'] = {'match': 1, 'draw': 1, 'tf': 2, 'choice': 2, 'fill': 4}

    # ---------- 學習加油讚（二）：6～9 單元綜合 ----------
    u = b.unit('u12', '學習加油讚（二）', '', lim=30)
    b.sec = 'B1'
    t, o = 1, ri(1, 6); k = ri(1, 9 - o)
    b.fill(u, f'{{{{tens:{t}:{o}}}}}再加 {k} 個一，是 {{}}', [10 + o + k])
    for op in '+-':
        b.story_write(u, BOTH, op, g10)
    b.story_judge(u, BOTH, '?', g10)
    n = ri(10, 28); b.fill(u, f'比 {n} 多 2 的數是 {{}}，比 {n} 少 2 的數是 {{}}', [n + 2, n - 2])
    a_, b_ = g10('+'); c_, d_ = g10('-')
    b.cmp(u, f'比大小：{a_} + {b_} ○ {c_} - {d_}', a_ + b_, c_ - d_)
    h = ri(1, 11); b.fill(u, f'{{{{clock:{h}:0}}}}現在是 {{}} 點，再過半小時是 {{}} 點半。', [h, h])
    b.chain(u, CHAIN_T['+-'][0], '+-', g3)
    b.draw_sub(u, pick(QT.DRAW_SUB), g10)
    b.sec = 'B2'
    b.fill(u, '時鐘上一共有 {} 個數字。', [12])
    b.fill(u, '一盒雞蛋有 10 顆，2 盒有 {} 顆。', [20])
    n = ri(10, 25); b.fill(u, f'〈主角〉家在 {n} 樓，電梯往上 1 層是 {{}} 樓，往下 1 層是 {{}} 樓。', [n + 1, n - 1])
    x, y = b.sample(range(11, 31), 2)
    b.choice_fixed(u, f'公車 {x} 號和 {y} 號，哪一個號碼比較大？', [f'{x} 號', f'{y} 號'], 0 if x > y else 1)
    h = ri(7, 9); b.choice(u, f'〈主角〉晚上 {h} 點睡覺，哥哥晚上 {h} 點半睡覺，誰比較晚睡？', '哥哥', ['〈主角〉'])
    a_ = ri(2, 6); b_ = ri(1, 4)
    b.add(u, type='write', q=f'媽媽買了 {a_} 個蘋果和 {b_} 個橘子，一共買了幾個水果？\n請寫算式和答案。', a=a_ + b_, op='+', unit='個')
    u['mix'] = QT.MIX_CALC

    # ---------- 一上總複習的跨單元題（2026-12-05）：不單獨列在單元表，只在「一上總複習」裡出 ----------
    u = b.unit('u13', '總複習', '', lim=30)
    b.sec = 'Z'
    for _ in range(2):
        n = ri(5, 10); p = ri(1, n - 1)
        b.fill(u, f'{n} 可以分成 {p} 和 {{}}，所以 {p} + {{}} = {n}，{n} - {p} = {{}}', [n - p, n - p, n - p])
    n = ri(13, 27); b.fill(u, f'比 {n} 多 3 的數是 {{}}，比 {n} 少 3 的數是 {{}}', [n + 3, n - 3])
    t, o = pick([1, 2]), ri(1, 9); n = t * 10 + o; m = ri(10, 30)
    while m == n: m = ri(10, 30)
    b.fill(u, f'{{{{tens:{t}:{o}}}}}這是 {{}}，它比 {m} {"大" if n > m else "小"}，相差 {{}}', [n, abs(n - m)])
    vals = []
    while len(vals) < 3:
        op = pick('+-'); x, y = g10(op); v = x + y if op == '+' else x - y
        if v not in [w for w, _ in vals]: vals.append((v, f'{x} {op} {y}'))
    b.order(u, '先算一算，再從小排到大，依序點一點', vals)
    a_, b_ = g10('+'); x = ri(10, 20)
    b.cmp(u, f'比大小：{a_} + {b_} ○ {x}', a_ + b_, x)
    p, q = b.sample(range(1, 6), 2); it = sh(['triangle'] * p + ['circle'] * q)
    b.add(u, type='write', q=f'{{{{shapes:{",".join(it)}}}}}三角形和圓形合起來有幾個？請寫算式和答案。', a=p + q, op='+', unit='個')
    row = b.sample(ANIMALS, 7); k = ri(1, 5)
    b.fill(u, f'{{{{row:{",".join(row)}}}}}{row[k]} 從左邊數來是第 {{}} 個，從右邊數來是第 {{}} 個', [k + 1, 7 - k])
    h = ri(1, 11); w = pick(['早', '晚'])
    b.choice_fixed(u, f'哪一個時間比較{w}？', [f'{{{{clock:{h}:0}}}}', f'{{{{clock:{h}:30}}}}'], 0 if w == '早' else 1)
    for ops in ['+-', '-+']: b.chain(u, pick(CHAIN_T[ops]), ops, g3)
    b.story_judge(u, BOTH, '?', g10)
    b.draw_sub(u, pick(QT.DRAW_SUB), g10)
    x, y = b.sample(range(2, 9), 2); w = pick(['長', '短'])
    b.tf(u, f'紅色{{{{gridbar:{x}:#f28b82:9}}}}藍色{{{{gridbar:{y}:#8ab4f8:9}}}}紅色比藍色{w} {abs(x - y)} 格。', (x > y) == (w == '長'))
    u['mix'] = {'match': 1, 'draw': 1, 'tf': 2, 'choice': 2, 'fill': 3, 'write': 1}

    # 2026-12-14 v1.25：每個單元補一批隨機選擇題（tools/more_choice.py），加在各單元最後
    import more_choice
    more_choice.add_1a(b)

    b.sec = None
    QT.reorg(b, [
        dict(id='u1', num='1', title='10以內的數', lim=10, secs=[('1-1', '1～5的數'), ('1-2', '6～10的數'), ('1-3', '點數與對應')], mix=QT.MIX_NUM),
        dict(id='u2', num='2', title='比長短', lim=10, secs=[('2-1', '比長短'), ('2-2', '高矮與厚薄'), ('2-3', '比一比')]),
        dict(id='u3', num='3', title='順序與多少', lim=10, secs=[('3-1', '數的順序'), ('3-2', '第幾個'), ('3-3', '比多少')],
             mix={'match': 1, 'draw': 1, 'tf': 2, 'choice': 3, 'fill': 3}),
        dict(id='u4', num='4', title='分與合', lim=10, secs=[('4-1', '分分看'), ('4-2', '合起來'), ('4-3', '0的認識'), ('4-4', '分與合')]),
        dict(id='u5', num='5', title='認識形狀', lim=10, secs=[('5-1', '堆疊與分類'), ('5-2', '認識形狀'), ('5-3', '拼一拼')]),
        dict(id='u11', num='★', title='學習加油讚（一）', desc='1～5 單元綜合複習', lim=10, secs=[('A1', '綜合與應用'), ('A2', '生活中找數學')],
             pool=['u1', 'u2', 'u3', 'u4', 'u5'], poolSec='A1'),
        dict(id='u6', num='6', title='10以內的加法', lim=10, secs=[('6-1', '加法算式'), ('6-2', '0的加法'), ('6-3', '加法練習')]),
        dict(id='u7', num='7', title='10以內的減法', lim=10, secs=[('7-1', '減法算式'), ('7-2', '0的減法'), ('7-3', '減法練習'), ('7-4', '加一加，減一減')]),
        dict(id='u8', num='8', title='30以內的數', lim=30, secs=[('8-1', '數到20'), ('8-2', '數到30'), ('8-3', '數的順序'), ('8-4', '數的比較')]),
        dict(id='u9', num='9', title='時間', lim=12, secs=[('9-1', '事件的先後'), ('9-2', '幾點鐘'), ('9-3', '幾點半'), ('9-4', '我的一天'), ('9-5', '時間的前後')]),
        dict(id='u12', num='★', title='學習加油讚（二）', desc='6～9 單元綜合複習', lim=30, secs=[('B1', '綜合與應用'), ('B2', '生活中找數學')],
             pool=['u6', 'u7', 'u8', 'u9'], poolSec='B1'),
        dict(id='u13', num='', title='總複習挑戰題', hidden=True, lim=30, secs=[('Z', '')]),
    ], {
        'u1': {'1-1': '1-3', '1-2': '4-6', '1-3': '12,13,19,27,31-33,35,36,39',
               '3-1': '8-11,18,20,24,28,30,40', '3-3': '14-17,21-23,25,26,34,37,38', '4-3': '7,29'},
        'u2': {'2-1': '1-5,10,11,19-21,25', '2-2': '15,16,24', '2-3': '6-9,12-14,17,18,22,23,26'},
        'u3': {'3-2': '1-27'},
        'u4': {'4-1': '1,3,5,7,9,10,13-15,21,22,26,27', '4-2': '2,4,6,8,11,12,20,23-25,28', '4-4': '16-19'},
        'u5': {'5-1': '10-12,15-18,26,27', '5-2': '1-9,13,14,23-25', '5-3': '19-22'},
        'u6': {'6-1': '12-16,21-37,41-43,49,51-57', '6-2': '9,44', '6-3': '1-8,10,11,17-20,38-40,45-48,50,58-60'},
        'u7': {'7-1': '12-16,21-37,41-44,50,52-56', '7-2': '9,17,45,46,59', '7-3': '1-8,10,11,18-20,38-40,47-49,57,58', '7-4': '51'},
        'u10': {'7-4': '1-63'},
        'u8': {'8-1': '1,2,5,30', '8-2': '3,4,6,7,22,25-29,31-33,35', '8-3': '8-12,18,19,21,23,24,36', '8-4': '13-17,20,34'},
        'u9': {'9-1': '15', '9-2': '1-3,7,9,10,12,18', '9-3': '4-6,8,11,13,14,16,17,19,20,22,23', '9-4': '21'},
    })

units = QT.build_bank('1a', build, seed=20261201)
out = os.path.join(os.path.dirname(__file__), '..', 'data', 'g1a.js')
QT.write_bank(out, '1a', '一年級上學期', units,
              '/* 一年級上學期題庫：由 tools/make_g1a.py 產生，請改那個檔案再重新產生。\n'
              '   每題的 variants 是不同組的數字／內容，練習時隨機挑一組。\n'
              '   題型 type：tf 是非、choice 選擇、fill 填空（{} 是要填的格子）、match 連連看、order 排順序、write 手寫算式、draw 畫○、ring 十個一圈\n'
              '   圖示：{{pics:🍎:5}} {{clock:3:30}} {{bar:長度:顏色}} {{shape:triangle}} {{row:🐶,🐱}} {{tens:2:3}} {{measure:4}} */\n')
QT.stats(units)

# 模擬考與總複習（2026-12-05）：期中考 1～5 單元＋加油讚一，期末考 6～9 單元＋加油讚二（翰林一上，期末考後半冊）。
# review: True 的是「總複習」：每個單元平均抽題、每題即時對答案（js/app.js）。
# v1.18 小複習（small: True）：每 2～3 個單元一組，題數跟家長區設定的「每回題數」，每單元平均出題、即時對答案。
EXAMS = [
    {'id': 'r1', 'title': '小複習：第 1～3 單元', 'desc': '10以內的數、比長短、順序與多少', 'review': True, 'small': True, 'n': 10, 'units': ['u1', 'u2', 'u3']},
    {'id': 'r2', 'title': '小複習：第 4～5 單元', 'desc': '分與合、認識形狀', 'review': True, 'small': True, 'n': 10, 'units': ['u4', 'u5']},
    {'id': 'r3', 'title': '小複習：第 6～7 單元', 'desc': '10以內的加法、10以內的減法', 'review': True, 'small': True, 'n': 10, 'units': ['u6', 'u7']},
    {'id': 'r4', 'title': '小複習：第 8～9 單元', 'desc': '30以內的數、時間', 'review': True, 'small': True, 'n': 10, 'units': ['u8', 'u9']},
    {'id': 'mid', 'title': '期中模擬考', 'spread': True, 'desc': '第 1～5 單元（10以內的數～認識形狀）', 'n': 20,
     'units': ['u1', 'u2', 'u3', 'u4', 'u5', 'u11'], 'mix': {'tf': 3, 'choice': 7, 'fill': 7, 'match': 2, 'draw': 1}},
    {'id': 'final', 'title': '期末模擬考', 'spread': True, 'desc': '第 6～9 單元（加法、減法、30以內的數、時間）', 'n': 20,
     'units': ['u6', 'u7', 'u8', 'u9', 'u12'], 'mix': {'tf': 2, 'choice': 6, 'fill': 5, 'match': 2, 'draw': 1, 'write': 4}},
    {'id': 'review', 'title': '一上總複習', 'desc': '全冊 9 個單元和加油讚，每個單元平均出題，每題馬上對答案', 'n': 20, 'review': True,
     'units': ['u1', 'u2', 'u3', 'u4', 'u5', 'u11', 'u6', 'u7', 'u8', 'u9', 'u12', 'u13']},
]
import json as _json
with open(out, 'a', encoding='utf-8') as f:
    f.write('window.QBANK["1a"].exams = ' + _json.dumps(EXAMS, ensure_ascii=False) + ';\n')
