"""Scenario matrix (X format 1200x1500): two simultaneous matches, 3x3 grid of their results and what each
combination means (e.g. who wins the title). Pure table logic; each cell can carry a short outcome label, an optional
second line, a tone (good_a / good_b / split / neutral) and an optional probability (Pinnacle, margin removed).
Built 13 Dec 2026 (Eliteserien final day).

Spec (JSON):
{ "fmt": "x", "flag": "no", "chip": "..", "kicker": "..", "title": "..", "subtitle": "..", "date": "13 Dec 2026",
  "a": {"name": "Bodø/Glimt", "team_id": 656, "sub": "v Sarpsborg", "labels": ["Win", "Draw", "Loss"]},
  "b": {"name": "Viking", "team_id": 1164, "sub": "v HamKam", "labels": ["Win", "Draw", "Loss"]},
  "cells": [[{"text": "Bodø", "sub": "champions", "tone": "a", "p": 0.79}, ...3], ...3 rows (a's result)],
  "tones": {"a": "#eabb3f", "b": "#c8102e"},     # optional colours per side; "split" draws both
  "note": "Probabilities: Pinnacle, margin removed" }
Usage: python3 scenario_matrix.py spec.json out.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, panel, px, rbox, icon, load_png, DISPLAY


def _asset(kind, key):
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
    return f"{v*100:.0f}%" if v >= 0.095 else f"{v*100:.1f}%"


def main(spec, out):
    s = json.load(open(spec))
    fig, (x0, y0, w, h), sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"],
                                    s.get("subtitle", ""), s.get("date", ""), False, flag=_asset("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100
    inner = panel(fig, [x0, y0, w, h], pad=22)
    ax = fig.add_axes(inner); ax.axis("off")
    aw, ah = inner[2] * W, inner[3] * H
    ax.set_xlim(0, aw); ax.set_ylim(ah, 0)
    bb = ax.get_position()
    to_fig = lambda x, y: (bb.x0 * W + x * bb.width * W / aw, (1 - bb.y1) * H + y * bb.height * H / ah)
    tones = {"a": T["positive-tint"], "b": T["negative-tint"], "neutral": T["fill"]}
    tcol = {"a": T["positive-text"], "b": T["negative-text"], "neutral": T["text-2"]}
    A, B = s["a"], s["b"]
    left = aw * 0.24; top = 150; note_h = 44 if s.get("note") else 0
    gw = (aw - left) / 3; gh = (ah - top - note_h) / 3; g = 10
    # column header: team b
    cb = _asset("logos", B.get("team_id")); cxm = left + (aw - left) / 2
    if cb is not None:
        icon(fig, cb, *to_fig(cxm - 120, 34), 52 * sc, z=30)
    ax.text(cxm - 84, 26, B["name"], color=T["text"], fontsize=px(25), weight="semibold", va="center")
    ax.text(cxm - 84, 58, B.get("sub", ""), color=T["text-3"], fontsize=px(17), va="center")
    for j, lab in enumerate(B.get("labels", ["Win", "Draw", "Loss"])):
        ax.text(left + gw * (j + 0.5), 118, lab, color=T["text-2"], fontsize=px(20), ha="center", va="center")
    # row header: team a
    ca = _asset("logos", A.get("team_id"))
    if ca is not None:
        icon(fig, ca, *to_fig(34, 34), 52 * sc, z=30)
    ax.text(0, 88, A["name"], color=T["text"], fontsize=px(25), weight="semibold", va="center")
    ax.text(0, 118, A.get("sub", ""), color=T["text-3"], fontsize=px(17), va="center")
    for i, lab in enumerate(A.get("labels", ["Win", "Draw", "Loss"])):
        ax.text(left - 22, top + gh * (i + 0.5), lab, color=T["text-2"], fontsize=px(20), ha="right", va="center")
    for i, row in enumerate(s["cells"]):
        for j, c in enumerate(row):
            x, y = left + gw * j + g / 2, top + gh * i + g / 2
            tone = c.get("tone", "neutral")
            if tone == "split":
                rbox(ax, x, y, gw - g, gh - g, T["fill"], 12)
                rbox(ax, x, y, gw - g, gh - g, (0.92, 0.73, 0.25, 0.16), 12)
                col = T["bookmaker"]
            else:
                rbox(ax, x, y, gw - g, gh - g, tones[tone], 12); col = tcol[tone]
            cx, cy = x + (gw - g) / 2, y + (gh - g) / 2
            ax.text(cx, cy - 26 * sc, c["text"], color=col, fontsize=px(25), ha="center", va="center",
                    weight="bold", family=DISPLAY)
            if c.get("sub"):
                ax.text(cx, cy + 10 * sc, c["sub"], color=T["text-2"], fontsize=px(16), ha="center", va="center")
            if c.get("p") is not None:
                ax.text(cx, cy + 44 * sc, pct(c["p"]), color=T["text-3"], fontsize=px(16), ha="center", va="center")
    if s.get("note"):
        ax.text(0, ah - 14, s["note"], color=T["text-3"], fontsize=px(16), va="center")
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
