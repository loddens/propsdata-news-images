"""Race timeline (X format, 1200x1500): every team's chance over the season according to our model.
Smooth lines, team crest + % at the end of each line, faint lines for the rest, and a compact
"table now" row under the chart (position, crest, points). League flag left of the title.
Minimal text: the title says what you see; the story goes in the tweet.
Data: club-model v_outright_backtest_series (model_prob per snap_date) via race_timeline.sql, table from
outright_sweep_table; crests from news_team_logos, flags from news_flags.
Premier League: the backtest series follows the sweep (assumed City sanction) - say so in the tweet.

Spec (JSON):
{ "chip": "Serie A", "title": "Top 4 chances", "date": "2 Dec 2026", "flag": "flags/it.png",
  "teams": [{"name": "Inter", "crest": "logos/2697.png", "points": [["2026-08-24", 0.887], ...],
             "main": true, "end_label": "100%"}, ...],  # end_label optional (decided races); main = coloured line with crest; others faint
  "table": [{"pos": 1, "name": "Lazio", "crest": "logos/2699.png", "pts": 35}, ...],   # optional, max 6
  "pct_axis": true,
  "unit": "pts" }   # optional: cumulative points instead of %; teams/table rows without crest show "short" (name)
Usage: python race_timeline.py spec.json out.png [fmt=x]
"""
import json, sys
from datetime import date
import numpy as np
import matplotlib.dates as mdates
from scipy.interpolate import PchipInterpolator
from brand import T, frame, panel, style_axes, px, icon, load_png, rbox, DISPLAY

PALETTE = [T["text"], T["avg-against"], T["projected"], "#3fb8c9", T["positive-text"], "#e98a5b", "#c46fae"]


def smooth(xs, ys, n=240):
    x = np.array([mdates.date2num(v) for v in xs]); y = np.array(ys)
    x, idx = np.unique(x, return_index=True); y = y[idx]
    if len(x) < 3:
        return x, y
    xx = np.linspace(x[0], x[-1], n)
    return xx, np.clip(PchipInterpolator(x, y)(xx), 0, max(100, y.max()))


def render(s, out, fmt="x"):
    flag = load_png(s["flag"]) if s.get("flag") else None
    fig, area, sc = frame(fmt, s.get("chip", ""), s.get("kicker", ""), s["title"], s.get("subtitle", ""),
                          s.get("date", ""), odds=False, flag=flag)
    W, H = fig.get_size_inches() * 100
    bg = fig.axes[0]
    x0, ytop, aw, ah = area[0] * W, (1 - area[1] - area[3]) * H, area[2] * W, area[3] * H
    ybot = ytop + ah

    # --- table now (bottom row) ---
    tab = (s.get("table") or [])[:6]
    if tab:
        th = 78 * sc
        ty = ybot - th
        gap = 10; cw = (aw - gap * (len(tab) - 1)) / len(tab)
        for i, r in enumerate(tab):
            cx = x0 + i * (cw + gap)
            rbox(bg, cx, ty, cw, th, T["panel"], 14)
            bg.text(cx + 16, ty + th / 2, str(r["pos"]), color=T["text-3"], fontsize=px(18), va="center",
                    weight="medium")
            if r.get("crest"):
                icon(fig, load_png(r["crest"]), cx + 44 + 18 * sc, ty + th / 2, 36 * sc)
            else:
                bg.text(cx + 44, ty + th / 2, r.get("short", r["name"][:3].upper()), color=T["text-2"],
                        fontsize=px(17), va="center", weight="bold")
            bg.text(cx + cw - 16, ty + th / 2, f"{r['pts']}", color=T["text"], fontsize=px(24), va="center",
                    ha="right", weight="bold", family=DISPLAY)
        ybot = ty - 14

    # --- chart ---
    inner = panel(fig, [x0 / W, 1 - ybot / H, aw / W, (ybot - ytop) / H], pad=24)
    ax = fig.add_axes([inner[0] + 0.07, inner[1] + 0.03, inner[2] - 0.07 - 0.14, inner[3] - 0.04])
    style_axes(ax, "y"); ax.tick_params(labelsize=px(20))
    pts = s.get("unit") == "pts"
    teams = s["teams"]; mains = [t for t in teams if t.get("main")][:len(PALETTE)]
    allx, ends = [], []
    for t in teams:
        xs = [date.fromisoformat(p[0]) for p in t["points"]]; ys = [p[1] * (1 if pts else 100) for p in t["points"]]
        allx += xs
        sx, sy = smooth(xs, ys)
        if t in mains:
            c = PALETTE[mains.index(t)]
            ax.plot(sx, sy, color=c, lw=px(6), zorder=5, solid_capstyle="round")
            ends.append([ys[-1], t, c])
        else:
            ax.plot(sx, sy, color=T["text-3"], lw=px(2.5), alpha=0.45, zorder=3)
    if pts:
        top = max(e[0] for e in ends) if ends else 10
        step = 10 if top > 30 else 5
        ax.set_ylim(0, (int(top / step) + 1) * step)
        ax.set_yticks(list(range(0, (int(top / step) + 1) * step + 1, step)))
        ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}")
    else:
        ax.set_ylim(0, 100 if s.get("pct_axis", True) else None)
        ax.set_yticks([0, 25, 50, 75, 100]); ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.xaxis.set_major_locator(mdates.MonthLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.set_xlim(min(allx), max(allx))

    # crest + % at the end of each main line, pushed apart so they never overlap
    y0, y1 = ax.get_ylim(); g = (y1 - y0) * 0.065
    ends.sort(key=lambda e: e[0]); pos = [e[0] for e in ends]
    for _ in range(80):
        for i in range(1, len(pos)):
            if pos[i] - pos[i - 1] < g:
                m = (pos[i] + pos[i - 1]) / 2; pos[i - 1] = m - g / 2; pos[i] = m + g / 2
        pos = [min(max(y0 + g / 2, p), y1 - g / 2) for p in pos]
    fig.canvas.draw()
    xe = mdates.date2num(max(allx))
    for (yv, t, c), p in zip(ends, pos):
        xd, yd = ax.transData.transform((xe, p)); cx, cy = xd, H - yd
        isz = 40 * sc
        if t.get("crest"):
            icon(fig, load_png(t["crest"]), cx + 12 + isz / 2, cy, isz, z=30)
        if pts:
            lbl = f"{yv:.0f}" + ("" if t.get("crest") else f"  {t.get('short', t['name'])}")
        else:
            lbl = f"{yv:.0f}%" if 1 <= yv <= 99 else ("<1%" if yv < 1 else ">99%")
            if t.get("end_label"):
                lbl = t["end_label"]   # e.g. "100%" or "Champions" once a race is decided
            if not t.get("crest"):
                lbl += f"  {t.get('short', t['name'])}"
        fig.text((cx + (20 + isz if t.get("crest") else 14)) / W, 1 - cy / H, lbl, color=c, fontsize=px(20), weight="bold", va="center",
                 family=DISPLAY)
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2], *(sys.argv[3:4] or ["x"]))
