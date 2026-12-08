"""Table, PropsData poster style. One column block (<=12 rows) or two (more rows).
Usage: python3 table_chart.py spec.json out.png
spec: {fmt: "wide"|"tall", chip, kicker, title, subtitle, date, odds?: false,
       columns: [{key, label, fmt?: "{:.1f}", highlight?: true, diff?: true}],
       rows: [{team, <key>: value}]}   rows sorted
"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, panel, px, rbox


def fmtv(v, f):
    return "–" if v is None else (f.format(v) if f else str(v))


def main(spec, out):
    s = json.load(open(spec))
    fig, (x0, y0, w, h), sc = frame(s.get("fmt", "wide"), s.get("chip", ""), s.get("kicker", ""), s["title"],
                                    s.get("subtitle", ""), s.get("date", ""), s.get("odds", False))
    rows, cols = s["rows"], s["columns"]
    nb = 2 if len(rows) > 12 else 1
    per = -(-len(rows) // nb)
    W, H = fig.get_size_inches() * 100
    gap = 16 / W
    bw = (w - gap * (nb - 1)) / nb
    for b in range(nb):
        inner = panel(fig, [x0 + b * (bw + gap), y0, bw, h], pad=20)
        ax = fig.add_axes(inner); ax.axis("off")
        aw, ah = inner[2] * W, inner[3] * H
        ax.set_xlim(0, aw); ax.set_ylim(ah, 0)
        rh = (ah - 40) / per
        fs = min(26, rh * 0.48)
        team_x = 44; c0 = aw * 0.56; cw = (aw - c0) / len(cols)
        ax.text(0, 18, "#", color=T["text-3"], fontsize=px(18), va="center")
        ax.text(team_x, 18, "Club", color=T["text-3"], fontsize=px(18), va="center")
        for j, c in enumerate(cols):
            cx = c0 + (j + 0.5) * cw
            if c.get("highlight"):
                rbox(ax, cx - cw / 2 + 4, 36, cw - 8, rh * per, T["fill"], 8, zorder=0)
            ax.text(cx, 18, c["label"], color=T["text-3"], fontsize=px(18), ha="center", va="center")
        for i in range(per):
            k = b * per + i
            if k >= len(rows):
                break
            r = rows[k]; y = 40 + rh * (i + 0.5)
            if i:
                ax.axhline(40 + rh * i, color=T["hairline"], lw=1)
            ax.text(0, y, str(k + 1), color=T["text-3"], fontsize=px(fs * 0.8), va="center")
            ax.text(team_x, y, r["team"], color=T["text-2"], fontsize=px(fs), va="center")
            for j, c in enumerate(cols):
                cx = c0 + (j + 0.5) * cw; v = r.get(c["key"])
                if c.get("diff") and v is not None and abs(v) >= 0.05:
                    pos = v > 0
                    ax.text(cx, y, ("+" if pos else "−") + fmtv(abs(v), c.get("fmt")), ha="center", va="center",
                            color=T["positive-text"] if pos else T["negative-text"], fontsize=px(fs * 0.9),
                            weight="semibold", bbox=dict(boxstyle="round,pad=0.3",
                                                         fc=T["positive-tint"] if pos else T["negative-tint"], ec="none"))
                else:
                    ax.text(cx, y, fmtv(v, c.get("fmt")), ha="center", va="center", fontsize=px(fs),
                            color=T["text"], weight="semibold" if c.get("highlight") else "normal")
    fig.savefig(out, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
