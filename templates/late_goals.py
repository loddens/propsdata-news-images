"""One player's goals on a zoomed match clock: when he came on, when he scored, what the score became (PropsData poster style, X format).
Usage: python3 late_goals.py spec.json out.png   (logos/<id>.png next to this file or in ../logos)
spec: {chip, kicker?, title, subtitle, date, team_id?, from: 75 (first minute shown), to?: 95,
       rows: [{team_id, opp, sub (e.g. "LaLiga, away"), on: minute subbed on, goal: minute, goal_label?: "90+1'", before: "1-1", after: "1-2", winner: bool}]}
Scores are written home-away as in the spec. winner = the goal that decided a one-goal win (green), other goals are grey-white.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, panel, px, rbox, icon, load_png, glyph, DISPLAY
HERE = os.path.dirname(os.path.abspath(__file__))


def crest(i):
    for d in ("logos", "../logos"):
        p = os.path.join(HERE, d, f"{i}.png")
        if i is not None and os.path.exists(p):
            return load_png(p)


def main(spec, out):
    s = json.load(open(spec)); rows = s["rows"]
    fig, rect, sc = frame("x", s.get("chip", ""), s.get("kicker", ""), s["title"], s.get("subtitle", ""), s.get("date", ""),
                          False, crest=crest(s.get("team_id")),
                          legend=[(glyph(" ", T["positive"], round_=False), "Winning goal"), (glyph(" ", T["text"], round_=False), "Other goal"),
                                  (glyph(" ", T["selected"], round_=True), "On the pitch")])
    W, H = fig.get_size_inches() * 100
    inn = panel(fig, rect, 28)
    ax = fig.add_axes(inn); ax.axis("off")
    w, h = inn[2] * W, inn[3] * H
    ax.set_xlim(0, w); ax.set_ylim(h, 0)
    X0, Y0 = inn[0] * W, H - inn[1] * H - h
    a, b = s.get("from", 75), s.get("to", 95)
    bx, bw = w * .36, w * .43
    X = lambda m: bx + bw * (m - a) / (b - a)
    top = 44; rh = (h - top) / len(rows)
    for m in range(a, 91, 5):
        ax.text(X(m), 14, f"{m}'", color=T["text-3"], fontsize=px(20), ha="center", va="center")
        ax.plot([X(m)] * 2, [top - 8, h], color=T["hairline"], lw=1, zorder=1)
    ax.text(w, 14, "Score", color=T["text-3"], fontsize=px(20), ha="right", va="center")
    for i, r in enumerate(rows):
        y = top + rh * (i + .5)
        if i:
            ax.plot([0, w], [top + rh * i] * 2, color=T["hairline"], lw=1, zorder=1)
        c = crest(r["team_id"])
        if c is None:
            raise SystemExit(f"crest missing: {r['team_id']}")
        icon(fig, c, X0 + 34, Y0 + y, 62)
        ax.text(84, y - 17, r["opp"], color=T["text"], fontsize=px(28), weight="semibold", va="center")
        ax.text(84, y + 21, r["sub"], color=T["text-3"], fontsize=px(19), va="center")
        rbox(ax, bx, y - 10, bw, 20, T["fill"], 6, zorder=2)
        rbox(ax, X(r["on"]), y - 10, X(b) - X(r["on"]), 20, T["selected"], 6, zorder=3)
        col = T["positive"] if r.get("winner") else T["text"]
        gx = X(r["goal"])
        ax.plot([gx], [y], "o", ms=px(34), color=col, mec=T["panel"] if "panel" in T else T["page"], mew=3, zorder=5)
        ax.text(gx, y - 42, r.get("goal_label", f"{r['goal']}'"), color=T["text"], fontsize=px(24), weight="bold",
                family=DISPLAY, ha="center", va="center", zorder=6)
        ax.text(X(r["on"]), y + 34, f"on {r['on']}'", color=T["text-3"], fontsize=px(18), ha="center", va="center")
        ax.text(w, y - 4, r["after"].replace("-", "–"), color=T["positive-text"] if r.get("winner") else T["text"],
                fontsize=px(40), weight="bold", family=DISPLAY, ha="right", va="center")
        ax.text(w, y + 34, "from " + r["before"].replace("-", "–"), color=T["text-3"], fontsize=px(19), ha="right", va="center")
    fig.savefig(out, facecolor=T["page"]); print(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
