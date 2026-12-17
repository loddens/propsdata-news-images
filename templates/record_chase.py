"""Cumulative count over a season v the record season, with the projected finish (10-90% band).
Usage: python3 record_chase.py spec.json out.png
spec: {chip, title, subtitle, date, flag?|team_id?, n: 38, x_label,
       now: {team_id, vals:[...], label}, record: {team_id, vals:[...], label}, others: [{vals, label?}],
       fan: {mid:[...], lo:[...], hi:[...]} (from the game after now.vals), fan_label, record_line_label, ymax, note?}
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, panel, px, icon, load_png, style_axes, DISPLAY
HERE = os.path.dirname(os.path.abspath(__file__))


def logo(i):
    for d in ("logos", "../logos"):
        f = os.path.join(HERE, d, f"{i}.png")
        if os.path.exists(f): return load_png(f)


def main(spec, out):
    s = json.load(open(spec)); n = s["n"]; now, rec, fan = s["now"], s["record"], s["fan"]
    fig, rect, _ = frame("x", s.get("chip", ""), "", s["title"], s.get("subtitle", ""), s.get("date", ""), False,
                         crest=logo(s["team_id"]) if s.get("team_id") else None,
                         flag=load_png(os.path.join(HERE, "flags", s["flag"] + ".png")) if s.get("flag") else None)
    W, H = fig.get_size_inches() * 100
    x, y, w, h = panel(fig, rect, 28)
    ax = fig.add_axes([x + 52 / W, y + 72 / H, w - 150 / W, h - 82 / H]); style_axes(ax)
    ax.set_xlim(0, n); ax.set_ylim(0, s["ymax"])
    k, top, rt = len(now["vals"]), now["vals"][-1], rec["vals"][-1]
    for o in s.get("others", []):
        ax.plot(range(len(o["vals"]) + 1), [0] + o["vals"], color="#57575c", lw=2, zorder=2)
    ax.axhline(rt, color=T["bookmaker"], lw=1.6, ls=(0, (4, 4)), zorder=3)
    ax.text(.4, rt + s["ymax"] * .012, s["record_line_label"], color=T["bookmaker"], fontsize=px(22), weight="semibold", va="bottom")
    ax.plot(range(len(rec["vals"]) + 1), [0] + rec["vals"], color=T["bookmaker"], lw=4, zorder=4)
    fx = list(range(k, n + 1))
    ax.fill_between(fx, [top] + fan["lo"], [top] + fan["hi"], color=T["projected"], alpha=.28, lw=0, zorder=3)
    ax.plot(fx, [top] + fan["mid"], color=T["projected"], lw=4, ls=(0, (2, 1.2)), zorder=5)
    ax.plot(range(k + 1), [0] + now["vals"], color=T["text"], lw=6, zorder=6, solid_capstyle="round")
    ax.plot([k], [top], "o", color=T["text"], ms=13, zorder=7)
    ax.annotate(now["label"], (k, top), xytext=(-18, 14), textcoords="offset points", color=T["text"], fontsize=px(28),
                weight="bold", ha="right", va="bottom", linespacing=1.2)
    ax.annotate(rec["label"], (k, rec["vals"][k - 1]), xytext=(22, -30), textcoords="offset points", color=T["bookmaker"],
                fontsize=px(24), weight="bold", ha="left", va="top", linespacing=1.2)
    ax.set_xticks([1, 10, 20, 30, n]); ax.tick_params(labelsize=px(21))
    fig.canvas.draw()

    def mark(team, v, txt, col, dy=0):
        X, Y = ax.transData.transform((n, v)); Y = H - Y + dy
        icon(fig, logo(team), X + 46, Y, 46)
        return X, Y
    X, Y = mark(now["team_id"], fan["mid"][-1], "", T["text"])
    fig.text((X + 46) / W, 1 - (Y - 52) / H, f"{fan['mid'][-1]:.0f}", color=T["text"], fontsize=px(36), family=DISPLAY, weight="bold", ha="center", va="center")
    X, Y = mark(rec["team_id"], rt, "", T["bookmaker"], 6)
    fig.text((X + 46) / W, 1 - (Y + 50) / H, str(rt), color=T["bookmaker"], fontsize=px(36), family=DISPLAY, weight="bold", ha="center", va="center")
    ax.annotate(s["fan_label"], (n, fan["lo"][-1]), xytext=s.get("fan_xy", (-6, -150)), textcoords="offset points", color="#b49be6", fontsize=px(22),
                weight="semibold", ha="right", va="top", linespacing=1.25)
    fig.text(x + w / 2, y + 12 / H, s["x_label"], color=T["text-2"], fontsize=px(22), ha="center", va="center")
    fig.savefig(out, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
