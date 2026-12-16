"""Pyramid ladder (X format 1200x1500): clubs of different divisions on one 1-92 ladder (cup ties between tiers).
Built 16 Dec 2026 (Fleetwood v Everton, EFL Cup quarter-final).
Spec: {chip, title, subtitle, date, flag?, odds?, tiers: [{name, n}], marks: [{pos, name, note, tone?: "lead"|"dim", crest?}],
       gap?: {from, to, big, text}, strip?: [{big, label}], strip_title?}
Usage: python3 pyramid_ladder.py spec.json out.png"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, px, rbox, icon, load_png, DISPLAY
HERE = os.path.dirname(os.path.abspath(__file__))


def _a(kind, k):
    for d in (HERE, os.path.dirname(HERE)):
        p = os.path.join(d, kind, f"{k}.png")
        if k is not None and os.path.exists(p):
            return load_png(p)


def main(spec, out):
    s = json.load(open(spec))
    fig, (x0, y0, w, h), sc = frame("x", s.get("chip", ""), "", s["title"], s.get("subtitle", ""), s.get("date", ""),
                                    s.get("odds", False), flag=_a("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100; bg = fig.axes[0]
    X, Y, A, B = x0 * W, (1 - y0 - h) * H, w * W, h * H
    st = 190 if s.get("strip") else 0; LB = B - (st + 18 if st else 0)
    rbox(bg, X, Y, A, LB, T["panel"], 16)
    N = sum(t["n"] for t in s["tiers"]); tg = 12
    u = (LB - 76 - tg * (len(s["tiers"]) - 1)) / N
    y = Y + 44; pos = {}; k = 1; lx = X + 290; lw = 190
    for t in s["tiers"]:
        bg.text(X + 28, y + t["n"] * u / 2, t["name"], color=T["text-2"], fontsize=px(21), va="center")
        for i in range(t["n"]):
            pos[k] = y + (i + .5) * u
            rbox(bg, lx, y + i * u + 1, lw, u - 2.4, T["fill-strong"], 2); k += 1
        y += t["n"] * u + tg
    for m in s["marks"]:
        yy = pos[m["pos"]]; lead = m.get("tone") != "dim"
        rbox(bg, lx - 8, yy - u / 2 - 2, lw + 16, u + 4, T["text"] if lead else T["text-3"], 3)
        tx = lx + lw + 34
        bg.plot([lx + lw + 8, tx - 8], [yy, yy], color=T["text-3"], lw=1.4)
        cr = _a("logos", m.get("crest"))
        if cr is not None: icon(fig, cr, tx + 28, yy, 56, z=30)
        if m.get("crest") is not None: tx += 72
        bg.text(tx, yy - 15, m["name"], color=T["text"] if lead else T["text-2"], fontsize=px(28 if lead else 23), weight="bold", va="center", family=DISPLAY)
        bg.text(tx, yy + 22, m["note"], color=T["text-3"], fontsize=px(18), va="center")
    g = s.get("gap")
    if g:
        ya, yb = pos[g["from"]] + 58, pos[g["to"]] - 58; gx = lx + lw + 62
        bg.plot([gx, gx], [ya, yb], color=T["text-3"], lw=2, ls=(0, (3, 3)))
        bg.text(gx + 34, (ya + yb) / 2 - 22, g["big"], color=T["text"], fontsize=px(64), weight="bold", va="center", family=DISPLAY)
        bg.text(gx + 34, (ya + yb) / 2 + 48, g["text"], color=T["text-2"], fontsize=px(21), va="center")
    if st:
        yy = Y + LB + 18; n = len(s["strip"]); cw = (A - 12 * (n - 1)) / n
        for i, c in enumerate(s["strip"]):
            cx = X + i * (cw + 12); rbox(bg, cx, yy, cw, st, T["panel"], 14)
            bg.text(cx + cw / 2, yy + st * .42, c["big"], color=T["text"], fontsize=px(46), weight="bold", ha="center", va="center", family=DISPLAY)
            bg.text(cx + cw / 2, yy + st * .78, c["label"], color=T["text-3"], fontsize=px(18), ha="center", va="center")
    fig.savefig(out, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
