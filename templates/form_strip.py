"""Form strip (X format, 1200x1500): a team's last N results as tiles, newest first.
Each tile: W/D/L colour, score, opponent crest and H/A. Optional big number on top (e.g. "7" + "straight defeats").
Minimal text; the story goes in the tweet.

Spec (JSON):
{ "fmt": "x", "flag": "gb-eng", "chip": "Premier League", "title": "Crystal Palace, last 10 league games",
  "crest": 7, "date": "3 Dec 2026",
  "big": {"value": "7", "label": "defeats in a row", "good": false},  # optional; good=true -> green number
  "games": [{"date": "2026-12-02", "opp": "Chelsea", "opp_id": 38, "home": false, "gf": 1, "ga": 2}, ...]  # newest first
}
Crest/opp_id = PropsData team id -> logos/<id>.png. Usage: python form_strip.py spec.json out.png
"""
import json, os, sys
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, px, rbox, icon, load_png, DISPLAY


def _asset(kind, key):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), kind, f"{key}.png")
    return load_png(p) if key is not None and os.path.exists(p) else None


def render(s, out):
    fig, area, sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"], s.get("subtitle", ""),
                          s.get("date", ""), odds=False, crest=_asset("logos", s.get("crest")),
                          flag=_asset("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100
    bg = fig.axes[0]
    x0, ytop, aw, ah = area[0] * W, (1 - area[1] - area[3]) * H, area[2] * W, area[3] * H
    y = ytop
    if s.get("big"):
        bh = 190 * sc / 1.3
        rbox(bg, x0, y, aw, bh, T["panel"], 16)
        bg.text(x0 + 40, y + bh / 2, s["big"]["value"], color=T["positive-text"] if s["big"].get("good") else T["negative-text"], fontsize=px(110), weight="bold",
                va="center", family=DISPLAY)
        bg.text(x0 + 40 + (60 + 70 * len(str(s["big"]["value"]))) * sc, y + bh / 2, s["big"]["label"], color=T["text"], fontsize=px(40), weight="bold",
                va="center", family=DISPLAY)
        y += bh + 18
    games = s["games"]
    cols = 2; rows = (len(games) + cols - 1) // cols
    gap = 14
    tw = (aw - gap * (cols - 1)) / cols
    th = (ytop + ah - y - gap * (rows - 1)) / rows
    res_col = {"W": T["positive"], "D": T["fill-strong"], "L": T["negative"]}
    for i, g in enumerate(games):
        r, c = divmod(i, cols)
        tx, ty = x0 + c * (tw + gap), y + r * (th + gap)
        res = "W" if g["gf"] > g["ga"] else ("D" if g["gf"] == g["ga"] else "L")
        rbox(bg, tx, ty, tw, th, T["panel"], 14)
        # result badge
        bw = th * 0.62
        rbox(bg, tx + 18, ty + (th - bw) / 2, bw, bw, res_col[res], 12)
        bg.text(tx + 18 + bw / 2, ty + th / 2, res, color="#ffffff", fontsize=px(34), weight="bold", ha="center",
                va="center", family=DISPLAY)
        # score
        tight = th < 110 * sc   # short tiles (many games): score up, date below so they don't overlap
        bg.text(tx + 36 + bw, ty + th * (0.40 if tight else 0.5), f"{g['gf']}–{g['ga']}", color=T["text"], fontsize=px(36), weight="bold",
                va="center", family=DISPLAY)
        # opponent crest + H/A
        cr = _asset("logos", g.get("opp_id"))
        isz = th * 0.5
        if cr is not None:
            icon(fig, cr, tx + tw - 70 * sc - isz / 2, ty + th / 2, isz, z=30)
        elif g.get("opp"):   # no crest in logos/: short opponent name instead
            bg.text(tx + tw - 70 * sc, ty + th / 2, g["opp"], color=T["text-2"], fontsize=px(20), ha="right",
                    va="center", weight="medium")
        bg.text(tx + tw - 24, ty + th / 2, "H" if g["home"] else "A", color=T["text-3"], fontsize=px(24),
                ha="right", va="center", weight="medium")
        bg.text(tx + 36 + bw, ty + th * (0.82 if tight else 0.78), date.fromisoformat(g["date"]).strftime("%-d %b"),
                color=T["text-3"], fontsize=px(16), va="center")
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2])
