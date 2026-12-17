"""League position at one fixed point (e.g. Christmas Day) season by season, X format (1200x1500).
One dot per season with the position inside, position axis downwards, an optional shaded zone (e.g. bottom three)
and an optional range for the current season (best-worst possible) with the chance of each position.
Built 17 Dec 2026 (pace_history / christmas_position).
Spec (JSON): {fmt?: "x", flag?, crest?: team_id, chip, kicker?, title, subtitle, date, n_teams: 20,
 zone?: {"from": 18, "label": "Bottom three"},
 seasons: [{"label": "92", "pos": 4, "end"?: 1}, ...],      # end = final position (small faint ring)
 now?: {"label": "26", "chances": [[16, 0.03], [17, 0.08], ...]}, note?}
Usage: python3 season_positions.py spec.json out.png
"""
import json, sys
from brand import *
from leaderboard import _asset


def render(s, out):
    fig, (x0, y0, w, h), sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"], s.get("subtitle", ""),
                                    s.get("date", ""), s.get("odds", False), crest=_asset("logos", s.get("crest")) if s.get("crest") else None,
                                    flag=_asset("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100
    inner = panel(fig, [x0, y0, w, h], pad=24)
    ax = fig.add_axes(inner); ax.axis("off")
    aw, ah = inner[2] * W, inner[3] * H
    ax.set_xlim(0, aw); ax.set_ylim(ah, 0)
    S, now, n = s["seasons"], s.get("now"), s.get("n_teams", 20)
    left, right, top, bot = 44, 150 if now else 10, 16, 46
    Y = lambda p: top + (ah - top - bot) * (p - 0.5) / n
    X = lambda i: left + (aw - left - right) * (i + 0.5) / len(S)
    step = (ah - top - bot) / n
    z = s.get("zone")
    if z:
        rbox(ax, left - 6, Y(z["from"]) - step / 2, aw - left + 6, step * (n - z["from"] + 1), T["negative-tint"], 8)
        ax.text(left + 8, Y(n), z.get("label", ""), color=T["negative-text"], fontsize=px(18), va="center")
    for p in [1] + list(range(5, n + 1, 5)):
        ax.text(left - 14, Y(p), str(p), color=T["text-3"], fontsize=px(17), ha="right", va="center")
        ax.axhline(Y(p), xmin=left / aw, color=T["hairline"], lw=1, zorder=0)
    xs = [X(i) for i in range(len(S))]; ys = [Y(r["pos"]) for r in S]
    ax.plot(xs, ys, color=T["fill-strong"], lw=2.5, zorder=1)
    worst = max(r["pos"] for r in S)
    for x, y, r in zip(xs, ys, S):
        hot = r["pos"] == worst
        ax.scatter([x], [y], s=430, color=T["bookmaker"] if hot else T["positive"] if r["pos"] == 1 else T["selected"], zorder=3, lw=0)
        ax.text(x, y + 0.5, str(r["pos"]), color=T["on-bookmaker"] if hot else T["text"], fontsize=px(14), ha="center", va="center", weight="bold", zorder=4)
    for i, r in enumerate(S):
        if i % 4 == 0 or r["pos"] == worst:
            ax.text(X(i), ah - 14, r["label"], color=T["text-3"], fontsize=px(15), ha="center", va="center")
    if now:
        cx = aw - right + 46; mx = max(p for _, p in now["chances"])
        ax.plot([xs[-1], cx - 24], [ys[-1], Y(sum(a * b for a, b in now["chances"]) / sum(b for _, b in now["chances"]))], color=T["negative"], lw=2.5, ls=(0, (3, 3)), zorder=1)
        for p, c in now["chances"]:
            ax.scatter([cx], [Y(p)], s=430, color=T["negative"], alpha=0.35 + 0.65 * c / mx, zorder=3, lw=0)
            ax.text(cx, Y(p) + 0.5, str(p), color=T["text"], fontsize=px(14), ha="center", va="center", weight="bold", zorder=4)
            ax.text(cx + 24, Y(p), f"{c * 100:.0f}%", color=T["text"], fontsize=px(20), va="center", weight="bold", family=DISPLAY)
        ax.text(cx, ah - 14, now["label"], color=T["text"], fontsize=px(15), ha="center", va="center", weight="bold")
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2])
