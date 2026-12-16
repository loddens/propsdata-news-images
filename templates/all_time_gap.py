"""All-time gap (X format 1200x1500): how the all-time points gap between two clubs has moved season by season,
with the model's projection to the end of this season (purple dashed). all_time_race family, built 16 Dec 2026.
Spec: {chip, title, subtitle, date, flag?, crest_a, crest_b (logos/<id>), series: [[season_end_year, gap], ...],
       now: gap, now_x: 2026.45, proj: gap at season end, proj_x: 2027, peak_label, now_label, proj_label,
       tiles: [{crest, big, label}], y_label}
Usage: python3 all_time_gap.py spec.json out.png"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, panel, px, rbox, icon, load_png, style_axes, DISPLAY
HERE = os.path.dirname(os.path.abspath(__file__))


def _a(kind, k):
    for d in (HERE, os.path.dirname(HERE)):
        p = os.path.join(d, kind, f"{k}.png")
        if k is not None and os.path.exists(p):
            return load_png(p)


def main(spec, out):
    s = json.load(open(spec))
    fig, (x0, y0, w, h), sc = frame("x", s.get("chip", ""), "", s["title"], s.get("subtitle", ""), s.get("date", ""),
                                    False, flag=_a("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100
    bg = fig.axes[0]; top = (1 - y0 - h) * H; th = 170; n = len(s["tiles"]); g = 16
    tw = (w * W - g * (n - 1)) / n
    for i, t in enumerate(s["tiles"]):
        tx = x0 * W + i * (tw + g)
        rbox(bg, tx, top, tw, th, T["panel"], 16)
        cr = _a("logos", t.get("crest")); ox = tx + 24
        if cr is not None:
            icon(fig, cr, tx + 64, top + th / 2, 76, z=30); ox = tx + 122
        bg.text(ox, top + th * 0.40, t["big"], color=T["text"], fontsize=px(46), weight="bold", va="center", family=DISPLAY)
        bg.text(ox, top + th * 0.77, t["label"], color=T["text-3"], fontsize=px(19), va="center")
    inner = panel(fig, [x0, y0, w, h - (th + 20) / H], pad=26)
    ax = fig.add_axes([inner[0] + 60 / W, inner[1] + 44 / H, inner[2] - 80 / W, inner[3] - 100 / H]); style_axes(ax)
    xs = [a for a, _ in s["series"]] + [s["now_x"]]; ys = [b for _, b in s["series"]] + [s["now"]]
    ax.fill_between(xs, ys, color=T["avg-against"], alpha=0.16, lw=0, zorder=2)
    ax.plot(xs, ys, color=T["text"], lw=4, zorder=4, solid_capstyle="round")
    ax.plot([s["now_x"], s["proj_x"]], [s["now"], s["proj"]], color=T["projected"], lw=4, ls=(0, (2, 1.4)), zorder=4)
    m = max(range(len(ys)), key=lambda i: ys[i]); top_ = ys[m]
    ax.set_ylim(0, top_ * 1.16); ax.set_xlim(xs[0] - 0.5, s["proj_x"] + 1.6)
    ax.scatter([xs[m]], [top_], s=130, color=T["text"], zorder=5); ax.scatter([s["now_x"]], [s["now"]], s=130, color=T["text"], zorder=6)
    ax.scatter([s["proj_x"]], [s["proj"]], s=130, color=T["projected"], zorder=6)
    ax.annotate(s["peak_label"], (xs[m], top_), xytext=(0, 20), textcoords="offset points", ha="center", color=T["text"],
                fontsize=px(25), weight="bold", family=DISPLAY)
    ax.annotate(s["now_label"], (s["now_x"], s["now"]), xytext=(-58, -2), textcoords="offset points", ha="right", va="center", color=T["text"],
                fontsize=px(25), weight="bold", family=DISPLAY, arrowprops=dict(arrowstyle="-", color=T["text-3"], lw=1.2))
    tk = s.get("ticks") or [1993, 2000, 2005, 2010, 2015, 2020, 2026]
    ax.set_xticks(tk); ax.set_xticklabels([f"{t-1}/{str(t)[2:]}" for t in tk])
    fig.text(inner[0], inner[1] + inner[3] - 4 / H, s["y_label"], color=T["text-2"], fontsize=px(20), va="top")
    if s.get("proj_label"):
        fig.text(inner[0] + inner[2], inner[1] + inner[3] - 4 / H, s["proj_label"], color="#b79ae8", fontsize=px(20), va="top", ha="right", weight="semibold")
    fig.savefig(out, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
