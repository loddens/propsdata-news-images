"""Data Center card, X format (1200x1500) – player or team. PropsData News style, with the same building blocks
as Data Center on propsdata.io (no fair odds / Model λ / EV):
  odds row     line, best over/under odds with bookmaker, average, games
  hit rates    L10 / L15 / L20 over and under the line
  opponent     what the opponent concedes (avg, home, away, rank) + league average
  usage / H2H  top shooters' share (team mode) or share of team (player mode) + last head-to-heads
  ladder       other lines: L20 hit rate and best over/under odds per line
  chart        one bar per match (oldest left) with opponent crest, average (dotted), avg against (blue: what that
               opponent concedes on average) and the bookmaker line (amber)
Every block is optional: leave the key out and the block disappears. Pick only the blocks that carry the story
(default: odds row, hit rates, opponent, chart). windows: hit-rate windows, e.g. [10, 20].
side: "over" or "under" (optional) – only that side's odds and hit rates, for a cleaner card.
callout: {big, text, sub, tone: "bad"} – one number that tells the story, e.g. a missing player's share of team shots.

Spec (JSON) – see dc_x_example.json in news_code:
{ fmt, flag, chip, title, crest, date, stat_label, line,
  next: {home, away, home_id, away_id},
  over: {odds, book}, under: {odds, book},
  opp: {name, id, avg, home, away, rank, n, label}, league: {name, avg, home, away, label},
  usage: [{name, share}], usage_label, h2h: [13, 14, ...] (newest first),
  ladder: [{line, hit, over, over_book, under, under_book}],
  moving_avg: N (optional) – rolling average over the last N matches drawn as a white line, as in Data Center,
  games: [{opp_id, home, v, avg_against, sub, highlight}] newest first (highlight: amber bar, e.g. the record),  season_break: index (in newest-first list) of the
  first game of the current season }
Usage: python dc_x.py spec.json out.png
"""
import json, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, px, rbox, icon, load_png, DISPLAY


def _asset(kind, key):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), kind, f"{key}.png")
    return load_png(p) if key is not None and os.path.exists(p) else None


def num(v):
    return f"{v:.1f}" if abs(v - round(v)) > 1e-9 else f"{int(round(v))}"


def render(s, out):
    fig, area, sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"], s.get("subtitle", ""),
                          s.get("date", ""), odds=bool(s.get("over") or s.get("under") or s.get("ladder")),
                          crest=_asset("logos", s.get("crest")), flag=_asset("flags", s.get("flag")))
    W, H = fig.get_size_inches() * 100
    bg = fig.axes[0]
    x0, ytop, aw, ah = area[0] * W, (1 - area[1] - area[3]) * H, area[2] * W, area[3] * H
    k = sc / 1.3
    gap = 12
    games = [g for g in s["games"] if g.get("v") is not None]
    vals = [g["v"] for g in games]
    line = s.get("line")
    y = ytop

    def label(tx, ty, t):
        bg.text(tx, ty, t, color=T["text-3"], fontsize=px(16), va="top")

    # ---------- row 1: next match + line/odds + average ----------
    rh = 112 * k
    cells = []
    if s.get("next"):
        cells.append(("next", 1.35))
    if line is not None:
        cells.append(("line", 0.8))
    side = s.get("side")  # "over" / "under": show only that side (odds + hit rates) for a cleaner card
    if s.get("over") and side != "under": cells.append(("over", 1.0))
    if s.get("under") and side != "over": cells.append(("under", 1.0))
    cells.append(("avg", 0.8))
    tot = sum(w for _, w in cells)
    unit = (aw - gap * (len(cells) - 1)) / tot
    cx = x0
    for kind, wgt in cells:
        cw = unit * wgt
        if kind == "next":
            n = s["next"]
            rbox(bg, cx, y, cw, rh, T["panel"], 14)
            isz = rh * 0.46
            for j, key in enumerate(("home_id", "away_id")):
                cr = _asset("logos", n.get(key))
                if cr is not None:
                    icon(fig, cr, cx + cw * (0.25 if j == 0 else 0.75), y + rh * 0.42, isz, z=30)
            bg.text(cx + cw / 2, y + rh * 0.42, "v", color=T["text-3"], fontsize=px(20), ha="center", va="center")
            bg.text(cx + cw / 2, y + rh * 0.84, "Next match", color=T["text-3"], fontsize=px(15), ha="center", va="center")
        elif kind == "line":
            rbox(bg, cx, y, cw, rh, T["bookmaker"], 14)
            bg.text(cx + cw / 2, y + rh * 0.42, num(line), color=T["on-bookmaker"], fontsize=px(40), weight="bold",
                    ha="center", va="center", family=DISPLAY)
            bg.text(cx + cw / 2, y + rh * 0.8, f"{s.get('stat_label', '')} line", color=T["on-bookmaker"],
                    fontsize=px(15), ha="center", va="center")
        elif kind in ("over", "under"):
            o = s[kind]
            rbox(bg, cx, y, cw, rh, T["panel"], 14)
            bg.text(cx + cw / 2, y + rh * 0.42, f"{o['odds']:.2f}", color=T["bookmaker"], fontsize=px(40),
                    weight="bold", ha="center", va="center", family=DISPLAY)
            bg.text(cx + cw / 2, y + rh * 0.8, f"{'Over' if kind == 'over' else 'Under'} · {o.get('book', '')}",
                    color=T["text-3"], fontsize=px(15), ha="center", va="center")
        else:
            rbox(bg, cx, y, cw, rh, T["panel"], 14)
            avg = sum(vals) / len(vals) if vals else 0
            bg.text(cx + cw / 2, y + rh * 0.42, f"{avg:.1f}", color=T["text"], fontsize=px(40), weight="bold",
                    ha="center", va="center", family=DISPLAY)
            bg.text(cx + cw / 2, y + rh * 0.8, f"Avg · {len(vals)} games", color=T["text-3"], fontsize=px(15),
                    ha="center", va="center")
        cx += cw + gap
    y += rh + gap

    # ---------- row 2: hit rates over / under ----------
    if line is not None:
        wr = s.get("windows", (10, 15, 20))
        if wr and isinstance(wr[0], dict):  # precomputed windows: [{"hit": 0.25, "label": "Starts"}]
            pairs = [(w["hit"], w.get("label", "")) for w in wr]
        else:
            wins = [n for n in wr if len(vals) >= n] or [len(vals)]
            pairs = [(sum(1 for x in vals[:n] if x > line) / len(vals[:n]), f"L{n}") for n in wins]
        hh = 78 * k
        per = 1 if side in ("over", "under") else 2
        cols = len(pairs) * per
        cw = (aw - gap * (cols - 1)) / cols
        for j, (o, wl) in enumerate(pairs):
            opts = ((o, f"{wl} over"), (1 - o, f"{wl} under"))
            if side == "over": opts = opts[:1]
            elif side == "under": opts = opts[1:]
            for m, (p, lab) in enumerate(opts):
                tx = x0 + (j * per + m) * (cw + gap)
                good = p >= 0.6
                rbox(bg, tx, y, cw, hh, T["positive-tint"] if good else T["panel"], 12)
                bg.text(tx + cw / 2, y + hh * 0.42, f"{p * 100:.0f}%",
                        color=T["positive-text"] if good else (T["negative-text"] if p <= 0.35 else T["text"]),
                        fontsize=px(30), weight="bold", ha="center", va="center", family=DISPLAY)
                bg.text(tx + cw / 2, y + hh * 0.8, lab, color=T["text-3"], fontsize=px(14), ha="center", va="center")
        y += hh + gap

    # ---------- optional callout: the story in one number (e.g. missing player) ----------
    if s.get("callout"):
        c = s["callout"]; ch = 112 * k
        if isinstance(c, str):  # plain sentence: pull the first number (e.g. "28%") out as the big figure
            import re as _re
            mm = _re.search(r"\d+(?:[.,]\d+)?%?", c)
            c = {"big": mm.group(0) if mm else "!", "text": c, "tone": "bad"}
            c["text"] = c["text"] if len(c["text"]) < 58 else c["text"][:56] + "…"
        rbox(bg, x0, y, aw, ch, T["negative-tint"] if c.get("tone") == "bad" else T["panel"], 14)
        bg.text(x0 + 28, y + ch / 2, c["big"], color=T["negative-text"] if c.get("tone") == "bad" else T["text"],
                fontsize=px(48), weight="bold", va="center", family=DISPLAY)
        bg.text(x0 + 28 + len(c["big"]) * 40 * k + 50, y + ch * 0.38, c["text"], color=T["text"], fontsize=px(22),
                weight="semibold", va="center")
        if c.get("sub"):
            bg.text(x0 + 28 + len(c["big"]) * 40 * k + 50, y + ch * 0.7, c["sub"], color=T["text-3"], fontsize=px(16),
                    va="center")
        y += ch + gap

    # ---------- row 3: opponent + league ----------
    if s.get("opp") or s.get("league"):
        ph = 120 * k
        blocks = [b for b in ("opp", "league") if s.get(b)]
        bw_ = (aw - gap * (len(blocks) - 1)) / len(blocks)
        for j, b in enumerate(blocks):
            d = s[b]; tx = x0 + j * (bw_ + gap)
            rbox(bg, tx, y, bw_, ph, T["panel"], 14)
            ix = tx + 20
            if b == "opp":
                cr = _asset("logos", d.get("id"))
                if cr is not None:
                    icon(fig, cr, ix + 22 * k, y + 30 * k, 36 * k, z=30); ix += 50 * k
            label(ix, y + 14 * k, d.get("label") or (f"{d.get('name', '')} concede" if b == "opp" else f"{d.get('name', 'League')} average"))
            items = [("Avg", d["avg"]), ("Home", d.get("home")), ("Away", d.get("away"))]
            if b == "opp" and d.get("rank"):
                items.append(("Rank", f"{d['rank']}/{d.get('n', 20)}"))
            iw = (bw_ - 40) / len(items)
            for m, (lab, v) in enumerate(items):
                if v is None: continue
                vx = tx + 20 + m * iw
                bg.text(vx, y + ph * 0.6, v if isinstance(v, str) else f"{v:.1f}", color=T["text"], fontsize=px(28),
                        weight="bold", va="center", family=DISPLAY)
                bg.text(vx, y + ph * 0.86, lab, color=T["text-3"], fontsize=px(14), va="center")
        y += ph + gap

    # ---------- row 4: usage + h2h ----------
    if s.get("usage") or s.get("h2h"):
        ph = 118 * k
        blocks = [b for b in ("usage", "h2h") if s.get(b)]
        wts = {"usage": 1.25, "h2h": 0.75}
        tw_ = sum(wts[b] for b in blocks); unit = (aw - gap * (len(blocks) - 1)) / tw_
        tx = x0
        for b in blocks:
            bw_ = unit * wts[b]
            rbox(bg, tx, y, bw_, ph, T["panel"], 14)
            if b == "usage":
                label(tx + 20, y + 14 * k, s.get("usage_label", "Share of team shots"))
                us = s["usage"][:3]; iw = (bw_ - 40) / max(1, len(us))
                for m, u in enumerate(us):
                    vx = tx + 20 + m * iw
                    bg.text(vx, y + ph * 0.58, f"{u['share'] * 100:.0f}%", color=T["text"], fontsize=px(28),
                            weight="bold", va="center", family=DISPLAY)
                    bg.text(vx, y + ph * 0.85, u["name"], color=T["text-3"], fontsize=px(14), va="center")
            else:
                label(tx + 20, y + 14 * k, s.get("h2h_label", "Head to head (latest first)"))
                hv = s["h2h"][:5]; iw = (bw_ - 40) / max(1, len(hv))
                for m, v in enumerate(hv):
                    over = line is not None and v > line
                    bg.text(tx + 20 + m * iw, y + ph * 0.62, num(v),
                            color=(T["positive-text"] if over else T["negative-text"]) if line is not None else T["text"],
                            fontsize=px(28), weight="bold", va="center", family=DISPLAY)
            tx += bw_ + gap
        y += ph + gap

    # ---------- row 5: odds ladder ----------
    if s.get("ladder"):
        ld = s["ladder"]; lh = 96 * k
        cw = (aw - gap * (len(ld) - 1)) / len(ld)
        for j, r in enumerate(ld):
            tx = x0 + j * (cw + gap)
            main = line is not None and abs(r["line"] - line) < 1e-9
            rbox(bg, tx, y, cw, lh, T["panel"], 12)
            if main:
                rbox(bg, tx, y, cw, 5, T["bookmaker"], 2)
            bg.text(tx + 14, y + lh * 0.24, f"O {num(r['line'])}", color=T["text-2"], fontsize=px(15), va="center",
                    weight="semibold")
            if r.get("hit") is not None:
                bg.text(tx + cw - 14, y + lh * 0.24, f"{r['hit'] * 100:.0f}%", color=T["text-3"], fontsize=px(15),
                        va="center", ha="right")
            bg.text(tx + 14, y + lh * 0.62, f"{r['over']:.2f}" if r.get("over") else "–", color=T["bookmaker"],
                    fontsize=px(26), weight="bold", va="center", family=DISPLAY)
            bg.text(tx + 14, y + lh * 0.87, r.get("over_book", ""), color=T["text-3"], fontsize=px(13), va="center")
        y += lh + gap

    # ---------- chart ----------
    ybot = ytop + ah
    rbox(bg, x0, y, aw, ybot - y, T["panel"], 16)
    # legend
    lx = x0 + 24; ly = y + 22 * k
    ma = s.get("moving_avg")
    for txt, col, style in (("Average", T["text-2"], (0, (1, 2))), (f"Moving avg ({ma})" if ma else "", T["text"], "-"),
                            ("Avg against", T["avg-against"], "-"), ("Bookmaker line", T["bookmaker"], "-")):
        if not txt: continue
        if txt == "Avg against" and not any(g.get("avg_against") for g in games): continue
        if txt == "Bookmaker line" and line is None: continue
        bg.plot([lx, lx + 26], [ly, ly], color=col, lw=px(3), ls=style)
        bg.text(lx + 34, ly, txt, color=T["text-3"], fontsize=px(14), va="center")
        lx += 34 + len(txt) * 8.5 * k + 30
    g = list(reversed(games)); n = len(g)
    padl, padr, padt, padb = 50 * k, 18, 56 * k, 78 * k
    cx0, cx1 = x0 + padl, x0 + aw - padr
    cy0, cy1 = y + padt, ybot - padb
    allv = vals + [x.get("avg_against") or 0 for x in g] + [line or 0, 1]
    vmax = max(allv) * 1.12
    Y = lambda v: cy1 - v / vmax * (cy1 - cy0)
    step = (cx1 - cx0) / n; bw = step * 0.66
    st = 1 if vmax <= 6 else 2 if vmax <= 12 else 5 if vmax <= 30 else 10
    for t in range(0, int(math.floor(vmax)) + 1, st):
        bg.plot([cx0, cx1], [Y(t), Y(t)], color=T["hairline"], lw=1, zorder=2)
        bg.text(cx0 - 10, Y(t), str(t), color=T["text-3"], fontsize=px(13), ha="right", va="center")
    xs = []
    for i, gm in enumerate(g):
        bx = cx0 + i * step + (step - bw) / 2; xs.append(bx + bw / 2)
        v = gm["v"]
        c = (T["positive"] if v > line else T["negative"]) if line is not None else T["text-2"]
        if gm.get("sub"): c = T["fill-strong"]
        if gm.get("highlight"): c = T["bookmaker"]  # the record / match the story is about
        top = Y(v)
        rbox(bg, bx, min(top, cy1 - 4), bw, max(4, cy1 - top), c, 5, zorder=3)
        bg.text(bx + bw / 2, top - 6, num(v), color=T["text"], fontsize=px(14 if n > 12 else 18), weight="bold",
                ha="center", va="bottom", family=DISPLAY, zorder=7)
        cr = _asset("logos", gm.get("opp_id")); isz = min(bw * 0.95, 40 * k)
        if cr is not None:
            icon(fig, cr, bx + bw / 2, cy1 + 10 + isz / 2, isz, z=30)
        bg.text(bx + bw / 2, cy1 + 18 + isz + 8, "H" if gm.get("home") else "A", color=T["text-3"], fontsize=px(12),
                ha="center", va="center")
    sb = s.get("season_break")
    if sb is not None and 0 < sb < n:
        xb = cx0 + (n - sb) * step
        bg.plot([xb, xb], [cy0 - 6, cy1], color=T["text-3"], lw=1, ls=(0, (2, 3)), zorder=2)
        bg.text(xb + 6, cy0 + 4, "This season", color=T["text-3"], fontsize=px(13), va="top")
    aa = [(xs[i], gm["avg_against"]) for i, gm in enumerate(g) if gm.get("avg_against") is not None]
    if len(aa) > 1:
        bg.plot([a for a, _ in aa], [Y(b) for _, b in aa], color=T["avg-against"], lw=px(3), zorder=6)
        bg.scatter([a for a, _ in aa], [Y(b) for _, b in aa], s=px(40), color=T["avg-against"], zorder=6)
    if ma and n >= 3:
        cv = [gm["v"] for gm in g]
        mv = [sum(cv[max(0, i - ma + 1):i + 1]) / len(cv[max(0, i - ma + 1):i + 1]) for i in range(n)]
        bg.plot(xs, [Y(v) for v in mv], color=T["text"], lw=px(3), alpha=0.85, zorder=6, solid_capstyle="round")
    if vals:
        av = sum(vals) / len(vals)
        bg.plot([cx0, cx1], [Y(av), Y(av)], color=T["text-2"], lw=px(2.5), ls=(0, (1, 2)), zorder=5)
    if line is not None:
        bg.plot([cx0, cx1], [Y(line), Y(line)], color=T["bookmaker"], lw=px(3), zorder=5)
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2])
