"""One team's share of something per match (e.g. possession): a 0-100 bar per match with a 50% mark, opponent crest,
score and W/D/L colour. Rows sorted as given (e.g. lowest share first).
Usage: python3 share_bars.py spec.json out.png   (logos/<id>.png next to this file or in ../logos)
spec: {chip, kicker?, title, subtitle, date, team_id, head: "Share of the ball", matches: [{team_id, name, home, share: 0-100, gf, ga}]}
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, panel, px, rbox, icon, load_png, DISPLAY
HERE = os.path.dirname(os.path.abspath(__file__))


def crest(i):
    for d in ("logos", "../logos"):
        p = os.path.join(HERE, d, f"{i}.png")
        if i is not None and os.path.exists(p):
            return load_png(p)
    raise SystemExit(f"crest missing: {i}")


def main(spec, out):
    s = json.load(open(spec)); ms = s["matches"]
    fig, rect, sc = frame("x", s.get("chip", ""), s.get("kicker", ""), s["title"], s.get("subtitle", ""),
                          s.get("date", ""), False, crest=crest(s["team_id"]))
    W, H = fig.get_size_inches() * 100
    inn = panel(fig, rect, 26)
    ax = fig.add_axes(inn); ax.axis("off")
    w, h = inn[2] * W, inn[3] * H
    ax.set_xlim(0, w); ax.set_ylim(h, 0)
    X0, Y0 = inn[0] * W, H - inn[1] * H - h
    top = 40; rh = (h - top) / len(ms)
    bx, be = w * .36, w - 130
    X = lambda v: bx + (be - bx) * v / 100
    ax.text(0, 12, "Opponent", color=T["text-3"], fontsize=px(18), va="center")
    ax.text(bx, 12, s["head"], color=T["text-3"], fontsize=px(18), va="center")
    ax.text(X(50), 12, "50%", color=T["text-2"], fontsize=px(18), va="center", ha="center")
    ax.text(w - 48, 12, "Result", color=T["text-3"], fontsize=px(18), va="center", ha="center")
    for i, m in enumerate(ms):
        y = top + rh * (i + .5); cs = min(rh * .74, 46); bh = rh * .56
        icon(fig, crest(m["team_id"]), X0 + cs / 2, Y0 + y, cs)
        t = ax.text(cs + 14, y, m["name"], color=T["text"], fontsize=px(22), va="center", weight="semibold")
        bb = t.get_window_extent(fig.canvas.get_renderer())
        ax.text(cs + 14 + bb.width + 10, y, "H" if m["home"] else "A", color=T["text-3"], fontsize=px(17), va="center")
        res = (m["gf"] > m["ga"]) - (m["gf"] < m["ga"])
        col = {1: T["positive"], 0: "#66666c", -1: T["negative"]}[res]
        rbox(ax, bx, y - bh / 2, be - bx, bh, T["fill"], 6)
        rbox(ax, bx, y - bh / 2, X(m["share"]) - bx, bh, col, 6)
        ax.text(X(m["share"]) - 10, y, f"{m['share']}%", color="#ffffff", fontsize=px(22), va="center", ha="right", weight="bold", family=DISPLAY)
        rbox(ax, w - 96, y - bh / 2, 96, bh, {1: T["positive-tint"], 0: T["fill"], -1: T["negative-tint"]}[res], 8)
        ax.text(w - 48, y, f"{m['gf']}–{m['ga']}", color={1: T["positive-text"], 0: T["text-2"], -1: T["negative-text"]}[res],
                fontsize=px(22), va="center", ha="center", weight="bold", family=DISPLAY)
    ax.plot([X(50)] * 2, [26, h], color=T["text-2"], lw=2, ls=(0, (3, 3)), zorder=9)
    fig.savefig(out, facecolor=T["page"]); print(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
