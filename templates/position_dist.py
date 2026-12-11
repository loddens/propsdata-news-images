"""Team profile before a key match (X format 1200x1500): tonight's three outcomes + final points distribution
+ (optional) finishing-position distribution. Built on frame() in brand.py.

Spec (JSON):
{ "fmt": "x", "crest": 2977, "flag": "nl", "chip": "Eerste Divisie, matchday 19",
  "title": "Heracles: how many points?", "subtitle": "...", "date": "11 Dec 2026",
  "tiles_label": "Title chance after tonight (v Volendam)",
  "tiles": [{"label": "Win", "match_p": 0.786, "value": 0.966}, {"label": "Draw", ...}, {"label": "Loss", ...}],
  "now": 0.957,                                   # optional: chance before the match (shown in the tiles label row)
  "points_label": "Final points (our simulation)",
  "points": [{"pts": 80, "p": 0.016, "win": 0.19}, ...],   # p = share of simulations; win = chance that total reaches goal
  "goal_label": "Wins the title",                # bars green if win >= 0.5, otherwise grey
  "positions": [0.957, 0.042, ...], "cut": 1, "positions_label": "Final position" }   # optional
Usage: python3 position_dist.py spec.json out.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import frame, panel, px, T, rbox, load_png, DISPLAY  # noqa: E402


def _asset(kind, key):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", kind, f"{key}.png") if kind == "logos" else \
        os.path.join(os.path.dirname(os.path.abspath(__file__)), kind, f"{key}.png")
    return load_png(p) if key is not None and os.path.exists(p) else None


def pct(v):
    if v <= 0:
        return "0%"
    if v < 0.005:
        return "<1%"
    if 0.995 < v < 1:
        return ">99%"
    return f"{v*100:.0f}%"


def _axes(fig, rect):
    W, H = fig.get_size_inches() * 100
    inner = panel(fig, rect, pad=22)
    ax = fig.add_axes(inner); ax.axis("off")
    aw, ah = inner[2] * W, inner[3] * H
    ax.set_xlim(0, aw); ax.set_ylim(ah, 0)
    return ax, aw, ah


def main(spec, out):
    s = json.load(open(spec))
    crest = _asset("logos", s.get("crest"))
    fig, (x0, y0, w, h), sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"],
                                    s.get("subtitle", ""), s.get("date", ""), s.get("odds", False), crest=crest,
                                    flag=_asset("flags", s.get("flag")))
    has_pos = bool(s.get("positions"))
    gap = 0.016
    parts = [("tiles", 0.27), ("points", 0.48 if has_pos else 0.73)] + ([("positions", 0.25)] if has_pos else [])
    tot = sum(p for _, p in parts); avail = h - gap * (len(parts) - 1)
    top = y0 + h
    for kind, frac in parts:
        ph = avail * frac / tot
        ax, aw, ah = _axes(fig, [x0, top - ph, w, ph])
        top -= ph + gap
        if kind == "tiles":
            ax.text(0, 14, s.get("tiles_label", ""), color=T["text"], fontsize=px(25), weight="bold", va="center")
            if s.get("now") is not None:
                ax.text(aw, 14, f"Now {pct(s['now'])}", color=T["text-2"], fontsize=px(22), ha="right", va="center")
            tl = s["tiles"]; n = len(tl); g = 18; tw = (aw - g * (n - 1)) / n; ty = 44; th = ah - ty
            for i, t in enumerate(tl):
                tx = i * (tw + g)
                rbox(ax, tx, ty, tw, th, T["fill"], 12)
                ax.text(tx + 20, ty + 30, t["label"], color=T["text-2"], fontsize=px(22), weight="medium", va="center")
                if t.get("match_p") is not None:
                    ax.text(tx + tw - 20, ty + 30, f"{pct(t['match_p'])} likely", color=T["text-3"], fontsize=px(18),
                            ha="right", va="center")
                ax.text(tx + tw / 2, ty + th * 0.53, pct(t["value"]), color=T["text"], fontsize=px(54), weight="bold",
                        ha="center", va="center", family=DISPLAY)
                if s.get("now") is not None:
                    d = (t["value"] - s["now"]) * 100
                    if abs(d) >= 0.5:
                        ax.text(tx + tw / 2, ty + th - 20, f"{'▲' if d > 0 else '▼'}{abs(d):.0f}%", ha="center",
                                va="center", fontsize=px(19), weight="medium",
                                color=T["positive-text"] if d > 0 else T["negative-text"])
        elif kind == "points":
            ax.text(0, 14, s.get("points_label", "Final points"), color=T["text"], fontsize=px(25), weight="bold",
                    va="center")
            # legend
            lx = aw
            for col, lab in [(T["fill-strong"], "Not enough"), (T["positive"], s.get("goal_label", "Reaches goal"))]:
                t = ax.text(lx, 14, lab, color=T["text-2"], fontsize=px(18), ha="right", va="center")
                r = fig.canvas.get_renderer(); bb = t.get_window_extent(r)
                lx -= bb.width + 8
                rbox(ax, lx - 18, 5, 18, 18, col, 4)
                lx -= 40
            rows = s["points"]; n = len(rows); cw = aw / n; base = ah - 46; topy = 80; hh = base - topy
            mx = max(r["p"] for r in rows)
            mode = max(rows, key=lambda r: r["p"])["pts"]
            ax.plot([0, aw], [base, base], color=T["hairline"], lw=1)
            step = s.get("label_every", 5)
            for i, r in enumerate(rows):
                cx = cw * (i + 0.5); bw = cw * 0.72
                bh = max(hh * r["p"] / mx, 3)
                col = T["positive"] if r.get("win", 0) >= 0.5 else T["fill-strong"]
                rbox(ax, cx - bw / 2, base - bh, bw, bh, col, min(6, bw / 3))
                if r["pts"] == mode:
                    ax.text(cx, base - bh - 26, f"{r['pts']} pts · {pct(r['p'])}", color=T["text"], fontsize=px(20),
                            weight="bold", ha="center", va="center")
                if r["pts"] % step == 0:
                    ax.text(cx, base + 26, str(r["pts"]), color=T["text-2"], fontsize=px(19), ha="center", va="center")
        else:
            ax.text(0, 14, s.get("positions_label", "Final position"), color=T["text"], fontsize=px(25),
                    weight="bold", va="center")
            ps = s["positions"]; n = len(ps); cw = aw / n; base = ah - 40; topy = 62; hh = base - topy
            cut = s.get("cut")
            for i, v in enumerate(ps):
                cx = cw * (i + 0.5); bw = cw * 0.62
                rbox(ax, cx - bw / 2, topy, bw, hh, T["fill"], 6)
                if v > 0:
                    bh = max(hh * v, 3)
                    rbox(ax, cx - bw / 2, base - bh, bw, bh, T["positive"] if cut and i < cut else T["text-3"], 6)
                if v >= 0.03:
                    ax.text(cx, topy - 16, pct(v), color=T["text"], fontsize=px(17), ha="center", va="center")
                ax.text(cx, base + 22, str(i + 1), color=T["text-2"], fontsize=px(17), ha="center", va="center")
            if cut:
                xc = cw * cut
                ax.plot([xc, xc], [topy - 4, base + 4], color=T["text-2"], lw=2, ls=(0, (3, 2)))
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
