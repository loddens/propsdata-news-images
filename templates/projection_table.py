"""Season projection table, PropsData poster style (tall 1200x1500).
Usage: python3 projection_table.py spec.json out.png
spec: {fmt?: "x", flag?: "gb-eng", start? (row number offset for part 2 of a split table), chip, kicker, title, subtitle, date, columns: [{label, from, to, kind: "good"|"bad"}],
       teams: [{team, team_id? (crest from logos/<id>.png), pts, pos: {"1": p, ...}, prev?: {"1": p, ...}, market?: {"Title": p}}]}
Column kinds: "good"/"bad" = probability cells (tint by size, empty under 0.1 %),
"change" = change in percentage points vs prev for positions from..to (green/red pill; "invert": true for bad outcomes like relegation, so a rise is red),
"market" = market's implied chance (no-vig) for the column label key in team["market"], grey cell.
"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from matplotlib.colors import to_rgb
from brand import T, frame, panel, px, rbox, icon, load_png, DISPLAY


def _asset(kind, key):
    """flags/<code>.png or logos/<team_id>.png next to this file, or None."""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), kind, f"{key}.png")
    return load_png(p) if key is not None and os.path.exists(p) else None


def mix(a, b, t):
    a, b = to_rgb(a), to_rgb(b)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def lab(p):
    return ">99.9" if p >= 0.9995 else f"{p*100:.1f}"


def main(spec, out):
    s = json.load(open(spec))
    fig, (x0, y0, w, h), sc = frame(s.get("fmt", "tall"), s.get("chip", ""), s.get("kicker", ""), s["title"],
                                    s.get("subtitle", ""), s.get("date", ""), s.get("odds", False),
                                    flag=_asset("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100
    inner = panel(fig, [x0, y0, w, h], pad=20)
    ax = fig.add_axes(inner); ax.axis("off")
    aw, ah = inner[2] * W, inner[3] * H
    ax.set_xlim(0, aw); ax.set_ylim(ah, 0)
    teams, cols = s["teams"], s["columns"]; n = len(teams)
    rh = (ah - 36) / n
    c0 = aw * 0.44; cw = (aw - c0) / len(cols)
    ax.text(0, 14, "#", color=T["text-3"], fontsize=px(18), va="center")
    ax.text(40, 14, "Club", color=T["text-3"], fontsize=px(18), va="center")
    ax.text(c0 - 40, 14, "Pts", color=T["text-3"], fontsize=px(18), va="center", ha="center")
    for j, c in enumerate(cols):
        ax.text(c0 + (j + 0.5) * cw, 14, c["label"], color=T["text-3"], fontsize=px(18), va="center", ha="center")
    for i, t in enumerate(teams):
        y = 36 + rh * (i + 0.5)
        if i:
            ax.axhline(36 + rh * i, color=T["hairline"], lw=1)
        ax.text(0, y, str(i + 1 + s.get("start", 0)), color=T["text-3"], fontsize=px(20), va="center")
        cr = _asset("logos", t.get("team_id"))
        nx = 40
        if cr is not None:
            isz = min(rh * 0.62, 40 * sc)
            bb = ax.get_position(); cxp = bb.x0 * W + (40 + isz / 2) * bb.width * W / aw
            cyp = (1 - bb.y1) * H + y * bb.height * H / ah
            icon(fig, cr, cxp, cyp, isz, z=30); nx = 40 + isz + 12
        ax.text(nx, y, t["team"], color=T["text-2"], fontsize=px(24), va="center")
        ax.text(c0 - 40, y, str(t["pts"]), color=T["text"], fontsize=px(24), va="center", ha="center", weight="bold",
                family=DISPLAY)
        for j, c in enumerate(cols):
            if c["kind"] == "change":
                if not t.get("prev"):
                    continue
                d = sum(t["pos"].get(str(k), 0) - t["prev"].get(str(k), 0) for k in range(c["from"], c["to"] + 1)) * 100
                if abs(d) < 0.05:
                    continue
                pos_ = (d > 0) != bool(c.get("invert"))
                ax.text(c0 + (j + 0.5) * cw, y, f"{'+' if d > 0 else '−'}{abs(d):.1f}%", ha="center", va="center",
                        fontsize=px(20), weight="semibold", color=T["positive-text"] if pos_ else T["negative-text"],
                        bbox=dict(boxstyle="round,pad=0.3", fc=T["positive-tint"] if pos_ else T["negative-tint"], ec="none"))
                continue
            if c["kind"] == "market":
                m = (t.get("market") or {}).get(c.get("key", c["label"]))
                if m is None:
                    continue
                rbox(ax, c0 + j * cw + 4, y - rh * 0.38, cw - 8, rh * 0.76, T["fill"], 6)
                ax.text(c0 + (j + 0.5) * cw, y, lab(m), color=T["text-2"], fontsize=px(21), va="center", ha="center")
                continue
            p = sum(t["pos"].get(str(k), 0) for k in range(c["from"], c["to"] + 1))
            if p < 0.001:
                continue
            base = T["positive"] if c["kind"] == "good" else T["negative"]
            inten = 0.15 + 0.85 * min(1, p) ** 0.75
            rbox(ax, c0 + j * cw + 4, y - rh * 0.38, cw - 8, rh * 0.76, mix(T["fill"], base, inten), 6)
            ax.text(c0 + (j + 0.5) * cw, y, lab(p), color="#ffffff" if inten > 0.55 else T["text"],
                    fontsize=px(21), va="center", ha="center", weight="semibold")
    fig.savefig(out, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
