"""A team's (or player's) result per match against the bookmaker line for THAT match (the line moves match by match).
Use closing lines: in team_odds_history only rows with closing_odds; several lines -> the most even over/under pair.
Usage: python3 line_history.py spec.json out.png   (logos/<id>.png next to this file or in ../logos)
spec: {chip, title, subtitle, date, team_id, line_label: "Bet365 closing line", tiles: [{big, text, tone?: "good"}],
       matches: [{team_id, home, v, line}] oldest first, next?: {team_id, home, line}}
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
    s = json.load(open(spec)); ms = s["matches"]; nx = s.get("next")
    fig, rect, sc = frame("x", s.get("chip", ""), s.get("kicker", ""), s["title"], s.get("subtitle", ""),
                          s.get("date", ""), True, crest=crest(s["team_id"]))
    W, H = fig.get_size_inches() * 100
    bg = fig.axes[0]
    x0, y0, aw, ah = rect[0] * W, (1 - rect[1] - rect[3]) * H, rect[2] * W, rect[3] * H
    tl = s.get("tiles", []); gap = 14; th = 130 if tl else 0
    for i, t in enumerate(tl):
        cw = (aw - gap * (len(tl) - 1)) / len(tl); x = x0 + i * (cw + gap)
        rbox(bg, x, y0, cw, th, T["panel"], 14)
        bg.text(x + cw / 2, y0 + 52, t["big"], color=T["positive-text"] if t.get("tone") == "good" else (T["bookmaker"] if t.get("tone") == "line" else T["text"]),
                fontsize=px(42), weight="bold", family=DISPLAY, ha="center", va="center")
        bg.text(x + cw / 2, y0 + 104, t["text"], color=T["text-2"], fontsize=px(18), ha="center", va="center")
    top = y0 + th + (gap if tl else 0); bot = y0 + ah
    rbox(bg, x0, top, aw, bot - top, T["panel"], 16)
    ly = top + 34
    bg.plot([x0 + 26, x0 + 62], [ly, ly], color=T["bookmaker"], lw=5, solid_capstyle="round")
    t = bg.text(x0 + 74, ly, s["line_label"], color=T["text-2"], fontsize=px(18), va="center")
    lx = x0 + 74 + t.get_window_extent(fig.canvas.get_renderer()).width + 34
    for col, txt in ((T["positive"], "Over"), (T["negative"], "Under")):
        rbox(bg, lx, ly - 11, 22, 22, col, 5)
        t = bg.text(lx + 32, ly, txt, color=T["text-2"], fontsize=px(18), va="center")
        lx += 32 + t.get_window_extent(fig.canvas.get_renderer()).width + 30
    n = len(ms) + (1 if nx else 0); cx0 = x0 + 18; st = (aw - 36) / n; bw = st * .7
    c0, c1 = top + 110, bot - 100
    vm = max([m["v"] for m in ms] + [m["line"] for m in ms])
    Y = lambda v: c1 - v / vm * (c1 - c0)
    for i, m in enumerate(ms + ([nx] if nx else [])):
        cx = cx0 + st * (i + .5); last = nx and i == n - 1
        if last:
            rbox(bg, cx - st / 2, c0 - 46, st, bot - c0 + 34, T["fill"], 10)
            bg.text(cx, c0 - 26, "Next", color=T["text-2"], fontsize=px(17), ha="center", va="center")
        else:
            rbox(bg, cx - bw / 2, Y(m["v"]), bw, c1 - Y(m["v"]), T["positive"] if m["v"] > m["line"] else T["negative"], 6, zorder=3)
            up = max(m["v"], m["line"]) if abs(m["v"] - m["line"]) < vm * .06 else m["v"]
            bg.text(cx, Y(up) - 9, str(m["v"]), color=T["text"], fontsize=px(22), ha="center", va="bottom", weight="bold",
                    family=DISPLAY, zorder=7)
        bg.plot([cx - st * .44, cx + st * .44], [Y(m["line"])] * 2, color=T["bookmaker"], lw=5, zorder=6, solid_capstyle="round")
        bg.text(cx, (Y(m["line"]) if last else max(Y(m["line"]), Y(m["v"]))) + 9, f"{m['line']:g}", color=T["bookmaker"] if last else T["page"], fontsize=px(15), ha="center",
                va="top", weight="bold", zorder=8)
        icon(fig, crest(m["team_id"]), cx, c1 + 36, min(st * .74, 48))
        bg.text(cx, c1 + 76, "H" if m["home"] else "A", color=T["text-3"], fontsize=px(16), ha="center", va="center")
    fig.savefig(out, facecolor=T["page"]); print(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
