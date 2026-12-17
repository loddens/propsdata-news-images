"""Most likely knockout ties (X format, 1200x1500): two crests per row, names, thin bar and chance.
Data: news_sim.py with "ko_pairs": true (ko.playoff / ko.round_of_16). Built 15 Dec 2026 (ko_matchups).
Spec (JSON): {fmt?: "x", flag?: "eu", chip, kicker?, title, subtitle, date, value_label: "Chance",
 max?: 0.15 (full bar), rows: [{a, a_id, b, b_id, p, label? (shown instead of p as %)}, ...]}   ids = PropsData team ids -> logos/<id>.png
Usage: python3 ko_ties.py spec.json out.png"""
import json, os, sys
from brand import *
HERE_ = os.path.dirname(os.path.abspath(__file__))


def _a(d, i):
    p = os.path.join(HERE_, d, f"{i}.png")
    return load_png(p) if i is not None and os.path.exists(p) else None


def render(s, out):
    fig, area, sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"], s.get("subtitle", ""),
                          s.get("date", ""), odds=False, flag=_a("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100
    bg = fig.axes[0]
    x0, y0, aw, ah = area[0] * W, (1 - area[1] - area[3]) * H, area[2] * W, area[3] * H
    rbox(bg, x0, y0, aw, ah, T["panel"], 16)
    rows = s["rows"]; mx = s.get("max") or max(r["p"] for r in rows) * 1.05
    head = 44; rh = (ah - head - 16) / len(rows); isz = min(rh * 0.62, 56)
    bx, bw = x0 + aw * 0.68, aw * 0.18
    bg.text(x0 + aw - 24, y0 + 28, s.get("value_label", "Chance"), color=T["text-3"], fontsize=px(17), ha="right", va="center")
    for i, r in enumerate(rows):
        cy = y0 + head + rh * (i + 0.5)
        if i:
            bg.plot([x0 + 20, x0 + aw - 20], [cy - rh / 2] * 2, color=T["hairline"], lw=1)
        for k, cx in (("a_id", x0 + 24 + isz / 2), ("b_id", x0 + 24 + isz * 1.65)):
            lg = _a("logos", r.get(k))
            if lg is not None:
                icon(fig, lg, cx, cy, isz, z=20)
        bg.text(x0 + 24 + isz * 2.4, cy, f"{r['a']} v {r['b']}", color=T["text"], fontsize=px(23), va="center", weight="semibold")
        rbox(bg, bx, cy - 7, bw, 14, T["fill"], 4)
        rbox(bg, bx, cy - 7, max(bw * min(r["p"] / mx, 1), 6), 14, T["positive"], 4)
        bg.text(x0 + aw - 24, cy, r.get("label") or f"{r['p'] * 100:.1f}%", color=T["text"], fontsize=px(26), va="center", ha="right",
                weight="bold", family=DISPLAY)
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2])
