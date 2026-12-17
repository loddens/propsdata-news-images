"""Cut-off table (X format, 1200x1500): the clubs around a line, with the tie-break columns side by side and the cell
that decided it marked. Spec (JSON):
{ "fmt": "x", "chip": "...", "kicker": "...", "title": "...", "subtitle": "...", "date": "...",
  "columns": [{"key": "pts", "label": "Points"}, {"key": "gd", "label": "Goal diff"}, {"key": "gf", "label": "Goals scored"}],
  "cut": {"after": 24, "above": "Play-offs", "below": "Out"},
  "rows": [{"pos": 24, "name": "Hearts", "team_id": 2353, "pts": "7", "gd": "-2", "gf": "7", "tone": "good", "mark": ["gf"]}],
  "extra": {"title": "Chance of the play-offs this morning", "items": [{"name": "Mjallby", "team_id": 1783, "value": "95%"}]} }
Usage: python level_table.py spec.json out.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, px, rbox, icon, DISPLAY
from table_slope import logo


def main(spec, out):
    s = json.load(open(spec))
    fig, (x0, y0, w, h), sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"],
                                    s.get("subtitle", ""), s.get("date", ""))
    W, H = fig.get_size_inches() * 100
    bg = fig.axes[0]
    X, Y, WW, HH = x0 * W, (1 - y0 - h) * H, w * W, h * H
    ex = s.get("extra"); eh = 210 if ex else 0
    th = HH - (eh + 18 if ex else 0)
    rbox(bg, X, Y, WW, th, T["panel"], 16)
    rows, cols, cut = s["rows"], s["columns"], s["cut"]
    top = Y + 70; gap = 64; rh = (Y + th - 16 - top - gap) / len(rows)
    c0 = X + WW * 0.46; cw = (X + WW - 14 - c0) / len(cols)
    for j, c in enumerate(cols):
        bg.text(c0 + (j + .5) * cw, Y + 40, c["label"], color=T["text-3"], fontsize=px(18), ha="center", va="center")
    y = top
    for r in rows:
        tone = r.get("tone"); mid = y + rh / 2
        col = {"good": T["positive-text"], "bad": T["negative-text"]}.get(tone, T["text-2"])
        if tone:
            rbox(bg, X + 12, y + 5, WW - 24, rh - 10, T["fill"], 12)
        bg.text(X + 48, mid, str(r["pos"]), color=T["text-3"], fontsize=px(22), ha="center", va="center")
        im = logo(r["team_id"])
        if im is not None:
            icon(fig, im, X + 112, mid, min(64, rh * .6))
        bg.text(X + 162, mid, r["name"], color=T["text"] if tone else T["text-2"], fontsize=px(26 if tone else 23),
                va="center", weight="bold" if tone else "normal")
        for j, c in enumerate(cols):
            cx = c0 + (j + .5) * cw; m = c["key"] in r.get("mark", [])
            if m:
                rbox(bg, cx - 48, mid - rh * .34, 96, rh * .68, T["positive-tint"] if tone == "good" else T["negative-tint"], 10)
            bg.text(cx, mid, r[c["key"]], color=col if m else (T["text"] if tone else T["text-2"]),
                    fontsize=px(36 if m else 26), weight="bold" if m else "normal", ha="center", va="center", zorder=10)
        y += rh
        if r["pos"] == cut["after"]:
            my = y + gap / 2
            bg.plot([X + 20, X + WW - 20], [my, my], color=T["bookmaker"], lw=1.6, ls=(0, (5, 4)))
            bg.text(X + 24, my - 5, cut["above"] + " ↑", color=T["bookmaker"], fontsize=px(16), va="bottom")
            bg.text(X + 24, my + 5, cut["below"] + " ↓", color=T["bookmaker"], fontsize=px(16), va="top")
            y += gap
    if ex:
        ey = Y + HH - eh; n = len(ex["items"]); bw = (WW - 18 * (n - 1)) / n
        for i, it in enumerate(ex["items"]):
            bx = X + i * (bw + 18)
            rbox(bg, bx, ey, bw, eh, T["panel"], 16)
            bg.text(bx + 26, ey + 42, ex["title"], color=T["text-3"], fontsize=px(17), va="center")
            im = logo(it["team_id"])
            if im is not None:
                icon(fig, im, bx + 66, ey + 130, 76)
            bg.text(bx + 126, ey + 130, it["value"], color=T["text"], fontsize=px(62), weight="bold", va="center",
                    family=DISPLAY)
    fig.savefig(out, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
