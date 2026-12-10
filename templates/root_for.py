"""Root for (X format 1200x1500): who should a team support this matchday?
Top: the team's own match – chance now and after win / draw / loss (big boxes).
Below: the other matches that move the team's chance most, one row per match: crest of the side to root for,
"<team> win" / "Draw", the fixture, and the change in percentage points after home / draw / away
(best outcome highlighted). Match probabilities behind "now" from Pinnacle (margin removed); chances after each
result from news_sim.py-style simulation. Built 10 Dec 2026 (root_for, Celtic in the Europa League).

Spec (JSON):
{ "fmt": "x", "flag": "eu", "chip": "Europa League, matchday 6", "kicker": "..", "title": "..", "subtitle": "..",
  "date": "10 Dec 2026", "line": "Top 24",
  "own": {"home": "Omonia", "home_id": 3395, "away": "Celtic", "away_id": 2352, "team_side": "away",
          "now": 0.61, "win": 0.86, "draw": 0.56, "loss": 0.31},
  "rows": [{"home": "Levski Sofia", "away": "Lillestrøm", "pick": "away", "pick_id": 664,
            "d": {"home": -1.9, "draw": 1.7, "away": 3.2}}, ...] }
Usage: python3 root_for.py spec.json out.png
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, panel, px, rbox, icon, load_png, DISPLAY


def _asset(kind, key):
    if key is None:
        return None
    here = os.path.dirname(os.path.abspath(__file__))
    for d in (here, os.path.dirname(here)):
        p = os.path.join(d, kind, f"{key}.png")
        if os.path.exists(p):
            return load_png(p)
    return None


def pct(v):
    return "<1%" if v < 0.005 else (">99%" if 0.995 < v < 1 else f"{v*100:.0f}%")


def main(spec, out):
    s = json.load(open(spec))
    fig, (x0, y0, w, h), sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"],
                                    s.get("subtitle", ""), s.get("date", ""), False, flag=_asset("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100
    own_h = 0.40 * h
    # ---- own match panel
    r1 = panel(fig, [x0, y0 + h - own_h, w, own_h], pad=22)
    ax = fig.add_axes(r1); ax.axis("off")
    aw, ah = r1[2] * W, r1[3] * H
    ax.set_xlim(0, aw); ax.set_ylim(ah, 0)
    bb = ax.get_position()
    to_fig = lambda x, y: (bb.x0 * W + x * bb.width * W / aw, (1 - bb.y1) * H + y * bb.height * H / ah)
    o = s["own"]
    ax.text(0, 18, f"Own match · chance of {s.get('line', '').lower()}", color=T["text-3"], fontsize=px(19), va="center")
    # fixture line with crests
    yfx = 78
    isz = 58 * sc
    cx = 0
    for nm, tid in ((o["home"], o.get("home_id")), (o["away"], o.get("away_id"))):
        cr = _asset("logos", tid)
        if cr is not None:
            fx_, fy_ = to_fig(cx + isz / 2, yfx); icon(fig, cr, fx_, fy_, isz, z=30); cx += isz + 12
        t = ax.text(cx, yfx, nm, color=T["text"], fontsize=px(30), va="center", weight="bold", family=DISPLAY)
        cx += t.get_window_extent(fig.canvas.get_renderer()).width * aw / (bb.width * W) + 18
        if nm == o["home"]:
            ax.text(cx, yfx, "v", color=T["text-3"], fontsize=px(24), va="center"); cx += 34
    # boxes
    boxes = [("Now", o["now"]), ("Win", o["win"]), ("Draw", o["draw"]), ("Loss", o["loss"])]
    bw = (aw - 3 * 18) / 4; by = 130; bh = ah - by
    for i, (lab, v) in enumerate(boxes):
        bx = i * (bw + 18)
        rbox(ax, bx, by, bw, bh, T["card"] if i else T["fill"], 12)
        ax.text(bx + bw / 2, by + bh * 0.25, lab, color=T["text-3"], fontsize=px(21), ha="center", va="center")
        if i == 0:
            col = T["text"]
        else:
            d = v - o["now"]
            col = T["positive-text"] if d > 0.005 else (T["negative-text"] if d < -0.005 else T["text-2"])
        ax.text(bx + bw / 2, by + bh * 0.62, pct(v), color=col, fontsize=px(56), ha="center", va="center",
                weight="bold", family=DISPLAY)
    # ---- other matches
    r2 = panel(fig, [x0, y0, w, h - own_h - 0.012], pad=22)
    ax2 = fig.add_axes(r2); ax2.axis("off")
    aw2, ah2 = r2[2] * W, r2[3] * H
    ax2.set_xlim(0, aw2); ax2.set_ylim(ah2, 0)
    bb2 = ax2.get_position()
    to_fig2 = lambda x, y: (bb2.x0 * W + x * bb2.width * W / aw2, (1 - bb2.y1) * H + y * bb2.height * H / ah2)
    head = 44
    rows = s["rows"]; n = len(rows); rh = (ah2 - head) / n
    cols = [("Home", aw2 * 0.64), ("Draw", aw2 * 0.78), ("Away", aw2 * 0.92)]
    ax2.text(0, 18, s.get("rows_label", "Other results that help"), color=T["text-3"], fontsize=px(19), va="center")
    for lab, c_ in cols:
        ax2.text(c_, 18, lab, color=T["text-3"], fontsize=px(19), va="center", ha="center")
    cw = aw2 * 0.115
    for i, r in enumerate(rows):
        y = head + rh * (i + 0.5)
        if i:
            ax2.axhline(head + rh * i, color=T["hairline"], lw=1)
        cr = _asset("logos", r.get("pick_id"))
        nx = 0
        if cr is not None:
            isz = min(rh * 0.6, 50 * sc)
            fx_, fy_ = to_fig2(isz / 2, y); icon(fig, cr, fx_, fy_, isz, z=30); nx = isz + 16
        pick = r["pick"]
        lab = "Draw" if pick == "draw" else f"{r[pick]} win"
        ax2.text(nx, y - min(rh * 0.15, 16 * sc), lab, color=T["text"], fontsize=px(25), va="center", weight="semibold")
        ax2.text(nx, y + min(rh * 0.2, 21 * sc), f"{r['home']} v {r['away']}", color=T["text-3"], fontsize=px(18),
                 va="center")
        ch = min(rh * 0.58, 48 * sc)
        for key, (_, c_) in zip(("home", "draw", "away"), cols):
            v = int(round(r["d"][key] + (1e-9 if r["d"][key] >= 0 else -1e-9)))
            if key == pick:
                rbox(ax2, c_ - cw / 2, y - ch / 2, cw, ch, T["fill"], 8)
            col = T["positive-text"] if v > 0 else (T["negative-text"] if v < 0 else T["text-2"])
            ax2.text(c_, y, f"{v:+d}" if v else "0", color=col, fontsize=px(25), va="center",
                     ha="center", weight="bold" if key == pick else "semibold")
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
