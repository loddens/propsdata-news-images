"""Table slope (X format, 1200x1500): the same table twice, side by side, with a line per club - e.g. the final
table with and without one late goal. Highlighted clubs get a coloured line and bold name, the rest are grey.
Spec (JSON):
{ "fmt": "x", "chip": "...", "kicker": "...", "title": "...", "subtitle": "...", "date": "17 Dec 2026",
  "left_label": "If it had ended 1-0", "right_label": "Final table",
  "cuts": [{"after": 8, "label": "Top 8: last 16"}, {"after": 24, "label": "Play-offs"}],
  "from": 5, "to": 29,                      # rows shown
  "rows": [{"name": "Ajax", "team_id": 2953, "left": 6, "right": 17, "tone": "bad"}] }   # tone: good | bad | none
Usage: python table_slope.py spec.json out.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, px, rbox, icon, load_png

HERE = os.path.dirname(os.path.abspath(__file__))


def logo(i):
    for n in (f"{i}_light.png", f"{i}.png"):
        p = os.path.join(HERE, "..", "logos", n)
        if os.path.exists(p):
            return load_png(p)


def main(spec, out):
    s = json.load(open(spec))
    fig, (x0, y0, w, h), sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"],
                                    s.get("subtitle", ""), s.get("date", ""))
    W, H = fig.get_size_inches() * 100
    bg = fig.axes[0]
    X, Y, WW, HH = x0 * W, (1 - y0 - h) * H, w * W, h * H
    rbox(bg, X, Y, WW, HH, T["panel"], 16)
    a, b = s["from"], s["to"]
    top = Y + 66; rh = (Y + HH - 14 - top) / (b - a + 1)
    yy = lambda p: top + (p - a + 0.5) * rh
    pL, pR = X + 48, X + WW - 48                     # position numbers
    cL, cR = pL + 46, pR - 46                        # crests
    nL, nR = cL + 28, cR - 28                        # names
    lL, lR = X + WW * 0.385, X + WW * 0.615          # line ends
    bg.text(X + 24, Y + 34, s["left_label"], color=T["text-2"], fontsize=px(20), va="center", weight="semibold")
    bg.text(X + WW - 24, Y + 34, s["right_label"], color=T["text-2"], fontsize=px(20), va="center", ha="right",
            weight="semibold")
    for c in s.get("cuts", []):
        y = top + (c["after"] - a + 1) * rh
        bg.plot([X + 20, X + WW - 20], [y, y], color=T["bookmaker"], lw=1.6, ls=(0, (5, 4)), zorder=3)
        bg.text((X + 258 + lL) / 2, y - 5, c["label"], color=T["bookmaker"], fontsize=px(15), ha="center", va="bottom",
                zorder=30, bbox=dict(boxstyle="round,pad=0.15", fc=T["panel"], ec="none"))
    for r in sorted(s["rows"], key=lambda r: r.get("tone", "none") != "none"):
        tone = r.get("tone", "none"); hl = tone != "none"
        col = {"good": T["positive-text"], "bad": T["negative-text"]}.get(tone, T["text-3"])
        L, R = r["left"], r["right"]
        for p, xs, side in ((L, (pL, cL, nL), "left"), (R, (pR, cR, nR), "right")):
            if not a <= p <= b:
                continue
            bg.text(xs[0], yy(p), str(p), color=col if hl else T["text-3"], fontsize=px(17), ha="center", va="center",
                    weight="bold" if hl else "normal")
            im = logo(r["team_id"])
            if im is not None:
                icon(fig, im, xs[1], yy(p), rh * 0.78)
            bg.text(xs[2], yy(p), r["name"], color=col if hl else T["text-2"], fontsize=px(19 if hl else 17),
                    ha=side, va="center", weight="bold" if hl else "normal")
        if a <= L <= b and a <= R <= b:
            bg.plot([lL, lR], [yy(L), yy(R)], color=col, lw=5 if hl else 1.2, alpha=1 if hl else 0.35,
                    zorder=20 if hl else 5, solid_capstyle="round")
    fig.savefig(out, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
