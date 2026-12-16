"""Second-leg score grid (X format 1200x1500): every scoreline of a two-legged final's return leg, coloured by who
ends up champion, with the chance of each score and three totals on top.
Scores come from two independent Poisson rates fitted to Pinnacle's match odds (margin removed).
Spec: {chip, title, subtitle, date, flag, home:{name,id}, away:{name,id}, lam:[home,away], lead (home's aggregate lead),
rows (max home goals), cols (max away goals)}
Usage: python3 final_grid.py spec.json out.png"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, px, rbox, icon, load_png, DISPLAY
HERE = os.path.dirname(os.path.abspath(__file__))


def _a(kind, k):
    for d in (HERE, os.path.dirname(HERE)):
        p = os.path.join(d, kind, f"{k}.png")
        if k is not None and os.path.exists(p):
            return load_png(p)


def pois(l, k): return math.exp(-l) * l ** k / math.factorial(k)


def lab(p): return "<1%" if p < .005 else f"{p*100:.0f}%"


def totals(lam, lead):
    r = [0, 0, 0]
    for i in range(15):
        for j in range(15):
            d = i + lead - j
            r[0 if d > 0 else (1 if d == 0 else 2)] += pois(lam[0], i) * pois(lam[1], j)
    return r


def main(spec, out):
    s = json.load(open(spec)); lam, lead = s["lam"], s["lead"]
    fig, (x0, y0, w, h), sc = frame("x", s.get("chip", ""), "", s["title"], s.get("subtitle", ""), s.get("date", ""),
                                    True, flag=_a("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100; bg = fig.axes[0]
    X, Y, A, B = x0 * W, (1 - y0 - h) * H, w * W, h * H
    cols = [T["positive"], T["avg-against"], T["negative"]]
    txt = [f"{s['home']['name']} champions", "Penalties", f"{s['away']['name']} champions"]
    tot = totals(lam, lead); gap = 16; cw = (A - 2 * gap) / 3; ch = 170
    for k in range(3):
        x = X + k * (cw + gap)
        rbox(bg, x, Y, cw, ch, T["panel"], 16); rbox(bg, x + 20, Y + 22, 10, ch - 44, cols[k], 4)
        bg.text(x + 48, Y + 66, lab(tot[k]), color=T["text"], fontsize=px(54), weight="bold", va="center", family=DISPLAY)
        bg.text(x + 48, Y + 132, txt[k], color=T["text-2"], fontsize=px(18), va="center")
    Y2 = Y + ch + gap; B2 = B - ch - gap
    rbox(bg, X, Y2, A, B2, T["panel"], 16)
    nr, nc = s["rows"] + 1, s["cols"] + 1
    gx, gy = X + 150, Y2 + 150; gw = (X + A - 24 - gx) / nc; gh = (Y2 + B2 - 24 - gy) / nr
    cr = _a("logos", s["away"]["id"])
    icon(fig, cr, gx + 34, Y2 + 46, 56)
    bg.text(gx + 76, Y2 + 46, f"{s['away']['name']} goals", color=T["text"], fontsize=px(23), weight="semibold", va="center")
    icon(fig, _a("logos", s["home"]["id"]), X + 60, Y2 + 76, 76)
    bg.text(X + 60, Y2 + 132, "goals", color=T["text-2"], fontsize=px(18), ha="center", va="center")
    for j in range(nc):
        bg.text(gx + gw * (j + .5), Y2 + 116, str(j), color=T["text-2"], fontsize=px(26), weight="bold", ha="center", va="center", family=DISPLAY)
    for i in range(nr):
        bg.text(X + 60, gy + gh * (i + .5), str(i), color=T["text-2"], fontsize=px(26), weight="bold", ha="center", va="center", family=DISPLAY)
        for j in range(nc):
            d = i + lead - j; k = 0 if d > 0 else (1 if d == 0 else 2)
            rbox(bg, gx + gw * j + 5, gy + gh * i + 5, gw - 10, gh - 10, cols[k], 10, alpha=.55 if k == 0 else .85)
            bg.text(gx + gw * (j + .5), gy + gh * (i + .36), f"{i}\u2013{j}", color="#ffffff", fontsize=px(26), weight="bold",
                    ha="center", va="center", family=DISPLAY)
            bg.text(gx + gw * (j + .5), gy + gh * (i + .70), lab(pois(lam[0], i) * pois(lam[1], j)), color="#ffffff", fontsize=px(19),
                    ha="center", va="center")
    fig.savefig(out, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
