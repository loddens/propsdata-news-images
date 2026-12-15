"""Clinch groups (X format 1200x1500): what every club needs before a final round, by pure table maths.
Clubs as crest tiles (crest, short name, points), grouped by what a result gives them. No model numbers.
Groups come from an exact worst/best-place count per own result (win/draw/loss), see the query in data.method.
Minimal text: the group label says what you see; the story goes in the tweet. Built 15 Dec 2026 (Conference League).

Spec (JSON):
{ "fmt": "x", "flag": "eu", "chip": "Conference League", "kicker": "..", "title": "..", "subtitle": "..", "date": "..",
  "lines": [                                   # panels from top to bottom; each line = one or more panels side by side
    [{"label": "A draw or a win = top 8", "tone": "positive", "cols": 2, "teams": [{"name": "Monaco", "team_id": 1653, "pts": 13}, ...]},
     {"label": "A win = top 8", "tone": "positive", "cols": 3, "teams": [...]}],
    ...] }
tone: positive | market (amber) | negative | neutral -> colour of the dot before the label. cols = tiles per row (sets the panel width).
Usage: python3 clinch_groups.py spec.json out.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, panel, px, rbox, icon, load_png, DISPLAY

TONE = {"positive": T["positive"], "market": T["bookmaker"], "negative": T["negative"], "neutral": T["text-3"],
        "blue": T["avg-against"]}


def _asset(kind, key):
    if key is None:
        return None
    here = os.path.dirname(os.path.abspath(__file__))
    for d in (here, os.path.dirname(here)):
        p = os.path.join(d, kind, f"{key}.png")
        if os.path.exists(p):
            return load_png(p)
    return None


def main(spec, out):
    s = json.load(open(spec))
    fig, (x0, y0, w, h), sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"],
                                    s.get("subtitle", ""), s.get("date", ""), False, flag=_asset("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100
    X, Y, PW, PH = x0 * W, (1 - y0 - h) * H, w * W, h * H
    ax = fig.add_axes([0, 0, 1, 1], zorder=5); ax.axis("off"); ax.set_xlim(0, W); ax.set_ylim(H, 0)
    gap, head = 14, 50
    rows = [max(-(-len(g["teams"]) // g["cols"]) for g in ln) for ln in s["lines"]]
    th = (PH - gap * (len(rows) - 1) - head * len(rows)) / sum(rows)     # tile row height
    y = Y
    for ln, nr in zip(s["lines"], rows):
        ph = head + th * nr; tot = sum(g["cols"] for g in ln)
        avail = PW - gap * (len(ln) - 1); x = X
        for g in ln:
            pw = avail * g["cols"] / tot
            panel(fig, [x / W, 1 - (y + ph) / H, pw / W, ph / H], pad=0)
            rbox(ax, x + 18, y + 20, 14, 14, TONE[g.get("tone", "neutral")], 4)
            ax.text(x + 42, y + 28, g["label"], color=T["text"], fontsize=px(g.get("size", 20)), weight="semibold", va="center")
            cw = (pw - 12) / g["cols"]
            for i, t in enumerate(g["teams"]):
                cx = x + 6 + cw * (i % g["cols"] + 0.5); ty = y + head + th * (i // g["cols"])
                isz = min(th * 0.50, cw * 0.6); cr = _asset("logos", t.get("team_id"))
                if cr is not None:
                    op = cr[..., 3] > 0.5    # very dark crest (e.g. Jablonec): light plate so it can be seen
                    if op.any() and cr[op][:, :3].mean() < 0.2:
                        rbox(ax, cx - isz * 0.56, ty + 2 - isz * 0.06, isz * 1.12, isz * 1.12, T["text"], 10)
                    icon(fig, cr, cx, ty + isz / 2 + 2, isz, z=30)
                ax.text(cx, ty + isz + 20, t["name"], color=T["text-2"], fontsize=px(15.5), ha="center", va="center")
                ax.text(cx, ty + isz + 45, str(t["pts"]), color=T["text"], fontsize=px(18), ha="center", va="center",
                        weight="bold", family=DISPLAY)
            x += pw + gap
        y += ph + gap
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
