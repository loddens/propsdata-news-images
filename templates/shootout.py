"""Penalty shoot-out card (X format, 1200x1500): every kick in order, one row per round, both teams side by side.
Green = scored, red = saved, grey = missed (post / off target). Crests + shoot-out score on top, score after 90/120 under it.
Only use when every kick is confirmed by a reliable match centre. Minimal text; the story goes in the tweet.

Spec (JSON):
{ "flag": "it", "chip": "Coppa Italia, last 16", "title": "...", "subtitle": "", "date": "15 Dec 2026",
  "left": {"name": "Palermo", "team_id": 2715, "score": 1}, "right": {"name": "Bologna", "team_id": 2685, "score": 2},
  "after": "1–1 after 90 minutes",
  "rounds": [[{"name": "Pohjanpalo", "res": "saved"}, {"name": "Mbangula", "res": "scored"}], ..., [{...}, null]] }
left = the team that kicked first. null = kick not needed.
Usage: python shootout.py spec.json out.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, px, rbox, icon, load_png, DISPLAY

RES = {"scored": ("Scored", "positive", "positive-text"), "saved": ("Saved", "negative", "negative-text"),
       "post": ("Hit the post", "fill-strong", "text-2"), "missed": ("Missed", "fill-strong", "text-2")}


def _asset(kind, key):
    h = os.path.dirname(os.path.abspath(__file__))
    for p in (os.path.join(h, kind, f"{key}.png"), os.path.join(h, "..", kind, f"{key}.png")):
        if key is not None and os.path.exists(p):
            return load_png(p)
    return None


def mark(bg, cx, cy, r, res):
    """Filled disc with a tick (scored) or a cross (not scored), drawn as lines."""
    from matplotlib.patches import Circle
    bg.add_patch(Circle((cx, cy), r, fc=T[RES[res][1]], ec="none", zorder=5))
    k = dict(color="#ffffff", lw=6, solid_capstyle="round", solid_joinstyle="round", zorder=6)
    if res == "scored":
        bg.plot([cx - r * .42, cx - r * .1, cx + r * .45], [cy + r * .04, cy + r * .36, cy - r * .34], **k)
    else:
        d = r * .34
        bg.plot([cx - d, cx + d], [cy - d, cy + d], **k); bg.plot([cx - d, cx + d], [cy + d, cy - d], **k)


def render(s, out):
    fig, area, sc = frame("x", s.get("chip", ""), s.get("kicker", ""), s["title"], s.get("subtitle", ""),
                          s.get("date", ""), odds=False, flag=_asset("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100
    bg = fig.axes[0]
    x0, y, aw, ah = area[0] * W, (1 - area[1] - area[3]) * H, area[2] * W, area[3] * H
    end = y + ah; mid = x0 + aw / 2
    hh = 230
    rbox(bg, x0, y, aw, hh, T["panel"], 16)
    for side, t in ((-1, s["left"]), (1, s["right"])):
        im = _asset("logos", t.get("team_id"))
        if im is not None:
            icon(fig, im, mid + side * 370, y + 88, 112)
        bg.text(mid + side * 370, y + 182, t["name"], color=T["text"], fontsize=px(26), weight="bold", ha="center", va="center")
    bg.text(mid, y + 92, f"{s['left']['score']}–{s['right']['score']}", color=T["text"], fontsize=px(84), weight="bold",
            ha="center", va="center", family=DISPLAY)
    bg.text(mid, y + 182, s.get("after", ""), color=T["text-2"], fontsize=px(21), ha="center", va="center")
    y += hh + 16
    R = s["rounds"]; gap = 12
    rh = (end - y - gap * (len(R) - 1)) / len(R)
    cw = (aw - 84) / 2
    for i, pair in enumerate(R):
        cy = y + rh / 2
        bg.text(mid, cy, str(i + 1), color=T["text-3"], fontsize=px(30), weight="bold", ha="center", va="center", family=DISPLAY)
        for side, kick in zip((-1, 1), pair):
            bx = x0 if side < 0 else x0 + aw - cw
            rbox(bg, bx, y, cw, rh, T["panel"] if kick else T["popup"], 14)
            if not kick:
                bg.text(bx + cw / 2, cy, "Not needed", color=T["text-3"], fontsize=px(22), ha="center", va="center")
                continue
            r = min(rh * .29, 40)
            mx = bx + cw - 34 - r if side < 0 else bx + 34 + r
            mark(bg, mx, cy, r, kick["res"])
            tx = bx + 30 if side < 0 else bx + cw - 30
            ha = "left" if side < 0 else "right"
            bg.text(tx, cy - 20, kick["name"], color=T["text"], fontsize=px(28), weight="bold", ha=ha, va="center")
            bg.text(tx, cy + 25, RES[kick["res"]][0], color=T[RES[kick["res"]][2]], fontsize=px(22), ha=ha, va="center", weight="medium")
        y += rh + gap
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2])
