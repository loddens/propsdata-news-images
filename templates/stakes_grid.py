"""Stakes grid (X format 1200x1500): what each result is worth for many teams at once (a whole matchday).
One row per team: crest, name + opponent, the line at stake (e.g. "Top 24"), chance now, and the chance after a
win / draw / loss, plus the gap between win and loss as a pill. Rows sorted by that gap (biggest stakes first).
Match probabilities behind "now" come from Pinnacle (margin removed); chances after each result from news_sim.py.
Minimal text; the story goes in the tweet. Built 9 Dec 2026 (kvällsprojektion CL).

Spec (JSON):
{ "fmt": "x", "flag": "eu", "chip": "Champions League, matchday 6", "kicker": "..", "title": "..", "subtitle": "..",
  "date": "9 Dec 2026",
  "rows": [{"name": "Inter", "team_id": 2697, "sub": "at Dortmund", "line": "Top 8",
            "now": 0.445, "win": 0.77, "draw": 0.382, "loss": 0.166, "good": true}, ...] }
  good=false (e.g. relegation): a fall is shown green; the W–L pill shows the absolute gap.
  Optional "col_labels": ["Now","Fenerbahçe win","Draw","Trabzonspor win"] + "gap_label": "Swing" when every row is
  the same match seen from all sides (win = first outcome, loss = last); added 12 Dec 2026.
Usage: python3 stakes_grid.py spec.json out.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, panel, px, rbox, icon, load_png, DISPLAY


def _asset(kind, key):
    """<kind>/<key>.png next to this file, else in the repo root (logos/ lives there)."""
    if key is None:
        return None
    here = os.path.dirname(os.path.abspath(__file__))
    for d in (here, os.path.dirname(here)):
        p = os.path.join(d, kind, f"{key}.png")
        if os.path.exists(p):
            return load_png(p)
    return None


def pct(v):
    if v < 0.005:
        return "<1%"
    if 0.995 < v < 1:
        return ">99%"
    return f"{v*100:.0f}%"


def main(spec, out):
    s = json.load(open(spec))
    fig, (x0, y0, w, h), sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"],
                                    s.get("subtitle", ""), s.get("date", ""), False, flag=_asset("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100
    inner = panel(fig, [x0, y0, w, h], pad=22)
    ax = fig.add_axes(inner); ax.axis("off")
    aw, ah = inner[2] * W, inner[3] * H
    ax.set_xlim(0, aw); ax.set_ylim(ah, 0)
    rows = s["rows"]; n = len(rows)
    head = 40
    rh = (ah - head) / n
    # columns
    cx_line = aw * 0.40
    labs = s.get("col_labels") or ["Now", "Win", "Draw", "Loss"]   # optional: e.g. one match's outcomes for every row
    cols = list(zip(labs, (aw * 0.51, aw * 0.62, aw * 0.73, aw * 0.84)))
    cx_gap = aw - 46
    ax.text(0, 16, s.get("name_label", "Club"), color=T["text-3"], fontsize=px(18), va="center")
    ax.text(cx_line, 16, "Chance of", color=T["text-3"], fontsize=px(18), va="center", ha="center")
    for lab, cx in cols:
        ax.text(cx, 16, lab, color=T["text-3"], fontsize=px(18), va="center", ha="center")
    ax.text(cx_gap, 16, s.get("gap_label", "W–L"), color=T["text-3"], fontsize=px(18), va="center", ha="center")
    cw = aw * 0.095
    bb = ax.get_position()
    for i, r in enumerate(rows):
        y = head + rh * (i + 0.5)
        if i:
            ax.axhline(head + rh * i, color=T["hairline"], lw=1)
        cr = _asset("logos", r.get("team_id"))
        nx = 0
        if cr is not None:
            isz = min(rh * 0.62, 48 * sc)
            cxp = bb.x0 * W + (isz / 2) * bb.width * W / aw
            cyp = (1 - bb.y1) * H + y * bb.height * H / ah
            icon(fig, cr, cxp, cyp, isz, z=30); nx = isz + 14
        ax.text(nx, y - min(rh * 0.15, 16 * sc), r["name"], color=T["text"], fontsize=px(24), va="center", weight="semibold")
        ax.text(nx, y + min(rh * 0.21, 22 * sc), r.get("sub", ""), color=T["text-3"], fontsize=px(17), va="center")
        ax.text(cx_line, y, r["line"], color=T["text-2"], fontsize=px(19), va="center", ha="center")
        ch = min(rh * 0.62, 50 * sc)
        for key, (lab, cx) in zip(("now", "win", "draw", "loss"), cols):
            v = r[key]
            if key == "now":
                rbox(ax, cx - cw / 2, y - ch / 2, cw, ch, T["fill"], 8)
                ax.text(cx, y, pct(v), color=T["text"], fontsize=px(23), va="center", ha="center", weight="bold")
            else:
                d = (v - r["now"]) * (1 if r.get("good", True) else -1)   # good=false: a fall is green (relegation)
                col = T["positive-text"] if d >= 0.005 else (T["negative-text"] if d <= -0.005 else T["text-2"])
                ax.text(cx, y, pct(v), color=col, fontsize=px(23), va="center", ha="center", weight="semibold")
        g = round(abs(r["win"] - r["loss"]) * 100)
        pw = 76
        rbox(ax, cx_gap - pw / 2, y - ch * 0.42, pw, ch * 0.84, T["bookmaker"] if g >= 40 else T["fill"], 8)
        ax.text(cx_gap, y, f"{g}%", color=T["page"] if g >= 40 else T["text"], fontsize=px(20), va="center",
                ha="center", weight="bold", family=DISPLAY)
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
