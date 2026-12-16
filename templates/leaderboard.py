"""Leaderboard with thin bars, PropsData poster style (tall by default).
Usage: python3 leaderboard.py spec.json out.png
spec: {fmt?: "tall", chip, kicker, title, subtitle, date, value_label, mid_label?,
       mode: "share"|"diverging", value_fmt?: "{:.1f}%", unit?: "pp" (diverging changes in a chance -> "+18.7%"),
       flag?: "gb-eng", bar?: "bad" (red bars, e.g. relegation),
       rows: [{rank? (shown number, default position), name, team_id? (crest from logos/<id>.png) | flag? (flags/<code>.png), sub?, mid?, value, extra?}]}
share: value 0..1 drawn as bar of the full width, label as %.  diverging: +/- around 0 (green/red).
Changes in a chance (percentage points) ALWAYS with value_fmt "{:+.1f}%" so the right column shows e.g. "+18.7%" (user 9 Dec).
"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, panel, px, rbox, icon, load_png, DISPLAY


def _asset(kind, key):
    """flags/<code>.png or logos/<team_id>.png next to this file, or None."""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), kind, f"{key}.png")
    return load_png(p) if key is not None and os.path.exists(p) else None


def main(spec, out):
    s = json.load(open(spec))
    fig, (x0, y0, w, h), sc = frame(s.get("fmt", "tall"), s.get("chip", ""), s.get("kicker", ""), s["title"],
                                    s.get("subtitle", ""), s.get("date", ""), s.get("odds", False),
                                    flag=_asset("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100
    inner = panel(fig, [x0, y0, w, h], pad=24)
    ax = fig.add_axes(inner); ax.axis("off")
    aw, ah = inner[2] * W, inner[3] * H
    ax.set_xlim(0, aw); ax.set_ylim(ah, 0)
    rows = s["rows"]; n = len(rows)
    rh = (ah - 36) / n
    bx = aw * 0.52; bw = aw - bx - 110
    ax.text(0, 14, "#", color=T["text-3"], fontsize=px(18), va="center")
    ax.text(44, 14, s.get("name_label", "Club"), color=T["text-3"], fontsize=px(18), va="center")
    if s.get("mid_label"):
        ax.text(bx - 50, 14, s["mid_label"], color=T["text-3"], fontsize=px(18), va="center", ha="center")
    ax.text(aw, 14, s.get("value_label", ""), color=T["text-3"], fontsize=px(18), va="center", ha="right")
    mode = s.get("mode", "share")
    vmax = max(abs(r["value"]) for r in rows) if mode == "diverging" else 1
    fmt = s.get("value_fmt", "{:.1f}%" if mode == "share" else ("{:+.1f}%" if s.get("unit") == "pp" else "{:+.1f}"))
    for i, r in enumerate(rows):
        y = 36 + rh * (i + 0.5)
        if i:
            ax.axhline(36 + rh * i, color=T["hairline"], lw=1)
        ax.text(0, y, str(r.get("rank", i + 1)), color=T["text-3"], fontsize=px(20), va="center")
        nx = 44
        cr = _asset("logos", r.get("team_id")) if r.get("team_id") is not None else _asset("flags", r.get("flag"))
        if cr is not None:
            isz = min(rh * 0.6, 44 * sc)
            bb = ax.get_position(); cxp = bb.x0 * W + (44 + isz / 2) * bb.width * W / aw
            cyp = (1 - bb.y1) * H + y * bb.height * H / ah
            icon(fig, cr, cxp, cyp, isz, z=30); nx = 44 + isz + 14
        if r.get("sub"):
            ax.text(nx, y - min(rh * 0.14, 18 * sc), r["name"], color=T["text"], fontsize=px(26), va="center", weight="semibold")
            ax.text(nx, y + min(rh * 0.22, 26 * sc), r["sub"], color=T["text-3"], fontsize=px(17), va="center")
        else:
            ax.text(nx, y, r["name"], color=T["text"], fontsize=px(26), va="center", weight="semibold")
        if r.get("mid"):
            ax.text(bx - 50, y, r["mid"], color=T["text-2"], fontsize=px(20), va="center", ha="center")
        bh = min(14, rh * 0.3)
        v = r["value"]
        if mode == "share":
            rbox(ax, bx, y - bh / 2, bw, bh, T["fill"], 4)
            rbox(ax, bx, y - bh / 2, max(bw * v, 6), bh,
                 T["negative"] if s.get("bar") == "bad" else T["positive"], 4)
            label = r.get("label") or fmt.format(v * 100)
            col = T["text"]
        else:
            mid = bx + bw / 2
            ax.plot([mid, mid], [36 + rh * i + 4, 36 + rh * (i + 1) - 4], color=T["border-inner"], lw=1)
            ln = bw / 2 * abs(v) / vmax
            if v:
                rbox(ax, mid if v >= 0 else mid - ln, y - bh / 2, max(ln, 4), bh,
                     T["positive"] if v >= 0 else T["negative"], 4)
            label = fmt.format(v) if v else "0"
            col = (T["positive-text"] if v > 0 else T["negative-text"]) if v else T["text-2"]
        ax.text(aw, y, label, color=col, fontsize=px(26), va="center", ha="right", weight="bold", family=DISPLAY)
    fig.savefig(out, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
