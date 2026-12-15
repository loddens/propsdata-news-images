"""Before / after comparison (X format, 1200x1500): one row per measure, two values side by side and the change.
For manager changes, a missing player, a formation switch. Built 15 Dec 2026 (manager_change).
Spec (JSON): {fmt?: "x", crest: team_id, chip, kicker?, title, subtitle, date, before: "Carrick", after: "Pochettino",
 before_sub: "10 games", after_sub: "5 games",
 rows: [{label, before, after, fmt?: "{:.1f}", good?: true (a rise is good), neutral?: 0.05 (grey below this change)}]}
Usage: python3 before_after.py spec.json out.png"""
import json, os, sys
from brand import *
HERE_ = os.path.dirname(os.path.abspath(__file__))


def render(s, out):
    p = os.path.join(HERE_, "logos", f"{s.get('crest')}.png")
    fig, area, sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"], s.get("subtitle", ""),
                          s.get("date", ""), odds=False, crest=load_png(p) if os.path.exists(p) else None)
    W, H = fig.get_size_inches() * 100
    bg = fig.axes[0]
    x0, y0, aw, ah = area[0] * W, (1 - area[1] - area[3]) * H, area[2] * W, area[3] * H
    rbox(bg, x0, y0, aw, ah, T["panel"], 16)
    c1, c2, c3 = x0 + aw * 0.53, x0 + aw * 0.73, x0 + aw - 28
    for cx, a, b in ((c1, s["before"], s.get("before_sub")), (c2, s["after"], s.get("after_sub"))):
        bg.text(cx, y0 + 36, a, color=T["text"], fontsize=px(23), ha="center", va="center", weight="semibold")
        bg.text(cx, y0 + 66, b or "", color=T["text-3"], fontsize=px(17), ha="center", va="center")
    bg.text(c3, y0 + 36, "Change", color=T["text-3"], fontsize=px(18), ha="right", va="center")
    head = 92; rows = s["rows"]; rh = (ah - head - 12) / len(rows)
    for i, r in enumerate(rows):
        cy = y0 + head + rh * (i + 0.5)
        bg.plot([x0 + 20, x0 + aw - 20], [cy - rh / 2] * 2, color=T["hairline"], lw=1)
        f = r.get("fmt", "{:.1f}"); d = r["after"] - r["before"]
        bg.text(x0 + 28, cy, r["label"], color=T["text-2"], fontsize=px(24), va="center")
        bg.text(c1, cy, f.format(r["before"]), color=T["text-2"], fontsize=px(36), ha="center", va="center", weight="bold", family=DISPLAY)
        bg.text(c2, cy, f.format(r["after"]), color=T["text"], fontsize=px(36), ha="center", va="center", weight="bold", family=DISPLAY)
        neu = abs(d) <= r.get("neutral", 0.0)
        good = (d > 0) == r.get("good", True)
        col = T["text-3"] if neu else (T["positive-text"] if good else T["negative-text"])
        bg.text(c3, cy, f.replace("{:", "{:+").format(d), color=col, fontsize=px(28), ha="right", va="center", weight="bold", family=DISPLAY)
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2])
