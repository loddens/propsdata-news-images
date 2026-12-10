"""Crest scatter: clubs as crests on an X/Y plane, PropsData poster style (user 10 Dec, lesson #66).
Usage: python3 crest_scatter.py spec.json out.png
spec: {fmt?: "x", chip, kicker, title, subtitle, date, flag?, odds?: false,
       x_label, y_label, x_fmt?: "{:.0f}", y_fmt?: "{:.0f}",
       diagonal?: true            # y = x line (e.g. points vs expected points)
       zones?: {"above": "More points than expected", "below": "Fewer points than expected"},  # needs diagonal
       mean_lines?: false         # dashed average lines instead of / as well as the diagonal
       quadrants?: {"tl": "", "tr": "", "bl": "", "br": ""},  # short labels in the corners (with mean_lines)
       points: [{name, crest: "logos/<id>.png", x, y, label?: "Hull +10.6", tone?: "pos"|"neg"}]}
Crests are drawn as the markers; points with a label get a short tag next to the crest (keep labels to the outliers).
"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import T, frame, panel, px, style_axes, load_png, DISPLAY
from matplotlib.offsetbox import OffsetImage, AnnotationBbox


def _img(path):
    for p in (path, os.path.join(os.path.dirname(os.path.abspath(__file__)), path),
              os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", path)):
        if p and os.path.exists(p):
            return load_png(p)
    return None


def main(spec, out):
    s = json.load(open(spec))
    flag = _img(f"flags/{s['flag']}.png") if s.get("flag") else None
    fig, (x0, y0, w, h), sc = frame(s.get("fmt", "x"), s.get("chip", ""), s.get("kicker", ""), s["title"],
                                    s.get("subtitle", ""), s.get("date", ""), s.get("odds", False), flag=flag)
    W, H = fig.get_size_inches() * 100
    inner = panel(fig, [x0, y0, w, h], pad=24)
    # room for axis labels inside the panel
    lx, by = 70 / W, 64 / H
    ax = fig.add_axes([inner[0] + lx, inner[1] + by, inner[2] - lx - 12 / W, inner[3] - by - 12 / H])
    style_axes(ax, grid="both")
    pts = s["points"]
    xs = [p["x"] for p in pts]; ys = [p["y"] for p in pts]
    lo = min(min(xs), min(ys)); hi = max(max(xs), max(ys))
    pad = (hi - lo) * 0.08 + 0.5
    if s.get("diagonal", True):
        a, b = lo - pad, hi + pad
        ax.set_xlim(a, b); ax.set_ylim(a, b)
        ax.plot([a, b], [a, b], color=T["text-3"], lw=1.6, ls=(0, (5, 4)), zorder=2)
        z = s.get("zones") or {}
        ax.fill_between([a, b], [a, b], [b, b], color=T["positive"], alpha=0.10, lw=0, zorder=1)
        ax.fill_between([a, b], [a, a], [a, b], color=T["negative"], alpha=0.10, lw=0, zorder=1)
        if z.get("above"):
            ax.text(a + (b - a) * 0.03, b - (b - a) * 0.04, z["above"], color=T["positive-text"], fontsize=px(20),
                    weight="semibold", va="top", ha="left", zorder=3)
        if z.get("below"):
            ax.text(b - (b - a) * 0.03, a + (b - a) * 0.04, z["below"], color=T["negative-text"], fontsize=px(20),
                    weight="semibold", va="bottom", ha="right", zorder=3)
    else:
        px_ = (max(xs) - min(xs)) * 0.08 + 0.01; py_ = (max(ys) - min(ys)) * 0.08 + 0.01
        ax.set_xlim(min(xs) - px_, max(xs) + px_); ax.set_ylim(min(ys) - py_, max(ys) + py_)
    if s.get("mean_lines"):
        mx = sum(xs) / len(xs); my = sum(ys) / len(ys)
        ax.axvline(mx, color=T["text-3"], lw=1.2, ls=(0, (4, 4)), zorder=2)
        ax.axhline(my, color=T["text-3"], lw=1.2, ls=(0, (4, 4)), zorder=2)
        q = s.get("quadrants") or {}
        (xa, xb), (ya, yb) = ax.get_xlim(), ax.get_ylim()
        for k, (xx, yy, ha, va) in {"tl": (xa, yb, "left", "top"), "tr": (xb, yb, "right", "top"),
                                    "bl": (xa, ya, "left", "bottom"), "br": (xb, ya, "right", "bottom")}.items():
            if q.get(k):
                ax.text(xx + (xb - xa) * (0.02 if ha == "left" else -0.02), yy + (yb - ya) * (-0.02 if va == "top" else 0.02),
                        q[k], color=T["text-2"], fontsize=px(19), weight="semibold", ha=ha, va=va, zorder=3)
    ax.set_xlabel(s.get("x_label", ""), color=T["text-2"], fontsize=px(20), labelpad=10)
    ax.set_ylabel(s.get("y_label", ""), color=T["text-2"], fontsize=px(20), labelpad=10)
    crest_px = s.get("crest_px", 46) * sc
    for p in pts:
        im = _img(p["crest"]) if p.get("crest") else None
        if im is not None:
            zoom = crest_px / max(im.shape[0], im.shape[1])
            ab = AnnotationBbox(OffsetImage(im, zoom=zoom), (p["x"], p["y"]), frameon=False, zorder=5)
            ax.add_artist(ab)
        else:
            ax.scatter([p["x"]], [p["y"]], s=120, color=T["text"], zorder=5)
        if p.get("label"):
            col = {"pos": T["positive-text"], "neg": T["negative-text"]}.get(p.get("tone"), T["text"])
            side = p.get("side", "right")
            off = (crest_px * 0.62) * (1 if side == "right" else -1)
            ax.annotate(p["label"], (p["x"], p["y"]), xytext=(off * 0.75, 0), textcoords="offset points",
                        color=col, fontsize=px(21), weight="bold", va="center",
                        ha="left" if side == "right" else "right", zorder=6, family=DISPLAY)
    fig.savefig(out, dpi=100, facecolor=T["page"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
