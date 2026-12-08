"""Points vs expected points (bars), PropsData News style, portrait 1200x1500.
Usage: python3 xpts_chart.py spec.json out.png
spec: {kicker, title, subtitle, note, date, rows: [{team, pts, xp}]}
"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import C, frame, style_axes


def main(spec, out):
    s = json.load(open(spec))
    rows = sorted(s["rows"], key=lambda r: r["pts"] - r["xp"], reverse=True)
    n = len(rows)
    fig, (x0, y0, w, h) = frame("portrait", s.get("kicker", ""), s["title"], s.get("subtitle", ""),
                                s.get("note", ""), s.get("date", ""))
    ax = fig.add_axes([x0 + w * 0.27, y0, w * 0.6, h])
    style_axes(ax, grid="x")
    diffs = [r["pts"] - r["xp"] for r in rows]
    y = list(range(n))[::-1]
    ax.barh(y, diffs, color=[C["green"] if d >= 0 else C["red"] for d in diffs], height=0.66, zorder=3)
    lim = max(abs(d) for d in diffs) + 3
    ax.set_xlim(-lim, lim)
    ax.axvline(0, color=C["muted"], lw=1, zorder=4)
    for yi, r, d in zip(y, rows, diffs):
        ax.text(d + (0.25 if d >= 0 else -0.25), yi, f"{d:+.1f}", va="center",
                ha="left" if d >= 0 else "right", color=C["white"], fontsize=13, weight="bold", zorder=5)
        ax.text(-lim - 0.4, yi, r["team"], va="center", ha="right", color=C["text"], fontsize=14, clip_on=False)
        ax.text(lim + 0.4, yi, f'{r["pts"]} / {r["xp"]:.1f}', va="center", ha="left",
                color=C["muted"], fontsize=11.5, clip_on=False)
    ax.text(lim + 0.4, n - 0.15, "Pts / xP", ha="left", color=C["green"], fontsize=11.5, weight="bold")
    ax.set_yticks([]); ax.set_ylim(-0.7, n - 0.3)
    fig.savefig(out, facecolor=C["bg"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
