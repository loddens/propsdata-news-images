"""Change card (X format, 1200x1500): how one result moved the chances, before -> after.
For scenario tweets (prepare one image per outcome before kick-off) and outright changes after matches.
Top: the result (crests + score) as a scoreboard. Below: one row per team/metric with a grey bar (before),
a coloured bar (after), the after value and a +/- pill in percentage points shown with % (user 9 Dec).
CL/EL/ECL: only top-8 and top-24 rows – never 'win the competition' (user 9 Dec).
Minimal text; the story goes in the tweet.

Spec (JSON):
{ "fmt": "x", "flag": "gb-eng", "chip": "Premier League", "title": "Chance of relegation", "date": "3 Dec 2026",
  "result": {"home": "Tottenham", "home_id": 33, "away": "Fulham", "away_id": 43, "score": "0–1"},   # optional
  "rows": [{"name": "Fulham", "team_id": 43, "metric": "Relegated", "before": 0.17, "after": 0.10,
            "good": false, "market": {"p": 0.41, "odds": 2.18}}, ...] }   # good=false: a fall is green (e.g. relegation)
  market (optional): bookmakers' chance with the margin removed (both sides of the market) + the odds; adds 18+ to the
  footer; bold when it differs 5+ pp from our number. No fair odds, no call to bet.
Usage: python change_card.py spec.json out.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, px, rbox, icon, load_png, DISPLAY


def _asset(kind, key):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), kind, f"{key}.png")
    return load_png(p) if key is not None and os.path.exists(p) else None


def pct(v):
    if v in (0, 1):
        return f"{v*100:.0f}%"
    return "<1%" if v < 0.005 else (">99%" if v > 0.995 else f"{v*100:.0f}%")


def render(s, out):
    fig, area, sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"], s.get("subtitle", ""),
                          s.get("date", ""), odds=any(r.get("market") for r in s["rows"]), flag=_asset("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100
    bg = fig.axes[0]
    x0, ytop, aw, ah = area[0] * W, (1 - area[1] - area[3]) * H, area[2] * W, area[3] * H
    y = ytop
    r = s.get("result")
    if r:
        rh = (340 if len(s["rows"]) <= 2 else 200) * sc / 1.3
        rbox(bg, x0, y, aw, rh, T["panel"], 16)
        cx = x0 + aw / 2; cy = y + rh / 2; isz = rh * 0.55
        for side, key, nm in ((-1, "home_id", "home"), (1, "away_id", "away")):
            cr = _asset("logos", r.get(key))
            px_ = cx + side * aw * 0.3
            if cr is not None:
                icon(fig, cr, px_, cy - 14 * sc, isz, z=30)
            bg.text(px_, y + rh - 18, r.get(nm, ""), color=T["text-2"], fontsize=px(20), ha="center", va="bottom")
        bg.text(cx, cy, r["score"], color=T["text"], fontsize=px(min(130, 80 * rh / (200 * sc / 1.3)) * (0.4 if len(r["score"]) > 4 else 1)), weight="bold", ha="center", va="center",
                family=DISPLAY)
        y += rh + 18
    rows = s["rows"]
    gap = 14
    rh = min((330 if len(rows) <= 2 else 190) * sc / 1.3, (ytop + ah - y - gap * (len(rows) - 1)) / len(rows))
    k = min(1.6, rh / (190 * sc / 1.3))
    for i, row in enumerate(rows):
        ty = y + i * (rh + gap)
        rbox(bg, x0, ty, aw, rh, T["panel"], 16)
        cr = _asset("logos", row.get("team_id"))
        isz = rh * 0.42
        tx = x0 + 28
        if cr is not None:
            icon(fig, cr, tx + isz / 2, ty + rh * 0.32, isz, z=30); tx += isz + 16
        bg.text(tx, ty + rh * 0.32, row["name"], color=T["text"], fontsize=px(28 * k), weight="semibold", va="center")
        bg.text(x0 + aw - 28, ty + rh * 0.32, row.get("metric", ""), color=T["text-3"], fontsize=px(20 * k), va="center",
                ha="right")
        # bars
        bx, bw, bh = x0 + 28, aw - 56 - 260 * k * sc / 1.3, 16 * sc * k
        by = ty + rh * 0.72
        b, a = row["before"], row["after"]
        rise = a > b
        good_move = rise == row.get("good", True)
        col = T["positive"] if good_move else T["negative"]
        rbox(bg, bx, by - bh / 2, bw, bh, T["fill"], 5)
        rbox(bg, bx, by - bh / 2, max(bw * b, 6), bh, T["text-3"], 5)
        rbox(bg, bx, by - bh / 2 + bh * 0.25, max(bw * a, 6), bh * 0.5, col, 4)
        bg.text(bx + bw + 24, by, pct(a), color=T["text"], fontsize=px(36 * k), weight="bold", va="center",
                family=DISPLAY)
        d = (a - b) * 100
        bg.text(x0 + aw - 28, by, f"{'+' if d > 0 else '−'}{abs(d):.0f}%", ha="right", va="center", fontsize=px(22 * k),
                weight="semibold", color=T["positive-text"] if good_move else T["negative-text"],
                bbox=dict(boxstyle="round,pad=0.35", fc=T["positive-tint"] if good_move else T["negative-tint"], ec="none"))
        bg.text(bx, by + bh / 2 + 10, f"before {pct(b)}", color=T["text-3"], fontsize=px(16 * k), va="top")
        m = row.get("market")   # bookmakers' chance (margin removed) + odds, shown beside our number (user 9 Dec)
        if m:
            gap_pp = (m["p"] - a) * 100
            hi = abs(gap_pp) >= 5
            bg.text(bx + bw, by + bh / 2 + 10, f"Bookmakers {pct(m['p'])} ({m['odds']:.2f})", ha="right", va="top",
                    fontsize=px(16 * k), weight="semibold" if hi else "normal",
                    color=T["text"] if hi else T["text-3"])
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2])
