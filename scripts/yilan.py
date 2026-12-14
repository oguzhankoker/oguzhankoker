"""Katkı grafiğini yiyen yılan SVG'si üretir. Kullanım: python yilan.py KULLANICI CIKTI_KLASORU"""
import re, sys, urllib.request
from collections import deque
from datetime import date

user, out = sys.argv[1:3]
req = urllib.request.Request(f'https://github.com/users/{user}/contributions', headers={'User-Agent': 'yilan'})
page = urllib.request.urlopen(req, timeout=30).read().decode()
days = {}
for tag in re.findall(r'<td[^>]*data-date[^>]*>', page):
    days[date.fromisoformat(re.search(r'data-date="([^"]+)"', tag)[1])] = int(re.search(r'data-level="(\d)"', tag)[1])
if not days:
    sys.exit('Katkı verisi okunamadı')
first = min(days)
row = lambda d: (d.weekday() + 1) % 7  # pazar = 0
cells = {((((d - first).days + row(first)) // 7), row(d)): lv for d, lv in days.items()}
W = max(x for x, _ in cells) + 1
LEN = 7
start = [(LEN - 1 - i, -1) for i in range(LEN)]  # bas ilk sirada
path = list(reversed(start))

def route(goal):
    """Kendi govdesine carpmadan hedefe en kisa yol (zamana gore govde kontrolu)."""
    src = path[-1]
    prev, q = {src: None}, deque([(src, 0)])
    body = path[-LEN:]
    while q:
        p, n = q.popleft()
        if goal(p) and p != src:
            r = []
            while p != src:
                r.append(p); p = prev[p]
            return r[::-1]
        for dx, dy in ((1, 0), (0, 1), (0, -1), (-1, 0)):
            c = (p[0] + dx, p[1] + dy)
            if c in prev or not (-1 <= c[0] <= W and -1 <= c[1] <= 7) or c in body[n + 1:]:
                continue
            prev[c] = p; q.append((c, n + 1))
    return None

food = {c: lv for c, lv in cells.items() if lv}
eaten = {}
while len(eaten) < len(food):
    r = route(lambda p: p in food and p not in eaten)
    if not r: break
    for p in r:
        path.append(p)
        if p in food: eaten.setdefault(p, len(path) - LEN)
for goal in ((-1, -1), start[0]):
    path += route(lambda p: p == goal) or []
steps = len(path) - LEN
DUR = round(steps * .11, 2)
P, M = 20, 34
X, Y = (W - 1) * P + 2 * M + 16, 6 * P + 2 * M + 16
px = lambda v: v * P + M
COL = ['#0C1A11', '#0B4A25', '#0B7A38', '#12B454', '#3BFF85']

def svg(anim):
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {X} {Y}" role="img"><title>Katkı grafiğini yiyen yılan</title>'
         f'<rect width="{X}" height="{Y}" rx="10" fill="#040805"/>']
    for (x, y), lv in sorted(cells.items()):
        a = ''
        if anim and (x, y) in eaten:
            t = eaten[(x, y)] / steps
            a = f'<animate attributeName="fill" dur="{DUR}s" repeatCount="indefinite" calcMode="discrete" keyTimes="0;{t:.4f}" values="{COL[lv]};{COL[0]}"/>'
        s.append(f'<rect x="{px(x)}" y="{px(y)}" width="16" height="16" rx="2" fill="{COL[lv]}">{a}</rect>')
    for i in reversed(range(LEN)):
        pts = path[LEN - 1 - i: LEN - i + steps]
        keep = [k for k in range(len(pts)) if k in (0, len(pts) - 1) or
                (pts[k][0] - pts[k-1][0], pts[k][1] - pts[k-1][1]) != (pts[k+1][0] - pts[k][0], pts[k+1][1] - pts[k][1])]
        inset = 0 if i < 3 else (i - 2) * .9
        a = ''
        if anim:
            a = (f'<animateTransform attributeName="transform" type="translate" dur="{DUR}s" repeatCount="indefinite" '
                 f'keyTimes="{";".join(f"{k / steps:.5f}" for k in keep)}" values="{";".join(f"{px(pts[k][0])} {px(pts[k][1])}" for k in keep)}"/>')
        z = 18 - 2 * inset
        s.append(f'<g transform="translate({px(pts[0][0])} {px(pts[0][1])})"><rect x="{inset-1:.1f}" y="{inset-1:.1f}" width="{z:.1f}" height="{z:.1f}" rx="5" fill="{"#E9FFF1" if i == 0 else "#3BFF85"}"/>{a}</g>')
    return ''.join(s) + '</svg>'

for name, a in (('yilan', True), ('yilan-sabit', False)):
    open(f'{out}/{name}.svg', 'w', encoding='utf-8').write(svg(a))
print(f'{len(eaten)}/{len(food)} kare, {steps} adim, {DUR}s')
