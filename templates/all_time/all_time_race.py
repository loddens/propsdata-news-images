import json, collections, datetime, sys, os, subprocess
import numpy as np
sys.path.insert(0, '/home/claude/propsdata-news-images/templates')
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from brand import T, setup
setup()
G = json.load(open('games.json'))
DED = {(1996,'Middlesbrough'):(-3,'1997-05-31'),(2009,'Portsmouth'):(-9,'2010-05-31'),(2023,'Everton'):(-8,'2024-05-31'),(2023,'Nottingham Forest'):(-4,'2024-05-31')}
COL = {'Man United':'#c8312b','Arsenal':'#d8453c','Liverpool':'#b7232f','Chelsea':'#2a52b8','Tottenham':'#3b4a78','Man City':'#6fa8dc',
 'Everton':'#2f5fb3','Newcastle':'#8a8a90','Aston Villa':'#7a2b4b','West Ham':'#7d2c3b','Southampton':'#c9433a','Blackburn':'#3f84c8',
 'Leeds':'#c9b23a','Fulham':'#a1a1a6','Leicester':'#2b55b0','Crystal Palace':'#3557a8','Sunderland':'#c43c3c','Middlesbrough':'#b8383a',
 'Bolton':'#5a6a8a','Wolves':'#d29a2a','West Brom':'#3a4a7a','Brighton':'#3b78c4','Stoke':'#b43a3a','Nottingham Forest':'#b23131',
 'Bournemouth':'#b3302f','Coventry':'#62a8d8','Norwich':'#3c8a4a','Sheffield Wednesday':'#3d6fb0','QPR':'#3b67a8','Wimbledon':'#3a4f8a',
 'Ipswich':'#3a5fae','Derby':'#6a6a70','Charlton':'#b33a3a','Birmingham':'#3a52a0','Portsmouth':'#3a52a0','Wigan':'#3a62a8',
 'Burnley':'#7a2b4b','Brentford':'#c43c3c','Hull':'#d89a2a','Watford':'#c9b23a','Swansea':'#8a8a90','Sheffield United':'#b23131'}
def col(t): return COL.get(t, '#5a5a60')
# month-end snapshots
games = sorted(G, key=lambda g: g[0])
months = sorted({g[0][:7] for g in games})
snaps = []; pts = collections.Counter(); gi = 0; seasons = {}
ded_events = sorted([(d, t, v) for (s, t), (v, d) in DED.items()])
di = 0
for m in months:
    while gi < len(games) and games[gi][0][:7] <= m:
        d, s, h, a, hg, ag = games[gi]
        pts[h] += 3 if hg > ag else (1 if hg == ag else 0); pts[a] += 3 if ag > hg else (1 if hg == ag else 0)
        seasons[m] = s; gi += 1
    while di < len(ded_events) and ded_events[di][0][:7] <= m:
        pts[ded_events[di][1]] += ded_events[di][2]; di += 1
    snaps.append((m, seasons.get(m), dict(pts)))
json.dump(snaps[-1][2], open('current.json', 'w'))
TOP = 15
W, H = 1200, 1500
MON = ['','January','February','March','April','May','June','July','August','September','October','November','December']
def ranks(p):
    order = sorted(p, key=lambda t: (-p[t], t)); return {t: i for i, t in enumerate(order)}
fig = plt.figure(figsize=(W/100, H/100), dpi=100); fig.patch.set_facecolor(T['page'])
logo = mpimg.imread('/home/claude/propsdata-news-images/templates/logo_wordmark.png')
def draw(p, rk, label_season, label_month, note=None, proj=None, maxv=None, final_label=None):
    fig.clf(); fig.patch.set_facecolor(T['page'])
    # header
    lax = fig.add_axes([0.06, 0.935, 0.30, 0.04]); lax.imshow(logo); lax.axis('off')
    fig.text(0.06, 0.885, 'PREMIER LEAGUE · ALL-TIME TABLE', color=T['text-3'], fontsize=15, weight='bold')
    fig.text(0.06, 0.845, 'The all-time points race', color=T['text'], fontsize=34, weight='bold', family='Poppins')
    fig.text(0.06, 0.815, 'Every Premier League point since 1992/93', color=T['text-2'], fontsize=17)
    fig.text(0.94, 0.885, label_month.upper(), color=T['text-3'], fontsize=15, weight='bold', ha='right')
    fig.text(0.94, 0.835, label_season, color=T['text'], fontsize=48, weight='bold', ha='right', family='Poppins')
    if note: fig.text(0.06, 0.785, note, color=T['text'], fontsize=16, weight='bold')
    ax = fig.add_axes([0.06, 0.07, 0.88, 0.70]); ax.set_facecolor(T['page'])
    ax.set_xlim(0, (maxv or max(p.values())) * 1.13); ax.set_ylim(TOP - 0.4, -0.6); ax.axis('off')
    for t, r in rk.items():
        if r > TOP - 0.5 or t not in p: continue
        v = p[t]; c = col(t)
        ax.barh(r, v, height=0.78, color=c, edgecolor='none')
        if proj and t in proj:
            ax.barh(r, proj[t] - v, left=v, height=0.78, color=T['projected'], alpha=0.55, edgecolor='none')
        ax.text(v * 0.012 + 2, r, t, va='center', ha='left', color='white', fontsize=17, weight='bold')
        end = proj[t] if (proj and t in proj) else v
        lab = f"{int(round(v)):,} → {int(round(proj[t])):,}" if (proj and t in proj) else f"{int(round(v)):,}"
        ax.text(end + (maxv or max(p.values())) * 0.012, r, lab, va='center', ha='left', color=T['text'], fontsize=16, weight='bold')
        ax.text(-((maxv or 1) * 0.0), r, '', va='center')
    for i in range(TOP):
        fig.text(0.045, 0.77 - (i + 0.5 + 0.8) / (TOP + 1.0) * 0.70 + 0.0, '', color=T['text-3'])
    fig.text(0.06, 0.035, '3 points for a win, 1 for a draw, points deductions included', color=T['text-3'], fontsize=13)
    fig.text(0.94, 0.035, 'propsdata.io', color=T['text-3'], fontsize=13, ha='right')
    return fig
def season_label(s): return f"{s}/{str(s+1)[2:]}"
if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'frames':
        os.makedirs('frames', exist_ok=True)
        steps = 3; fno = 0
        prev = snaps[0]
        def emit(p, rk, s, m, note=None, proj=None, maxv=None):
            global fno
            draw(p, rk, s, m, note, proj, maxv); fig.savefig(f'frames/f{fno:05d}.png', dpi=100, facecolor=T['page']); fno += 1
        for i in range(len(snaps)):
            m, s, p = snaps[i]
            q = snaps[i - 1][2] if i else p
            r0, r1 = ranks(q), ranks(p)
            for k in range(steps):
                t = (k + 1) / steps
                allt = set(p) | set(q)
                pi = {x: q.get(x, 0) * (1 - t) + p.get(x, 0) * t for x in allt}
                ri = {x: r0.get(x, 40) * (1 - t) + r1.get(x, 40) * t for x in allt}
                y, mo = int(m[:4]), int(m[5:])
                emit(pi, ri, season_label(s), MON[mo] + ' ' + str(y))
        # hold final
        for k in range(45): emit(p, ranks(p), season_label(s), MON[int(m[5:])] + ' ' + m[:4])
        if os.path.exists('proj.json'):
            proj = json.load(open('proj.json')); allv = {**p, **proj}
            for k in range(75): emit(p, ranks(allv), 'May 2027', 'Projected', note='Purple: points our model expects each club to add by May', proj=proj, maxv=max(allv.values()))
        print('frames', fno)
