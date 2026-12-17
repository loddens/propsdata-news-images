"""Cut line by points (X format 1200x1500): "how many points do you need?" for a whole line at once.
For each final points total: the share of simulated teams with that total that reach the line (top 8, top 24,
title, top 4, survival ...), now (bar) and before the round (dashed tick + change pill).
Data: news_sim.py with "cut_by_points": [L, ...] on the current sweep and on the sweep before the round.
Minimal text: the title says what you see; the story goes in the tweet.

Spec (JSON):
{ "fmt": "x", "flag": "eu", "chip": "Champions League", "title": "How many points for the top 8?",
  "subtitle": "...", "date": "9 Dec 2026", "before_label": "Before Tuesday",
  "panels": [{"label": "Top 8 (last 16)", "rows": [{"pts": 15, "now": 0.495, "before": 0.269}, ...]}, ...] }
A row may have "team_id" instead of "pts": the club crest is drawn under the bar (chance per club of reaching a total).
Usage: python3 cut_line.py spec.json out.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import frame, panel, px, T, rbox, load_png, icon  # noqa: E402


def _asset(kind, key):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), kind, f"{key}.png")
    return load_png(p) if key is not None and os.path.exists(p) else None


def pct(v):
    if v <= 0:
        return "0%"
    if v < 0.005:
        return "<1%"
    if v > 0.995 and v < 1:
        return ">99%"
    return f"{v*100:.0f}%"


def main(spec, out):
    s = json.load(open(spec))
    from matplotlib.lines import Line2D  # noqa
    fig, (x0, y0, w, h), sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"],
                                    s.get("subtitle", ""), s.get("date", ""), False, flag=_asset("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100
    pans = s["panels"]; gap = 0.018
    ph = (h - gap * (len(pans) - 1)) / len(pans)
    for k, pnl in enumerate(pans):
        top = y0 + h - k * (ph + gap)
        inner = panel(fig, [x0, top - ph, w, ph], pad=22)
        ax = fig.add_axes(inner); ax.axis("off")
        aw, ah = inner[2] * W, inner[3] * H
        ax.set_xlim(0, aw); ax.set_ylim(ah, 0)
        ax.text(0, 12, pnl["label"], color=T["text"], fontsize=px(26), weight="bold", va="center")
        if k == 0 and any(r.get("before") is not None for pp in pans for r in pp["rows"]):
            ax.plot([aw - 250, aw - 205], [12, 12], color=T["text-2"], lw=2.4, ls=(0, (3, 2)))
            ax.text(aw - 195, 12, s.get("before_label", "Before"), color=T["text-2"], fontsize=px(18), va="center")
        rows = pnl["rows"]; n = len(rows)
        cw = aw / n; base = ah - 58; topy = 96; hh = base - topy
        ax.plot([0, aw], [base, base], color=T["hairline"], lw=1)
        for i, r in enumerate(rows):
            cx = cw * (i + 0.5); bw = cw * 0.56
            v = r["now"]; b = r.get("before")
            rbox(ax, cx - bw / 2, topy, bw, hh, T["fill"], 8)
            if v > 0:
                bh = max(hh * v, 6)
                col = T["positive"] if v >= 0.5 else (T["bookmaker"] if v >= 0.1 else T["negative"])
                rbox(ax, cx - bw / 2, base - bh, bw, bh, col, 8)
            if b is not None:
                yb = base - hh * b
                ax.plot([cx - bw / 2 - 8, cx + bw / 2 + 8], [yb, yb], color=T["text"], lw=2.4, ls=(0, (3, 2)), zorder=5)
            ax.text(cx, topy - 30, pct(v), color=T["text"], fontsize=px(28), weight="bold", ha="center", va="center")
            if b is not None:
                d = round((v - b) * 100)
                if d != 0:
                    ax.text(cx, topy - 2, f"{'▲' if d > 0 else '▼'}{abs(d)}%", ha="center", va="center", fontsize=px(17),
                            color=T["positive-text"] if d > 0 else T["negative-text"], weight="medium")
            if r.get("team_id") is not None:
                icon(fig, _asset("logos", r["team_id"]), inner[0] * W + cx, (1 - inner[1] - inner[3]) * H + base + 34, 46, z=30)
                continue
            ax.text(cx, base + 30, f"{r['pts']} pts", color=T["text-2"], fontsize=px(21), ha="center", va="center")
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
