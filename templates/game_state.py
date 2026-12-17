"""Stacked bar per team: share of playing time ahead / level / behind (PropsData poster style, X format).
Usage: python3 game_state.py spec.json out.png   (logos/ and flags/ next to this file, see README)
spec: {fmt?: "tall", chip, kicker?, title, subtitle, date, flag?, value_label: "Min ahead", value_key?: "ahead"|"level"|"behind",
       highlight?: team_id, rows: [{name, team_id, ahead, level, behind}]}  (minutes; sorted by caller)
"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, panel, px, icon, load_png, glyph, DISPLAY

HERE = os.path.dirname(os.path.abspath(__file__))


def asset(kind, key):
    p = os.path.join(HERE, kind, f"{key}.png")
    return load_png(p) if key is not None and os.path.exists(p) else None


def main(spec, out):
    s = json.load(open(spec))
    cols = [("ahead", T["positive"]), ("level", T["selected"]), ("behind", T["negative"])]
    leg = [(glyph(" ", c), l) for (_, c), l in zip(cols, ["Ahead", "Level", "Behind"])]
    fig, (x0, y0, w, h), sc = frame(s.get("fmt", "tall"), s.get("chip", ""), s.get("kicker", ""), s["title"],
                                    s.get("subtitle", ""), s.get("date", ""), False,
                                    flag=asset("flags", s.get("flag")), legend=leg)
    W, H = fig.get_size_inches() * 100
    inner = panel(fig, [x0, y0, w, h], pad=24)
    ax = fig.add_axes(inner); ax.axis("off")
    aw, ah = inner[2] * W, inner[3] * H
    ax.set_xlim(0, aw); ax.set_ylim(ah, 0)
    rows = s["rows"]; top = 34; rh = (ah - top) / len(rows)
    bx, bw = 330, aw - 330 - 90
    ax.text(aw, 10, s.get("value_label", "Min ahead"), color=T["text-3"], fontsize=px(20), va="center", ha="right")
    for i, r in enumerate(rows):
        y = top + rh * (i + 0.5); hl = r["team_id"] == s.get("highlight")
        if hl:
            ax.axhspan(y - rh / 2, y + rh / 2, color=T["page"], lw=0, zorder=0)
        im = asset("logos", r["team_id"])
        if im is None:
            print("missing crest", r["team_id"])
        else:
            icon(fig, im, inner[0] * W + 24, (1 - inner[1] - inner[3]) * H + y, min(38, rh * 0.78), z=30)
        ax.text(56, y, r["name"], color=T["text"], fontsize=px(28), va="center", weight="semibold")
        tot = r["ahead"] + r["level"] + r["behind"]; x = bx
        for k, c in cols:
            d = bw * r[k] / tot
            ax.barh(y, d - 2, left=x, height=rh * 0.52, color=c, lw=0, zorder=2); x += d
        ax.text(aw, y, str(r[s.get("value_key", "ahead")]), color=T["text"], fontsize=px(28), va="center", ha="right", weight="bold",
                family=DISPLAY)
    fig.savefig(out, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
