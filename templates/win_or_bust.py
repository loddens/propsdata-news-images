"""Win or bust (X format 1200x1500): clubs whose last league-phase match is close to all-or-nothing.
One row per club: crest, name, opponent, and the chance of reaching the target after a win / draw / defeat.
stakes family, built 16 Dec 2026 (Conference League matchday 6).
Spec: {chip, title, subtitle, date, flag?, groups: [{label, rows: [{name, id, opp, opp_id, v: [win, draw, loss]}]}]}
Usage: python3 win_or_bust.py spec.json out.png"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from matplotlib.colors import to_rgb
from brand import T, frame, panel, px, rbox, icon, load_png, DISPLAY
HERE = os.path.dirname(os.path.abspath(__file__))


def _a(kind, k):
    for d in (HERE, os.path.dirname(HERE)):
        p = os.path.join(d, kind, f"{k}.png")
        if k is not None and os.path.exists(p):
            return load_png(p)


def lab(p):
    return "<1%" if p < 0.005 else (">99%" if p > 0.994 else f"{p*100:.0f}%")


def mix(a, b, t):
    a, b = to_rgb(a), to_rgb(b); return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def main(spec, out):
    s = json.load(open(spec))
    fig, (x0, y0, w, h), sc = frame("x", s.get("chip", ""), "", s["title"], s.get("subtitle", ""), s.get("date", ""),
                                    False, flag=_a("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100; bg = fig.axes[0]
    X, Y, A, B = x0 * W, (1 - y0 - h) * H, w * W, h * H
    rows = sum(len(g["rows"]) for g in s["groups"]); hd = 54; gap = 18
    rh = (B - gap * (len(s["groups"]) - 1) - (hd + 12) * len(s["groups"])) / rows
    cx0 = X + A * 0.56; cw = (X + A - 16 - cx0) / 3; y = Y
    for g in s["groups"]:
        ph = hd + rh * len(g["rows"]) + 12
        rbox(bg, X, y, A, ph, T["panel"], 16)
        bg.text(X + 24, y + hd / 2 + 2, g["label"], color=T["text"], fontsize=px(23), weight="bold", va="center", family=DISPLAY)
        for j, l in enumerate(("Win", "Draw", "Defeat")):
            bg.text(cx0 + cw * (j + .5), y + hd / 2 + 2, l, color=T["text-3"], fontsize=px(20), ha="center", va="center")
        for i, r in enumerate(g["rows"]):
            yy = y + hd + rh * (i + .5)
            if i: bg.plot([X + 20, X + A - 20], [yy - rh / 2] * 2, color=T["hairline"], lw=1)
            cr = _a("logos", r["id"])
            if cr is not None: icon(fig, cr, X + 24 + 28, yy, min(56, rh * .72), z=30)
            bg.text(X + 100, yy - rh * .15, r["name"], color=T["text"], fontsize=px(25), weight="semibold", va="center")
            bg.text(X + 100, yy + rh * .21, r["opp"], color=T["text-3"], fontsize=px(18), va="center")
            for j, p in enumerate(r["v"]):
                c = mix(T["fill"], T["positive"], .85 * p) if p >= .005 else mix(T["fill"], T["negative"], .30)
                rbox(bg, cx0 + cw * j + 5, yy - rh * .38, cw - 10, rh * .76, c, 8)
                bg.text(cx0 + cw * (j + .5), yy, lab(p), color="#ffffff" if p > .4 else T["text-2"], fontsize=px(25), weight="bold",
                        ha="center", va="center", family=DISPLAY)
        y += ph + gap
    fig.savefig(out, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
