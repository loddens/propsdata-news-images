"""Full 36-team (or any long) projection in ONE image: two columns side by side, PropsData poster style (x 1200x1500).
Usage: python3 projection_2col.py spec.json out.png
spec: {fmt?: "x", flag?, chip, kicker, title, subtitle, date, cut_after?: [8, 24] (row numbers after which a
       divider line is drawn, e.g. top 8 / top 24), columns: [{label, from, to, kind: "good"|"bad"}],
       teams: [{team (short name), team_id? (crest logos/<id>.png), pts, pos: {"1": p, ...}, prev?: {key: p}}]}
Delta column (change since before the round): {label: "±", delta: true, from, to, w?: 54} -> shows the change in
percentage points between sum(pos[from..to]) and team.prev["<from>-<to>"] (green up / red down, "·" under 0.5).
Rows are split evenly: first half in the left column, second half in the right.
"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from matplotlib.colors import to_rgb
from brand import T, frame, panel, px, rbox, icon, load_png, DISPLAY


def _asset(kind, key):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", kind, f"{key}.png")
    if not os.path.exists(p):
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), kind, f"{key}.png")
    return load_png(p) if key is not None and os.path.exists(p) else None


def mix(a, b, t):
    a, b = to_rgb(a), to_rgb(b)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def lab(p):
    if p >= 0.9995:
        return ">99.9"
    if p < 0.0005:
        return "<0.1"
    return f"{p*100:.1f}" if p < 0.995 else f"{p*100:.1f}"


def draw_col(fig, rect, teams, cols, start, cuts, sc):
    W, H = fig.get_size_inches() * 100
    inner = panel(fig, rect, pad=14)
    ax = fig.add_axes(inner); ax.axis("off")
    aw, ah = inner[2] * W, inner[3] * H
    ax.set_xlim(0, aw); ax.set_ylim(ah, 0)
    n = len(teams)
    hdr = 30
    rh = (ah - hdr) / n
    cw = 84
    wid = [c.get("w", 54 if c.get("delta") else cw) for c in cols]
    xs = [aw - sum(wid[j:]) for j in range(len(cols))]
    c0 = xs[0] if cols else aw
    ptsx = c0 - 24
    ax.text(0, hdr / 2, "#", color=T["text-3"], fontsize=px(15), va="center")
    ax.text(ptsx, hdr / 2, "Pts", color=T["text-3"], fontsize=px(15), va="center", ha="center")
    for j, c in enumerate(cols):
        ax.text(xs[j] + wid[j] / 2, hdr / 2, c["label"], color=T["text-3"], fontsize=px(15), va="center", ha="center")
    bb = ax.get_position()
    for i, t in enumerate(teams):
        y = hdr + rh * (i + 0.5)
        rank = i + 1 + start
        if i and (rank - 1) in cuts:
            ax.plot([0, aw], [hdr + rh * i] * 2, color=T["text-3"], lw=1.6, ls=(0, (4, 3)))
        elif i:
            ax.axhline(hdr + rh * i, color=T["hairline"], lw=0.8)
        ax.text(0, y, str(rank), color=T["text-3"], fontsize=px(16), va="center")
        cr = _asset("logos", t.get("team_id"))
        nx = 34
        isz = min(rh * 0.7, 30 * sc)
        if cr is not None:
            cxp = bb.x0 * W + (34 + isz / 2) * bb.width * W / aw
            cyp = (1 - bb.y1) * H + y * bb.height * H / ah
            icon(fig, cr, cxp, cyp, isz, z=30)
            nx = 34 + isz + 8
        ax.text(nx, y, t["team"], color=T["text-2"], fontsize=px(16.5), va="center")
        ax.text(ptsx, y, str(t["pts"]), color=T["text"], fontsize=px(17), va="center", ha="center", weight="bold",
                family=DISPLAY)
        for j, c in enumerate(cols):
            p = sum(t["pos"].get(str(k), 0) for k in range(c["from"], c["to"] + 1))
            cx = xs[j] + wid[j] / 2
            if c.get("delta"):
                pr = (t.get("prev") or {}).get(f'{c["from"]}-{c["to"]}')
                if pr is None:
                    continue
                d = round((p - pr) * 100)
                if d == 0:
                    ax.text(cx, y, "·", color=T["text-3"], fontsize=px(15), va="center", ha="center")
                else:
                    col = T.get("positive-text", "#3ecf6e") if d > 0 else T.get("negative-text", "#f26363")
                    ax.text(cx, y, f"{'▲' if d > 0 else '▼'}{abs(d)}", color=col, fontsize=px(14),
                            va="center", ha="center", weight="semibold")
                continue
            if p < 0.0005:
                ax.text(cx, y, "–", color=T["text-3"], fontsize=px(15), va="center", ha="center")
                continue
            base = T["positive"] if c["kind"] == "good" else T["negative"]
            inten = 0.15 + 0.85 * min(1, p) ** 0.75
            rbox(ax, xs[j] + 3, y - rh * 0.4, wid[j] - 6, rh * 0.8, mix(T["fill"], base, inten), 5)
            ax.text(cx, y, lab(p), color="#ffffff" if inten > 0.55 else T["text"],
                    fontsize=px(15.5), va="center", ha="center", weight="semibold")


def main(spec, out):
    s = json.load(open(spec))
    fig, (x0, y0, w, h), sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"],
                                    s.get("subtitle", ""), s.get("date", ""), s.get("odds", False),
                                    flag=_asset("flags", s.get("flag")), legend=s.get("legend"))
    teams = s["teams"]; half = (len(teams) + 1) // 2
    gap = 16 / (fig.get_size_inches()[0] * 100)
    cw = (w - gap) / 2
    cuts = set(s.get("cut_after", []))
    draw_col(fig, [x0, y0, cw, h], teams[:half], s["columns"], 0, cuts, sc)
    draw_col(fig, [x0 + cw + gap, y0, cw, h], teams[half:], s["columns"], half, cuts, sc)
    fig.savefig(out, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
