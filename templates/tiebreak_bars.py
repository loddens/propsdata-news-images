"""Tiebreak bars (X format 1200x1500): who wins and who loses when a cut line is decided level on points.
One row per club: crest, points and goal difference now; red bar to the left = share of simulations where the club
finishes level on points with the last team inside the line but misses out, green bar to the right = level on points
and through. Numbers come from per-simulation P/GD/goals (same model as news_sim.py).
Minimal text: the title says what you see; the story goes in the tweet.

Spec (JSON):
{ "fmt": "x", "flag": "eu", "chip": "...", "title": "...", "subtitle": "...", "date": "17 Dec 2026",
  "out_label": "Level, but out", "in_label": "Level, and through",
  "rows": [{"team_id": 2036, "name": "Hajduk Split", "pts": 6, "gd": -5, "out": 0.37, "in": 0.005}, ...] }
Usage: python3 tiebreak_bars.py spec.json out.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import frame, panel, px, T, rbox, load_png, icon  # noqa: E402


def _asset(kind, key):
    here = os.path.dirname(os.path.abspath(__file__))
    for p in (os.path.join(here, kind, f"{key}.png"), os.path.join(here, "..", kind, f"{key}.png")):
        if key is not None and os.path.exists(p):
            return load_png(p)
    return None


def pct(v):
    return "<1%" if 0 < v < 0.01 else f"{v*100:.0f}%"


def main(spec, out):
    s = json.load(open(spec))
    fig, (x0, y0, w, h), sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"],
                                    s.get("subtitle", ""), s.get("date", ""), False, flag=_asset("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100
    inner = panel(fig, [x0, y0, w, h], pad=24)
    ax = fig.add_axes(inner); ax.axis("off")
    aw, ah = inner[2] * W, inner[3] * H
    ax.set_xlim(0, aw); ax.set_ylim(ah, 0)
    rows = s["rows"]; head = 44; rh = (ah - head) / len(rows)
    ptx, gdx = aw * 0.375, aw * 0.455
    bl, br = aw * 0.50, aw                       # bar area, value labels included
    lab = 74                                     # room for a label at each end
    mo, mi = max(r["out"] for r in rows), max(r["in"] for r in rows)
    unit = (br - bl - 2 * lab) / (mo + mi); mid = bl + lab + mo * unit
    kw = dict(fontsize=px(18), va="center", color=T["text-3"])
    ax.text(ptx, 14, "Pts", ha="center", **kw); ax.text(gdx, 14, "GD", ha="center", **kw)
    ax.text(mid - 12, 14, s.get("out_label", "Level, but out"), ha="right", fontsize=px(18), va="center", color=T["negative-text"])
    ax.text(mid + 12, 14, s.get("in_label", "Level, through"), ha="left", fontsize=px(18), va="center", color=T["positive-text"])
    for i, r in enumerate(rows):
        y = head + rh * (i + 0.5)
        if i:
            ax.axhline(head + rh * i, color=T["hairline"], lw=1)
        cr = _asset("logos", r.get("team_id"))
        if cr is not None:
            m = cr[..., 3] > 0.5
            if m.any() and cr[..., :3][m].mean() < 0.22:      # very dark crest: light disc behind it
                ax.scatter([28], [y], s=1650, color=T["text"], zorder=3, clip_on=False)
                icon(fig, cr, inner[0] * W + 28, (1 - inner[1] - inner[3]) * H + y, 36, z=30)
            else:
                icon(fig, cr, inner[0] * W + 28, (1 - inner[1] - inner[3]) * H + y, 54, z=30)
        ax.text(70, y, r["name"], color=T["text"], fontsize=px(25), weight="semibold", va="center")
        ax.text(ptx, y, str(r["pts"]), color=T["text-2"], fontsize=px(23), ha="center", va="center")
        g = r["gd"]
        ax.text(gdx, y, f"+{g}" if g > 0 else (f"−{-g}" if g < 0 else "0"), color=T["text"], fontsize=px(23),
                ha="center", va="center", weight="semibold")
        bh = min(34, rh * 0.42)
        for v, side in ((r["out"], -1), (r["in"], 1)):
            ln = max(v * unit, 4)
            rbox(ax, mid - ln if side < 0 else mid, y - bh / 2, ln, bh, T["negative"] if side < 0 else T["positive"], 4)
            ax.text(mid + side * (ln + 10), y, pct(v), color=T["negative-text"] if side < 0 else T["positive-text"],
                    fontsize=px(22), weight="bold", va="center", ha="right" if side < 0 else "left")
    ax.plot([mid, mid], [head, ah], color=T["text-3"], lw=1.5, zorder=6)
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
