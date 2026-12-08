"""Data Center card, PropsData poster style (wide 1600x900).
Usage: python3 dc_card.py spec.json out.png
spec: {chip, kicker, title, subtitle, date, stat_short: "O", line: 3.5, odds: 1.30, book: "Bet365",
       projection?: 4.8, games: [{d, opp, short?, home, v}]}   newest first, up to 20. No fair odds.
"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, panel, px, rbox, style_axes


def hit(vals, line, n):
    v = vals[:n]
    return sum(1 for x in v if x > line), len(v)


def main(spec, out):
    s = json.load(open(spec))
    g = [x for x in s["games"] if x["v"] is not None][:20]
    vals = [x["v"] for x in g]; line = s["line"]
    fig, (x0, y0, w, h), sc = frame("wide", s.get("chip", ""), s.get("kicker", "Data Center"),
                                    s["title"], s.get("subtitle", ""), s.get("date", ""), odds=True)
    W, H = 1600, 900
    th = 96 / H
    tiles = fig.add_axes([x0, y0 + h - th, w, th]); tiles.axis("off")
    tiles.set_xlim(0, w * W); tiles.set_ylim(0, th * H)
    x = 0; tw = 150; gap = 12; hh = th * H
    rbox(tiles, x, 0, 260, hh, T["fill"], 8)
    tiles.text(x + 20, hh * 0.68, f'Line {line}', color=T["on-bookmaker"], fontsize=px(20), weight="semibold",
               va="center", bbox=dict(boxstyle="round,pad=0.3", fc=T["bookmaker"], ec="none"))
    tiles.text(x + 20, hh * 0.28, f'{s["odds"]:.2f}', color=T["text"], fontsize=px(28), weight="semibold", va="center")
    tiles.text(x + 110, hh * 0.28, s["book"], color=T["text-3"], fontsize=px(18), va="center")
    x += 260 + gap
    for n in (5, 10, 20):
        hh_, t = hit(vals, line, n); pct = hh_ / t if t else 0
        ok = pct >= 0.5
        rbox(tiles, x, 0, tw, hh, T["fill"], 8, ec=(T["positive"] if ok else T["negative"]), lw=2, alpha=1)
        tiles.text(x + tw / 2, hh * 0.6, f"{pct:.0%}", color=T["positive-text"] if ok else T["negative-text"],
                   fontsize=px(40), weight="semibold", ha="center", va="center")
        tiles.text(x + tw / 2, hh * 0.2, f"L{n} {s.get('stat_short','O')}", color=T["text-3"], fontsize=px(20),
                   ha="center", va="center")
        x += tw + gap
    avg = sum(vals) / len(vals)
    rbox(tiles, x, 0, tw, hh, T["fill"], 8)
    tiles.text(x + tw / 2, hh * 0.6, f"{avg:.1f}", color=T["text"], fontsize=px(40), weight="semibold", ha="center", va="center")
    tiles.text(x + tw / 2, hh * 0.2, "Average", color=T["text-3"], fontsize=px(20), ha="center", va="center")
    x += tw + gap
    if s.get("projection") is not None:
        rbox(tiles, x, 0, tw, hh, T["fill"], 8)
        tiles.text(x + tw / 2, hh * 0.6, f'{s["projection"]:.1f}', color=T["projected"], fontsize=px(40),
                   weight="semibold", ha="center", va="center")
        tiles.text(x + tw / 2, hh * 0.2, "Projection", color=T["text-3"], fontsize=px(20), ha="center", va="center")

    inner = panel(fig, [x0, y0, w, h - th - 16 / H])
    ax = fig.add_axes([inner[0] + 0.035, inner[1] + 0.07, inner[2] - 0.06, inner[3] - 0.08])
    style_axes(ax, grid="y"); ax.yaxis.tick_right()
    gg = list(reversed(g)); vv = [x["v"] for x in gg]; xs = list(range(len(vv)))
    ax.bar(xs, vv, color=[T["positive"] if v > line else T["negative"] for v in vv], width=0.66, zorder=3)
    for i, v in enumerate(vv):
        ax.text(i, v + 0.1, str(v), ha="center", va="bottom", color=T["text"], fontsize=px(18), weight="semibold")
    labels = [f'{x.get("short", x["opp"][:9])}\n{"H" if x["home"] else "A"}' for x in gg]
    if s.get("projection") is not None:
        n = len(vv); xs.append(n)
        ax.bar(n, s["projection"], color=T["projected"], width=0.66, zorder=3)
        ax.text(n, s["projection"] + 0.1, f'{s["projection"]:.1f}', ha="center", va="bottom", color=T["text"],
                fontsize=px(18), weight="semibold")
        labels.append("Next")
    ax.axhline(line, color=T["bookmaker"], lw=2, zorder=5)
    ax.text(-0.75, line, f"{line}", color=T["on-bookmaker"], fontsize=px(16), weight="semibold", va="center",
            ha="right", zorder=6, bbox=dict(boxstyle="round,pad=0.25", fc=T["bookmaker"], ec="none"))
    ax.axhline(avg, color=T["text-3"], lw=2, ls=(0, (4, 3)), zorder=4)
    ax.set_xlim(-0.6, len(xs) - 0.4)
    ax.set_xticks(xs); ax.set_xticklabels(labels, fontsize=px(15), color=T["text-3"])
    top = max(vv + [s.get("projection") or 0]) + 1
    ax.set_ylim(0, top); ax.set_yticks([round(top * k / 3) for k in (1, 2, 3)])
    fig.savefig(out, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
