"""Match flow card (X format, 1200x1500): how one game swung, goal by goal, plus an optional list of
similar games below (e.g. other three-goal leads that were not held). Story goes in the tweet.

Spec (JSON):
{ "fmt": "x", "chip": "LaLiga, matchday 16", "kicker": "...", "title": "...", "subtitle": "...", "date": "12 Dec 2026",
  "home": "Levante", "home_id": 2849, "away": "Alaves", "away_id": 2885, "score": "3-3",
  "max_min": 105, "levels": 2, "level_step": 46,   # optional: levels 3 + smaller step for goal-heavy games
  "goals": [{"min": 5, "home": true, "label": "Ratkov", "score": "1-0", "tag": ""}, ...],   # tag e.g. "pen"
  "events": [{"min": 21, "home": true, "kind": "red", "label": "Conde off"}, {"min": 71, "home": false, "kind": "miss", "label": "Corpas pen, bar"}],
  "span": {"from": 21, "to": 90, "label": "Castellon with 10 men"},   # optional: red stretch of the clock
  "list_title": "Three-goal leads not held, top-5 leagues",
  "list": [{"home": "Frosinone", "home_id": 2801, "away": "Inter", "away_id": 2697, "score": "4-4",
            "note": "Frosinone led 4-1", "date": "5 Dec"}] }
Usage: python match_flow.py spec.json out.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, px, rbox, icon, load_png, DISPLAY

HERE = os.path.dirname(os.path.abspath(__file__))


def logo(i):
    for d in (os.path.join(HERE, "..", "logos"), os.path.join(HERE, "logos")):
        p = os.path.join(d, f"{i}.png")
        if i is not None and os.path.exists(p):
            return load_png(p)
    return None


def render(s, out):
    fig, (x0, y0, w, h), sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"],
                                    s.get("subtitle", ""), s.get("date", ""))
    W, H = fig.get_size_inches() * 100
    bg = fig.axes[0]
    X, Y, WW, HH = x0 * W, (1 - y0 - h) * H, w * W, h * H
    has_list = bool(s.get("list"))
    h1 = HH * (0.60 if has_list else 1.0)
    rbox(bg, X, Y, WW, h1, T["panel"], 16)
    # scoreboard
    cy = Y + 110 * sc
    isz = 120 * sc
    for side, key, nm in ((-1, "home_id", "home"), (1, "away_id", "away")):
        cx = X + WW / 2 + side * WW * 0.30
        im = logo(s.get(key))
        if im is not None:
            icon(fig, im, cx, cy, isz, z=30)
        bg.text(cx, cy + isz / 2 + 14 * sc, s.get(nm, ""), color=T["text"] if side < 0 else T["bookmaker"],
                fontsize=px(20), ha="center", va="top", weight="semibold")
    bg.text(X + WW / 2, cy, s["score"], color=T["text"], fontsize=px(84), weight="bold", ha="center", va="center",
            family=DISPLAY)
    bg.text(X + WW / 2, cy + 74 * sc, "Full time", color=T["text-3"], fontsize=px(18), ha="center", va="center")
    # timeline
    ty = Y + h1 * 0.68
    lx0, lx1 = X + 60 * sc, X + WW - 60 * sc
    mm = s.get("max_min", 100)
    pos = lambda m: lx0 + (lx1 - lx0) * min(m, mm) / mm
    bg.plot([lx0, lx1], [ty, ty], color=T["border-inner"], lw=3 * sc, zorder=5, solid_capstyle="round")
    if s.get("span"):
        sp = s["span"]
        bg.plot([pos(sp["from"]), pos(sp["to"])], [ty, ty], color=T["negative"], lw=7 * sc, zorder=5.5, solid_capstyle="butt")
    for m, lab in ((0, "0'"), (45, "45'"), (90, "90'")):
        bg.plot([pos(m)] * 2, [ty - 8 * sc, ty + 8 * sc], color=T["text-3"], lw=2 * sc, zorder=6)
        bg.text(pos(m), ty + 14 * sc, lab, color=T["text-3"], fontsize=px(15), ha="center", va="top")
    last = {True: -99, False: -99}; alt = {True: 0, False: 0}
    lv = int(s.get("levels", 2)); step = s.get("level_step", 46)   # 3 levels for busy games
    for g in s["goals"]:
        x = pos(g["min"])
        up = g["home"]
        alt[up] = (alt[up] + 1) % lv if pos(g["min"]) - pos(last[up]) < 115 else 0
        last[up] = g["min"]
        col = T["text"] if up else T["bookmaker"]
        dy = -1 if up else 1
        y1 = ty + dy * (36 + step * alt[up]) * sc
        bg.plot([x, x], [ty, y1], color=col, lw=2.5 * sc, zorder=7)
        bg.scatter([x], [ty], s=(16 * sc) ** 2, color=col, zorder=8, edgecolors=T["panel"], linewidths=2)
        txt = g["score"] + (" pen" if g.get("tag") == "pen" else "")
        ha = "right" if x > lx1 - 60 * sc else "center"
        bg.text(x, y1 + dy * 6 * sc, txt, color=col, fontsize=px(20), weight="bold", ha=ha,
                va="bottom" if up else "top", family=DISPLAY, zorder=9,
                bbox=dict(facecolor=T["panel"], edgecolor="none", pad=1.5))
        if g.get("label"):
            bg.text(x, y1 + dy * 34 * sc, g["label"], color=T["text-3"], fontsize=px(15), ha=ha,
                    va="bottom" if up else "top")
    for e in s.get("events", []):          # red card / missed penalty, on the team's own side of the clock
        x, up = pos(e["min"]), e["home"]
        dy = -1 if up else 1
        y1 = ty + dy * e.get("h", 60) * sc
        bg.plot([x, x], [ty, y1], color=T["text-3"], lw=2 * sc, zorder=6)
        if e["kind"] == "red":
            rbox(bg, x - 11 * sc, y1 + (dy * 32 * sc if up else 0), 22 * sc, 32 * sc, T["negative"], 4, zorder=9)
        else:
            rbox(bg, x - 17 * sc, y1 if not up else y1 - 34 * sc, 34 * sc, 34 * sc, T["fill-strong"], 17 * sc, zorder=9)
            bg.text(x, y1 + dy * 17 * sc, "×", color=T["negative-text"], fontsize=px(26), weight="bold", ha="center", va="center", zorder=10)
        bg.text(x, y1 + dy * 44 * sc, e.get("label", ""), color=T["text-2"], fontsize=px(16), ha="center",
                va="bottom" if up else "top", linespacing=1.25)
    if s.get("span"):
        bg.text(X + WW / 2, Y + h1 - 44 * sc, s["span"].get("label", ""), color=T["negative-text"], fontsize=px(22),
                weight="semibold", ha="center", va="center")
    if not has_list:
        fig.savefig(out, dpi=100, facecolor=T["page"]); return
    # list panel
    Y2 = Y + h1 + 16
    h2 = HH - h1 - 16
    rbox(bg, X, Y2, WW, h2, T["panel"], 16)
    bg.text(X + 28 * sc, Y2 + 34 * sc, s.get("list_title", ""), color=T["text-2"], fontsize=px(19), va="center",
            weight="medium")
    rows = s["list"]
    rh = (h2 - 64 * sc) / max(len(rows), 1)
    for i, r in enumerate(rows):
        ry = Y2 + 64 * sc + rh * (i + 0.5)
        if r.get("hl"):
            rbox(bg, X + 12, ry - rh / 2 + 4, WW - 24, rh - 8, T["fill"], 10)
        bg.text(X + 28 * sc, ry, r.get("date", ""), color=T["text-3"], fontsize=px(16), va="center")
        isz2 = min(rh * 0.55, 48 * sc)
        for k, key in enumerate(("home_id", "away_id")):
            im = logo(r.get(key))
            if im is not None:
                icon(fig, im, X + WW * (0.17 + 0.065 * k), ry, isz2, z=30)
        bg.text(X + WW * 0.28, ry, f"{r.get('home','')}  {r.get('score','')}  {r.get('away','')}", color=T["text"],
                fontsize=px(18), va="center", weight="semibold")
        bg.text(X + WW - 28 * sc, ry, r.get("note", ""), color=T["text-2"], fontsize=px(16), ha="right",
                va="center")
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2])
