"""Model vs market over time: our model's chance and the bookmakers' margin-free chance for one team and
market, day by day, with two snapshot tiles (then / now) and an optional table strip.
Used for model_vs_market follow-ups ("the market has moved towards our model").

spec = {
  "chip": "LaLiga 2", "kicker": "Model vs market", "title": "...", "subtitle": "...", "date": "24 Dec 2026",
  "crest": "path.png", "flag": "path.png" (optional),
  "series": [{"d": "2026-12-02", "model": 0.72, "book": 0.24}, ...]   (book may be null),
  "tiles": [{"label": "3 Dec", "model": 0.71, "book": 0.25, "odds": "3.75"}, {"label": "Today", ...}],
  "table": [{"crest": "path.png", "team": "Castellón", "pts": 46, "note": "19 games"}, ...]  (optional),
  "odds": true
}
python3 market_move.py spec.json out.png
"""
import json, os, sys, datetime as dt
import matplotlib.dates as mdates
from brand import T, frame, panel, style_axes, px, rbox, glyph, icon, load_png, DISPLAY

HERE = os.path.dirname(os.path.abspath(__file__))


def render(s, out, fmt="x"):
    ic_model = load_png(os.path.join(HERE, "logo_icon.png"))
    ic_book = glyph("B", T["bookmaker"])
    crest = load_png(s["crest"]) if s.get("crest") else None
    fig, area, sc = frame(fmt, s.get("chip", ""), s.get("kicker", ""), s["title"], s.get("subtitle", ""),
                          s.get("date", ""), odds=s.get("odds", True), crest=crest,
                          legend=[(ic_model, "Our model"), (ic_book, s.get("book_label", "Bookmakers, margin removed"))])
    W, H = fig.get_size_inches() * 100
    bg = fig.add_axes([0, 0, 1, 1], zorder=-4); bg.axis("off"); bg.set_xlim(0, W); bg.set_ylim(H, 0)
    x0 = area[0] * W; aw = area[2] * W
    y = (1 - area[1] - area[3]) * H; ybot = (1 - area[1]) * H

    # tiles
    tiles = s.get("tiles", [])
    th = 190 * sc; gap = 20
    tw = (aw - gap * (len(tiles) - 1)) / max(1, len(tiles))
    isz = 34 * sc
    for i, t in enumerate(tiles):
        tx = x0 + i * (tw + gap)
        rbox(bg, tx, y, tw, th, T["card"], 16)
        bg.text(tx + 24, y + 22, t["label"], color=T["text-3"], fontsize=px(20), weight="medium", va="top")
        for j, (ic, key, c) in enumerate([(ic_model, "model", T["text"]), (ic_book, "book", T["bookmaker"])]):
            yy = y + 78 * sc + j * 56 * sc
            icon(fig, ic, tx + 24 + isz / 2, yy, isz)
            bg.text(tx + 24 + isz + 14, yy, f"{t[key]*100:.0f}%", color=c, fontsize=px(36), weight="bold",
                    va="center", family=DISPLAY)
            if key == "book" and t.get("odds"):
                bg.text(tx + tw - 24, yy, f"odds {t['odds']}", color=T["text-3"], fontsize=px(20), va="center", ha="right")
    y += th + 24

    # table strip
    table = s.get("table") or []
    rh = 64 * sc
    if table:
        hh = len(table) * rh + 24
        rbox(bg, x0, ybot - hh, aw, hh, T["card"], 16)
        for i, r in enumerate(table):
            cy = ybot - hh + 12 + rh * i + rh / 2
            bg.text(x0 + 24, cy, str(i + 1), color=T["text-3"], fontsize=px(22), va="center")
            if r.get("crest"):
                icon(fig, load_png(r["crest"]), x0 + 84, cy, 40 * sc)
            bg.text(x0 + 124, cy, r["team"], color=T["text"], fontsize=px(24), weight="medium", va="center")
            if r.get("note"):
                bg.text(x0 + aw - 150 * sc, cy, r["note"], color=T["text-3"], fontsize=px(20), va="center", ha="right")
            bg.text(x0 + aw - 24, cy, f"{r['pts']} pts", color=T["text"], fontsize=px(24), weight="bold",
                    va="center", ha="right", family=DISPLAY)
        ybot -= hh + 24

    # chart
    ph = ybot - y
    inner = panel(fig, [x0 / W, 1 - (y + ph) / H, aw / W, ph / H], pad=24)
    ax = fig.add_axes([inner[0] + 0.075, inner[1] + 0.04, inner[2] - 0.075 - 0.15, inner[3] - 0.07])
    style_axes(ax, "y"); ax.tick_params(labelsize=px(20))
    ser = s["series"]
    d = [dt.date.fromisoformat(r["d"]) for r in ser]
    mx = [a for a, r in zip(d, ser) if r.get("model") is not None]; my = [r["model"] * 100 for r in ser if r.get("model") is not None]
    bx = [a for a, r in zip(d, ser) if r.get("book") is not None]; by = [r["book"] * 100 for r in ser if r.get("book") is not None]
    ax.plot(bx, by, color=T["bookmaker"], lw=px(5), zorder=4, marker="o", ms=px(5))
    ax.plot(mx, my, color=T["text"], lw=px(6), zorder=5)
    ax.set_ylim(0, 100)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.xaxis.set_major_locator(mdates.DayLocator(bymonthday=[1, 8, 15, 22]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%-d %b"))
    ax.set_xlim(d[0], d[-1])
    ends = sorted([(my[-1], mx[-1], T["text"], ic_model), (by[-1], bx[-1], T["bookmaker"], ic_book)], key=lambda e: e[0])
    if ends[1][0] - ends[0][0] < 9:
        ends[1] = (ends[0][0] + 9, *ends[1][1:])
    esz = 38 * sc
    for yv, xd, c, ic in ends:
        X0, Y0 = ax.transData.transform((mdates.date2num(d[-1]), yv))
        icon(fig, ic, X0 + 14 + esz / 2, H - Y0, esz, z=40)
        ax.annotate(f"{yv:.0f}%", (d[-1], yv), xytext=(px(14) + esz * 0.75 + 6, 0), textcoords="offset points",
                    va="center", color=c, fontsize=px(24), weight="bold", annotation_clip=False, family=DISPLAY)
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2], *(sys.argv[3:4] or ["x"]))
