"""Model check (X format, 1200x1500): we saw value on day X - did Pinnacle's closing odds prove it?
Header: team crest + legend row that explains every mark (our model, bookmakers, Pinnacle fair value).
Top: three tiles for day X (bookmakers with odds, our model, Pinnacle fair value), each with its icon.
Strip: the three icons on one scale, so you see the model sitting next to Pinnacle and the bookmakers far away.
Middle: model vs bookmakers over time, Pinnacle fair value dashed, day X marked.
Minimal text: the title says what you see (not the conclusion - that goes in the tweet). Optional explainer.
Data: club-model v_outright_backtest_series via model_check.sql; crest from news_team_logos (team_id = PropsData id).
Needs brand.py, logo_wordmark.png, logo_icon.png (PropsData icon) next to this file.

Spec (JSON):
{ "chip": "Serie A · Model check", "kicker": "", "title": "Inter to win Serie A",
  "date": "2 Dec 2026", "crest": "logos/2697.png",
  "series": [{"date": "2026-10-26", "model": 0.671, "book": 0.598, "truth": 0.659, "n": 50,
              "price": 1.45, "bookie": "Betinia"}, ...],   # price/bookie needed on day X
  "day_x": "2026-10-26", "truth_min_n": 20,
  "fair_label": "optional legend text for P, e.g. 'Pinnacle fair value (closing odds since 26 Oct)'",
  "explainer": "optional line at the bottom - normally empty" }
Usage: python model_check.py spec.json out.png [fmt=x]
"""
import json, os, sys
from datetime import date
import matplotlib.dates as mdates
from brand import T, frame, panel, style_axes, px, rbox, wrap, glyph, icon, load_png, DISPLAY

HERE = os.path.dirname(os.path.abspath(__file__))
FAIR = "Pinnacle fair value"


def pct(v):
    return "<0.1%" if v < 0.001 else (">99.9%" if v > 0.999 else f"{v*100:.1f}%")


def render(s, out, fmt="x"):
    ic_model = load_png(os.path.join(HERE, "logo_icon.png"))
    ic_book = glyph("B", T["bookmaker"])
    ic_fair = glyph("P", T["avg-against"], fg="#ffffff", round_=False)
    crest = load_png(s["crest"]) if s.get("crest") else None
    legend = [(ic_model, "Our model"), (ic_book, "Bookmakers"),
              (ic_fair, s.get("fair_label") or "Pinnacle fair value")]
    fig, area, sc = frame(fmt, s.get("chip", ""), s.get("kicker", ""), s["title"],
                          s.get("subtitle", ""), s.get("date", ""), odds=False, crest=crest, legend=legend)
    W, H = fig.get_size_inches() * 100
    ser = s["series"]; d = [date.fromisoformat(r["date"]) for r in ser]
    nmin = s.get("truth_min_n", 20)
    dx = date.fromisoformat(s["day_x"]); rx = ser[d.index(dx)]
    x0, ytop, aw, ah = area[0] * W, (1 - area[1] - area[3]) * H, area[2] * W, area[3] * H  # y down, px
    bg = fig.axes[0]
    truth_ok = rx.get("truth") is not None and (rx.get("n") or 0) >= nmin
    lab_dx = dx.strftime("%-d %b")

    # --- tiles for day X: icon + number only (the legend explains the icons) ---
    book_sub = (f"Odds {rx['price']}" + (f" {rx['bookie']}" if rx.get("bookie") else "")) if rx.get("price") else ""
    tiles = [(ic_book, rx.get("book"), T["bookmaker"], book_sub),
             (ic_model, rx["model"], T["text"], ""),
             (ic_fair, rx.get("truth") if truth_ok else None, T["avg-against"], "")]
    tiles = [t for t in tiles if t[1] is not None]
    ybot = ytop + ah
    bg.text(x0, ytop, lab_dx, color=T["text-3"], fontsize=px(20), weight="medium", va="top")
    ytop += 20 * sc * 1.3 + 10
    gap = 16; tw = (aw - gap * (len(tiles) - 1)) / len(tiles); th = 150 * sc / 1.3
    for i, (ic, v, c, sub) in enumerate(tiles):
        tx = x0 + i * (tw + gap)
        rbox(bg, tx, ytop, tw, th, T["panel"], 16)
        isz = 44 * sc
        icon(fig, ic, tx + 24 + isz / 2, ytop + th / 2, isz)
        ny = ytop + th / 2 - (10 * sc if sub else 0)
        bg.text(tx + 40 + isz, ny, pct(v), color=c, fontsize=px(44), weight="bold", va="center", family=DISPLAY)
        if sub:
            bg.text(tx + 42 + isz, ytop + th - 16, sub, color=T["text-3"], fontsize=px(16), va="bottom")
    y = ytop + th + 16

    # --- closeness strip: the three icons on one scale ---
    if truth_ok and rx.get("book") is not None:
        sh = 130 * sc / 1.3
        rbox(bg, x0, y, aw, sh, T["panel"], 16)
        vals = [rx["book"] * 100, rx["model"] * 100, rx["truth"] * 100]
        lo, hi = min(vals) - 2.5, max(vals) + 2.5
        L, R = x0 + 70, x0 + aw - 70
        X = lambda v: L + (v - lo) / (hi - lo) * (R - L)
        cy = y + sh * 0.5
        bg.plot([L, R], [cy, cy], color=T["fill-strong"], lw=px(4), solid_capstyle="round", zorder=1)
        t, m, b = X(rx["truth"] * 100), X(rx["model"] * 100), X(rx["book"] * 100)
        bg.plot([t, b], [cy, cy], color=T["bookmaker"], lw=px(5), alpha=0.4, zorder=2)
        bg.plot([t, m], [cy, cy], color=T["text"], lw=px(5), alpha=0.5, zorder=2)
        isz = 54 * sc
        for xx, ic in ((b, ic_book), (t, ic_fair), (m, ic_model)):
            icon(fig, ic, xx, cy, isz, z=25)
        y += sh + 16

    # --- optional explainer at bottom (default: none; explanations go in the tweet) ---
    eh = 0
    if s.get("explainer"):
        lines = wrap(fig, s["explainer"], px(19), "normal", aw - 56)
        eh = len(lines) * 19 * sc * 1.45 + 40
        rbox(bg, x0, ybot - eh, aw, eh, T["card"], 16)
        for i, ln in enumerate(lines):
            bg.text(x0 + 28, ybot - eh + 20 + i * 19 * sc * 1.45, ln, color=T["text-2"], fontsize=px(19), va="top")
        eh += 16

    # --- chart panel ---
    ph = (ybot - eh) - y
    inner = panel(fig, [x0 / W, 1 - (y + ph) / H, aw / W, ph / H], pad=24)
    ax = fig.add_axes([inner[0] + 0.075, inner[1] + 0.035, inner[2] - 0.075 - 0.16, inner[3] - 0.09])
    style_axes(ax, "y"); ax.tick_params(labelsize=px(20))

    def col(k, cond=lambda r: True):
        xs, ys = [], []
        for dt, r in zip(d, ser):
            if r.get(k) is not None and cond(r):
                xs.append(dt); ys.append(r[k] * 100)
        return xs, ys
    tx_, ty = col("truth")  # full length, same span as the model line (user wish 3 Dec)
    bx, by = col("book"); mx, my = col("model")
    if tx_: ax.plot(tx_, ty, color=T["avg-against"], lw=px(4), ls=(0, (3, 2)), zorder=3)
    if bx: ax.plot(bx, by, color=T["bookmaker"], lw=px(5), zorder=4)
    ax.plot(mx, my, color=T["text"], lw=px(6), zorder=5)
    allv = my + by + ty; lo, hi = min(allv), max(allv); pv = max(4, (hi - lo) * 0.15)
    ax.set_ylim(max(0, lo - pv), min(100, hi + pv))
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.xaxis.set_major_locator(mdates.MonthLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.set_xlim(d[0], d[-1])
    ax.axvline(dx, color=T["text-2"], lw=px(2), ls=(0, (2, 2)), zorder=2)
    ax.text(dx, 1.0, " " + lab_dx, transform=ax.get_xaxis_transform(), color=T["text-2"], fontsize=px(18),
            va="bottom", ha="center")
    # end markers: the legend icons at each line end + value (model icon, B, P)
    ends = [(my[-1], pct(my[-1] / 100), T["text"], ic_model)]
    if by: ends.append((by[-1], pct(by[-1] / 100), T["bookmaker"], ic_book))
    if ty: ends.append((ty[-1], pct(ty[-1] / 100), T["avg-against"], ic_fair))
    ends.sort(key=lambda e: e[0]); y0, y1 = ax.get_ylim(); g = (y1 - y0) * 0.11
    for i in range(1, len(ends)):
        if ends[i][0] - ends[i-1][0] < g: ends[i] = (ends[i-1][0] + g, *ends[i][1:])
    isz = 40 * sc
    for yv, t, c, ic in ends:
        X0, Y0 = ax.transData.transform((mdates.date2num(d[-1]), yv))
        icon(fig, ic, X0 + 14 + isz / 2, H - Y0, isz, z=40)
        ax.annotate(t, (d[-1], yv), xytext=(px(14) + isz * 0.75 + 6, 0), textcoords="offset points", va="center", color=c,
                    fontsize=px(22), weight="bold", annotation_clip=False, family=DISPLAY)
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2], *(sys.argv[3:4] or ["x"]))
