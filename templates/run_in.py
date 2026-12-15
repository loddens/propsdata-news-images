"""Run-in / schedule difficulty (X format, 1200x1500): one row per team, the next opponents as crests (H/A) and one
number on the right. Hardest schedule first. Built 15 Dec 2026 (run_in).
Spec (JSON): {fmt?: "x", flag?: "gb-eng", chip, kicker?, title, subtitle, date, value_label: "Exp. points", value_fmt?: "{:.1f}",
 rows: [{name, team_id, value, games: [{opp_id, home}]}]}   first third of the rows red, last third green
Value = expected points an average team in the league would take from that schedule (model's strengths, home advantage).
Usage: python3 run_in.py spec.json out.png"""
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
    rows = s["rows"]; n = len(rows); head = 40; rh = (ah - head - 12) / n
    g0, g1 = x0 + aw * 0.40, x0 + aw * 0.86; m = max(len(r["games"]) for r in rows); gw = (g1 - g0) / m
    bg.text(x0 + aw - 22, y0 + 24, s.get("value_label", ""), color=T["text-3"], fontsize=px(17), ha="right", va="center")
    isz = min(rh * 0.74, 44)
    for i, r in enumerate(rows):
        cy = y0 + head + rh * (i + 0.5)
        if i:
            bg.plot([x0 + 16, x0 + aw - 16], [cy - rh / 2] * 2, color=T["hairline"], lw=1)
        lg = _a("logos", r["team_id"])
        if lg is not None:
            icon(fig, lg, x0 + 24 + isz / 2, cy, isz, z=20)
        bg.text(x0 + 24 + isz + 14, cy, r["name"], color=T["text"], fontsize=px(22), va="center", weight="semibold")
        for j, g in enumerate(r["games"]):
            gx = g0 + gw * (j + 0.5)
            lg = _a("logos", g["opp_id"])
            if lg is not None:
                icon(fig, lg, gx - 12, cy, isz * 0.86, z=20)
            bg.text(gx + 20, cy, "H" if g["home"] else "A", color=T["text-2"] if g["home"] else T["text-3"], fontsize=px(16),
                    va="center", ha="center")
        col = T["negative-text"] if i < n / 3 else (T["positive-text"] if i >= n - n / 3 else T["text"])
        bg.text(x0 + aw - 22, cy, s.get("value_fmt", "{:.1f}").format(r["value"]), color=col, fontsize=px(25), ha="right",
                va="center", weight="bold", family=DISPLAY)
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2])
