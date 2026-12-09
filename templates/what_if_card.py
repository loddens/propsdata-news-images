"""What-if card (X format, 1200x1500): one late event (goal, VAR call, penalty) and what it was worth.
Two scoreboards side by side - what happened and what it would have been without the event (struck through) -
each with the focus team's chance, and the difference as one big number. Story goes in the tweet.

Spec (JSON):
{ "fmt": "x", "chip": "Champions League, matchday 6", "kicker": "...", "title": "One late goal: 40% -> 82%",
  "subtitle": "Beier 90+5' and Dortmund's top-8 chance", "date": "9 Dec 2026",
  "metric": "Dortmund top-8 chance", "focus_id": 2673, "good": true,
  "actual":   {"label": "What happened", "home": "Dortmund", "home_id": 2673, "away": "Inter", "away_id": 2697,
               "score": "2-1", "note": "Beier 90+5'", "p": 0.823},
  "other":    {"label": "Without the goal", ... "score": "1-1", "note": "", "p": 0.397},
  "extra_rows": [{"name": "Inter", "team_id": 2697, "metric": "Top 8", "actual": 0.309, "other": 0.434}] }  # optional
Usage: python what_if_card.py spec.json out.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, px, rbox, icon, load_png, DISPLAY


def _asset(kind, key):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), kind, f"{key}.png")
    return load_png(p) if key is not None and os.path.exists(p) else None


def pct(v):
    return "<1%" if v < 0.005 else (">99%" if v > 0.995 else f"{v*100:.0f}%")


def board(fig, bg, s, b, x, y, w, h, sc, struck, hl):
    rbox(bg, x, y, w, h, T["panel"], 16)
    if hl:
        rbox(bg, x, y, w, 6, T["positive"] if s.get("good", True) else T["negative"], 3)
    bg.text(x + w / 2, y + 40 * sc, b["label"], color=T["text-2"], fontsize=px(22), ha="center", va="center",
            weight="medium")
    cy = y + h * 0.30; isz = w * 0.22
    for side, key, nm in ((-1, "home_id", "home"), (1, "away_id", "away")):
        cr = _asset("logos", b.get(key)); cx = x + w / 2 + side * w * 0.30
        if cr is not None:
            icon(fig, cr, cx, cy, isz, z=30)
        bg.text(cx, cy + isz / 2 + 16 * sc, b.get(nm, ""), color=T["text-3"], fontsize=px(17), ha="center", va="top")
    col = T["text"] if not struck else T["text-3"]
    t = bg.text(x + w / 2, cy, b["score"], color=col, fontsize=px(64), weight="bold", ha="center", va="center",
                family=DISPLAY)
    if struck:
        r = fig.canvas.get_renderer(); bb = t.get_window_extent(r)
        H = fig.get_size_inches()[1] * 100
        bw = bb.width
        bg.plot([x + w / 2 - bw / 2 - 8, x + w / 2 + bw / 2 + 8], [cy, cy], color=T["negative"], lw=4 * sc, zorder=40)
    if b.get("note"):
        bg.text(x + w / 2, cy + isz / 2 + 60 * sc, b["note"], color=T["bookmaker"] if not struck else T["text-3"],
                fontsize=px(20), ha="center", va="top", weight="semibold")
    # focus chance
    py = y + h * 0.74
    bg.text(x + w / 2, py - 46 * sc, s.get("metric", ""), color=T["text-3"], fontsize=px(17), ha="center", va="center")
    bg.text(x + w / 2, py + 22 * sc, pct(b["p"]), color=T["text"] if hl else T["text-2"], fontsize=px(96 if hl else 80),
            weight="bold", ha="center", va="center", family=DISPLAY)


def render(s, out):
    fig, area, sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"], s.get("subtitle", ""),
                          s.get("date", ""), crest=_asset("logos", s.get("focus_id")))
    W, H = fig.get_size_inches() * 100
    bg = fig.axes[0]
    x0, ytop, aw, ah = area[0] * W, (1 - area[1] - area[3]) * H, area[2] * W, area[3] * H
    extra = s.get("extra_rows", [])
    dh = 150 * sc
    eh = (110 * sc) if extra else 0
    gap = 18
    bh = ah - dh - gap - (eh * len(extra) + gap * len(extra))
    bw = (aw - gap) / 2
    board(fig, bg, s, s["other"], x0, ytop, bw, bh, sc, True, False)
    board(fig, bg, s, s["actual"], x0 + bw + gap, ytop, bw, bh, sc, False, True)
    # difference strip
    y = ytop + bh + gap
    d = (s["actual"]["p"] - s["other"]["p"]) * 100
    good = (d > 0) == s.get("good", True)
    rbox(bg, x0, y, aw, dh, T["card"], 16)
    bg.text(x0 + 32, y + dh / 2, s.get("delta_label", "Worth"), color=T["text-2"], fontsize=px(26), va="center",
            weight="medium")
    bg.text(x0 + aw - 32, y + dh / 2, f"{'+' if d > 0 else '−'}{abs(d):.0f} pts", ha="right", va="center",
            fontsize=px(64), weight="bold", family=DISPLAY, color=T["positive-text"] if good else T["negative-text"])
    y += dh + gap
    for e in extra:
        rbox(bg, x0, y, aw, eh, T["panel"], 16)
        cr = _asset("logos", e.get("team_id")); tx = x0 + 28
        if cr is not None:
            icon(fig, cr, tx + eh * 0.25, y + eh / 2, eh * 0.5, z=30); tx += eh * 0.5 + 16
        bg.text(tx, y + eh / 2, f"{e['name']}  ·  {e.get('metric', '')}", color=T["text"], fontsize=px(24), va="center",
                weight="semibold")
        dd = (e["actual"] - e["other"]) * 100
        bg.text(x0 + aw - 28, y + eh / 2, f"{pct(e['other'])} → {pct(e['actual'])}   ({'+' if dd > 0 else '−'}{abs(dd):.0f})",
                ha="right", va="center", fontsize=px(26), weight="bold", color=T["text"])
        y += eh + gap
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2])
