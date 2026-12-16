"""Countdown to a milestone: chance it has been reached after N more games (cumulative columns).
Usage: python3 countdown_chance.py spec.json out.png
spec: {chip, title, subtitle, date, team_id?, big: "991", big_label, to_go: 9, to_go_label, axis_label, note?,
       goals: 45, games: 56,      # sample behind the scoring rate (rate uncertainty included: Poisson-gamma)
       max_n: 20, mark: [5,10,15,20]}   # columns with a printed %
Prints the probabilities so the tweet uses the same numbers. Assumes the player plays every game.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.stats import nbinom
from brand import T, frame, panel, px, rbox, load_png, DISPLAY
HERE = os.path.dirname(os.path.abspath(__file__))


def chance(need, goals, games, n):
    return float(1 - nbinom.cdf(need - 1, goals, games / (games + n)))


def main(spec, out):
    s = json.load(open(spec)); N = s.get("max_n", 20); mark = set(s.get("mark", [5, 10, 15, 20]))
    p = [chance(s["to_go"], s["goals"], s["games"], n) for n in range(1, N + 1)]
    half = next((i + 1 for i, v in enumerate(p) if v >= .5), None)
    print({i + 1: round(v * 100, 1) for i, v in enumerate(p)}, "50% at", half)
    crest = None
    for d in ("logos", "../logos"):
        f = os.path.join(HERE, d, f"{s.get('team_id')}.png")
        if os.path.exists(f): crest = load_png(f)
    fig, rect, sc = frame("x", s.get("chip", ""), "", s["title"], s.get("subtitle", ""), s.get("date", ""), False, crest=crest)
    W, H = fig.get_size_inches() * 100
    inn = panel(fig, rect, 28)
    ax = fig.add_axes(inn); ax.axis("off")
    w, h = inn[2] * W, inn[3] * H
    ax.set_xlim(0, w); ax.set_ylim(h, 0)
    big = 170
    for x, v, lab, col in ((0, s["big"], s["big_label"], T["text"]), (w * .56, str(s["to_go"]), s["to_go_label"], T["projected"])):
        t = ax.text(x, big * .42, v, color=col, fontsize=px(100), family=DISPLAY, weight="bold", va="center")
        bb = t.get_window_extent(fig.canvas.get_renderer())
        ax.text(x + bb.width + 20, big * .42, lab, color=T["text"], fontsize=px(30), va="center", weight="semibold", linespacing=1.25)
    ax.axhline(big, color=T["hairline"], lw=1)
    base = h - (112 if s.get("note") else 76); top = big + 60; cw = w / N; bw = cw * .72
    y50 = base - (base - top) * .5
    for i, v in enumerate(p):
        n = i + 1; cx = cw * (i + .5); bh = max((base - top) * v, 3)
        hot = n == half
        rbox(ax, cx - bw / 2, base - bh, bw, bh, T["projected"] if v >= .5 else "#57575c", min(6, bh / 2))
        if n in mark or hot:
            ax.text(cx + bw / 2, base - bh - 24, f"{v * 100:.0f}%", color=T["text"], fontsize=px(30 if hot else 25), ha="right",  # right-aligned: lower bars to the left
                    va="center", weight="bold")
        ax.text(cx, base + 22, str(n), color=T["text"] if n in mark or hot else T["text-3"], fontsize=px(20), ha="center", va="center",
                weight="bold" if n in mark or hot else "medium")
    ax.plot([0, cw * ((half or N) - 1)], [y50, y50], color=T["text-3"], lw=1.5, ls=(0, (4, 4)))
    ax.text(0, y50 - 18, "50/50", color=T["text-2"], fontsize=px(21), va="center", weight="medium")
    ax.text(w / 2, base + 58, s["axis_label"], color=T["text-2"], fontsize=px(22), ha="center", va="center")
    if s.get("note"):
        ax.text(w / 2, h - 12, s["note"], color=T["text-3"], fontsize=px(19), ha="center", va="center")
    fig.savefig(out, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
