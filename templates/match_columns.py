"""Two counts per match, mirrored around a row of opponent crests (e.g. goals scored v red cards).
Usage: python3 match_columns.py spec.json out.png   (logos/<id>.png next to this file or in ../logos)
spec: {chip, kicker?, title, subtitle, date, team_id?, flag?, up_label, down_label, up_color?, down_color?,
       up_total?, down_total?  (default: sums), note?, solid?: true (one numbered bar per side, for large counts), mid? (crest row position, 0-1), matches: [{team_id, home: bool, up: n, down: n}]}  oldest first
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


def main(spec, out):
    s = json.load(open(spec)); ms = s["matches"]
    fl = os.path.join(HERE, "flags", f"{s.get('flag')}.png")
    fig, rect, sc = frame("x", s.get("chip", ""), s.get("kicker", ""), s["title"], s.get("subtitle", ""),
                          s.get("date", ""), s.get("odds", False), crest=crest(s.get("team_id")),
                          flag=load_png(fl) if os.path.exists(fl) else None)
    W, H = fig.get_size_inches() * 100
    inn = panel(fig, rect, 28)
    ax = fig.add_axes(inn); ax.axis("off")
    w, h = inn[2] * W, inn[3] * H
    ax.set_xlim(0, w); ax.set_ylim(h, 0)
    X0, Y0 = inn[0] * W, H - inn[1] * H - h
    uc, dc = s.get("up_color", T["positive"]), s.get("down_color", T["negative"])
    big = h * 0.2
    for x, key, col in ((0, "up", uc), (w / 2, "down", dc)):
        t = ax.text(x, big * .42, str(s.get(key + "_total", sum(m[key] for m in ms))), color=col, fontsize=px(100),
                    family=DISPLAY, weight="bold", va="center")
        bb = t.get_window_extent(fig.canvas.get_renderer())
        ax.text(x + bb.width + 20, big * .42, s[key + "_label"], color=T["text"], fontsize=px(30), va="center", weight="semibold")
    ax.axhline(big, color=T["hairline"], lw=1)
    n = len(ms); cw = w / n; mid = big + (h - big) * s.get("mid", 0.56)
    mu = max(m["up"] for m in ms); md = max(m["down"] for m in ms)
    cs = min(cw * .8, 60); tw, th = cw * .56, min(cw * 1.5, (mid - big - cs) / (mu + .6) - 8,
                            (h - mid - cs * .5 - 52 - (44 if s.get("note") else 0)) / max(md, 1) - 8)
    for i, m in enumerate(ms):
        cx = cw * (i + .5)
        if i % 2 == 0:
            rbox(ax, cw * i, big + 14, cw, h - big - 14 - (44 if s.get("note") else 0), T["card"], 8)
        c = crest(m["team_id"])
        if c is None:
            raise SystemExit(f"crest missing: {m['team_id']}")
        icon(fig, c, X0 + cx, Y0 + mid, cs)
        ax.text(cx, mid + cs * .5 + 18, "H" if m["home"] else "A", color=T["text-3"], fontsize=px(17), ha="center", va="center")
        if s.get("solid"):      # large counts: one bar per side with the number on it
            u, d = m["up"] * (th + 8), m["down"] * (th + 8)
            if m["up"]:
                rbox(ax, cx - tw / 2, mid - cs * .5 - 14 - u, tw, u, uc, 6)
            if m["down"]:
                rbox(ax, cx - tw / 2, mid + cs * .5 + 42, tw, d, dc, 6)
            for v, yy in ((m["up"], mid - cs * .5 - 14 - u + 22), (m["down"], mid + cs * .5 + 42 + d - 22)):
                ax.text(cx, yy, str(v) if v else "", color="#ffffff", fontsize=px(22), ha="center", va="center", weight="bold", family=DISPLAY)
            continue
        for k in range(m["up"]):
            rbox(ax, cx - tw / 2, mid - cs * .5 - 14 - (k + 1) * (th + 8), tw, th, uc, 6)
        for k in range(m["down"]):
            rbox(ax, cx - tw / 2, mid + cs * .5 + 42 + k * (th + 8), tw, th, dc, 6)
    if s.get("note"):
        ax.text(w / 2, h - 16, s["note"], color=T["text-3"], fontsize=px(19), ha="center", va="center")
    fig.savefig(out, facecolor=T["page"]); print(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
