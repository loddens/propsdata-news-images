"""'How cooked is your team?' – then vs now (X format, 1200x1500).
One row per team: a faded crest where the team started (e.g. season start), an arrow, and the crest where it is now,
on a 0-100% axis. Works for any chance (relegation, title, top 4, top 8/24) or any measure with "unit" (e.g. points vs xP).
Rows sorted by "now". Arrow red when the move is bad for the team, green when good (good=false: a rise is bad).

Spec (JSON):
{ "fmt": "x", "flag": "gb-eng", "chip": "Premier League", "title": "How cooked is your team?",
  "subtitle": "Relegation chance: 24 Aug → now", "date": "9 Dec 2026", "good": false,
  "then_label": "24 Aug", "now_label": "Now", "max": 1.0, "unit": "pct",
  "rows": [{"name": "Crystal Palace", "team_id": 7, "then": 0.31, "now": 0.70}, ...] }
unit "pct" (0-1 shown as %), "num" or "signed" (plain numbers, set "min"/"max", optional "ticks": [..] and
"flat": moves smaller than this get a grey arrow). "odds": true adds 18+. Usage: python cooked.py spec.json out.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, px, rbox, icon, load_png, DISPLAY


def _logo(i):
    for d in ("logos", os.path.join("..", "logos")):
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), d, f"{i}.png")
        if i is not None and os.path.exists(p):
            return load_png(p)
    return None


def _flag(k):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "flags", f"{k}.png")
    return load_png(p) if k and os.path.exists(p) else None


def fmt(v, unit):
    if unit == "pct":
        return "<1%" if 0 < v < 0.005 else (">99%" if 0.995 < v < 1 else f"{v * 100:.0f}%")
    return f"{v:+.1f}" if unit == "signed" else f"{v:.0f}"


def render(s, out):
    unit = s.get("unit", "pct")
    fig, area, sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"], s.get("subtitle", ""),
                          s.get("date", ""), odds=s.get("odds", False), flag=_flag(s.get("flag")))
    W, H = fig.get_size_inches() * 100
    bg = fig.axes[0]
    x0, ytop, aw, ah = area[0] * W, (1 - area[1] - area[3]) * H, area[2] * W, area[3] * H
    rows = sorted(s["rows"], key=lambda r: -r["now"] if s.get("good", True) is False else r["now"])
    if s.get("sort") == "now_desc":
        rows = sorted(s["rows"], key=lambda r: -r["now"])
    lo, hi = s.get("min", 0.0), s.get("max", 1.0)
    rbox(bg, x0, ytop, aw, ah, T["panel"], 16)
    pad, name_w, val_w = 24, 250 * sc / 1.3, 110 * sc / 1.3
    head = 46 * sc / 1.3
    gx0, gx1 = x0 + pad + name_w, x0 + aw - pad - val_w
    X = lambda v: gx0 + (min(max(v, lo), hi) - lo) / (hi - lo) * (gx1 - gx0)
    # axis header
    for t in (0, .25, .5, .75, 1) if unit == "pct" else ():
        v = lo + t * (hi - lo)
        bg.plot([X(v)] * 2, [ytop + head, ytop + ah - pad], color=T["fill"], lw=1, zorder=1)
        bg.text(X(v), ytop + head - 10, fmt(v, unit), color=T["text-3"], fontsize=px(15), ha="center", va="bottom")
    for v in s.get("ticks", []) if unit != "pct" else ():
        bg.plot([X(v)] * 2, [ytop + head, ytop + ah - pad], color=T["text-3"] if v == 0 else T["fill"], lw=1, zorder=1)
        bg.text(X(v), ytop + head - 10, "0" if v == 0 else fmt(v, unit), color=T["text-3"], fontsize=px(15), ha="center", va="bottom")
    bg.text(x0 + aw - pad, ytop + head - 10, s.get("now_label", "Now"), color=T["text-2"], fontsize=px(15),
            ha="right", va="bottom", weight="semibold")
    n = len(rows)
    rh = (ah - head - pad) / n
    isz = min(rh * 0.78, 54 * sc / 1.3)
    for i, r in enumerate(rows):
        cy = ytop + head + rh * (i + 0.5)
        if i % 2 == 0:
            rbox(bg, x0 + 8, cy - rh / 2, aw - 16, rh, T["card"] if "card" in T else T["fill"], 8, alpha=0.35)
        bg.text(x0 + pad, cy, r["name"], color=T["text"], fontsize=px(17), va="center")
        a, b = r["then"], r["now"]
        rise = b > a
        good_move = rise == s.get("good", True)
        col = T["text-3"] if abs(b - a) < s.get("flat", 0.02 if unit == "pct" else 0.5) else (T["positive"] if good_move else T["negative"])
        if abs(X(b) - X(a)) > isz * 0.6:
            bg.annotate("", xy=(X(b) - (isz * 0.5 if rise else -isz * 0.5), cy), xytext=(X(a), cy),
                        arrowprops=dict(arrowstyle="-|>", color=col, lw=2.4, mutation_scale=16), zorder=5)
        lg = _logo(r.get("team_id"))
        if lg is not None:
            faded = lg.copy(); faded[..., 3] *= 0.3
            icon(fig, faded, X(a), cy, isz * 0.8, z=20)
            icon(fig, lg, X(b), cy, isz, z=22)
        else:
            bg.scatter([X(a)], [cy], s=60, color=T["text-3"], alpha=0.4, zorder=6)
            bg.scatter([X(b)], [cy], s=120, color=col, zorder=7)
        bg.text(x0 + aw - pad, cy, fmt(b, unit), color=T["text"], fontsize=px(20), weight="bold", ha="right",
                va="center", family=DISPLAY)
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2])
