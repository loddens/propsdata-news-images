"""Title decider grid (X format, 1200x1500): who wins the title for every combination of two final-day results.
Top: the two teams' standing (points, goal difference, goals scored). Below: a grid - rows = team A's result,
columns = team B's result - where each cell shows the champion's crest (green tint = the chaser wins).
Optional footnote cells (e.g. 'GD level - goals scored decide') via cell text.

Spec (JSON):
{ "fmt": "x", "flag": "no", "chip": "Eliteserien, final round", "kicker": "...", "title": "...", "subtitle": "...",
  "date": "12 Dec 2026",
  "teams": [{"name": "Bodø/Glimt", "id": 656, "pts": 71, "gd": 51, "gf": 77},
            {"name": "Viking", "id": 1164, "pts": 68, "gd": 48, "gf": 83}],
  "row_title": "Bodø/Glimt v Sarpsborg", "col_title": "Viking v HamKam",
  "rows": ["Win", "Draw", "Lose by 1", ...], "cols": ["No win", "Win by 1", ...],
  "cells": [[0, 0, ...], ...]   # index into teams (champion); optional "notes": [[null, "GF", ...], ...]
  "chaser": 1, "legend_text": "..." }
Usage: python title_decider.py spec.json out.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, px, rbox, icon, load_png, DISPLAY


def _asset(kind, key):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), kind, f"{key}.png")
    return load_png(p) if key is not None and os.path.exists(p) else None


def render(s, out):
    fig, area, sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"], s.get("subtitle", ""),
                          s.get("date", ""), flag=_asset("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100
    bg = fig.axes[0]
    x0, ytop, aw, ah = area[0] * W, (1 - area[1] - area[3]) * H, area[2] * W, area[3] * H
    teams = s["teams"]
    crests = [_asset("logos", t["id"]) for t in teams]

    # standing strip
    sh = 92 * sc
    gap = 16
    head = ["Pts", "GD", "Goals"]
    cxs = [x0 + aw * f for f in (0.62, 0.77, 0.92)]
    rbox(bg, x0, ytop, aw, sh * 2 + 46 * sc, T["panel"], 16)
    for c, hx in zip(head, cxs):
        bg.text(hx, ytop + 26 * sc, c, color=T["text-3"], fontsize=px(18), ha="center", va="center")
    for i, t in enumerate(teams):
        cy = ytop + 46 * sc + sh * i + sh / 2
        if crests[i] is not None:
            icon(fig, crests[i], x0 + 28 + 30 * sc, cy, 60 * sc, z=30)
        bg.text(x0 + 28 + 78 * sc, cy, t["name"], color=T["text"], fontsize=px(28), weight="semibold", va="center")
        for v, hx in zip((t["pts"], f"+{t['gd']}" if t["gd"] > 0 else t["gd"], t["gf"]), cxs):
            bg.text(hx, cy, str(v), color=T["text"], fontsize=px(30), weight="bold", ha="center", va="center",
                    family=DISPLAY)
    y = ytop + sh * 2 + 46 * sc + gap

    # grid
    rows, cols, cells = s["rows"], s["cols"], s["cells"]
    notes = s.get("notes")
    gh = ah - (y - ytop)
    rbox(bg, x0, y, aw, gh, T["panel"], 16)
    lw = aw * 0.26
    th = 92 * sc
    bg.text(x0 + lw + (aw - lw) / 2, y + 28 * sc, s.get("col_title", ""), color=T["text-2"], fontsize=px(21),
            ha="center", va="center", weight="medium")
    bg.text(x0 + 24, y + 28 * sc, s.get("row_title", ""), color=T["text-2"], fontsize=px(21), va="center",
            weight="medium")
    cw = (aw - lw - 24) / len(cols)
    for j, c in enumerate(cols):
        bg.text(x0 + lw + cw * j + cw / 2, y + th - 22 * sc, c, color=T["text-3"], fontsize=px(18), ha="center",
                va="center")
    rh = (gh - th - 20) / len(rows)
    chaser = s.get("chaser", 1)
    for i, r in enumerate(rows):
        ry = y + th + rh * i
        bg.text(x0 + 24, ry + rh / 2, r, color=T["text"], fontsize=px(22), va="center", weight="medium")
        for j in range(len(cols)):
            k = cells[i][j]
            cx, cy = x0 + lw + cw * j + 5, ry + 5
            col = T["positive-tint"] if k == chaser else T["fill"]
            rbox(bg, cx, cy, cw - 10, rh - 10, col, 10)
            if crests[k] is not None:
                off = 12 * sc if (notes and notes[i][j]) else 0
                icon(fig, crests[k], cx + (cw - 10) / 2, cy + (rh - 10) / 2 - off, min(cw, rh) * 0.45, z=30)
            if notes and notes[i][j]:
                bg.text(cx + (cw - 10) / 2, cy + rh - 22 * sc, notes[i][j], color=T["text-3"], fontsize=px(14),
                        ha="center", va="center")
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2])
