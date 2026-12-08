"""PropsData poster style for News images (matplotlib).
Follows the "PropsData Posters" design system (artifact 8kzbTSPQztxR23bKCVYq2V):
graphite ground, colour only where it carries meaning, sentence case, one lead number,
header = official wordmark + context chip, kicker/title/subtitle, content, footer.
Needs logo_wordmark.png next to this file (news_code: 'logo_wordmark.png.b64').
Font: Geist if installed, otherwise Inter (closest available).

    from brand import T, frame, px
    fig, area, s = frame("wide", chip="Premier League, matchday 14", kicker="Season projection",
                         title="Who finishes where?", subtitle="...", date="2 Dec 2026", odds=False)
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))

T = {  # tokens.json
    "page": "#0e0e0f", "popup": "#18181a", "card": "#1c1c1e", "panel": "#222223",
    "fill": "#2a2a2d", "fill-strong": "#333337", "selected": "#3a3a3f", "border-inner": "#424143",
    "hairline": (228/255, 228/255, 231/255, 0.08),
    "text": "#e4e4e7", "text-2": "#a1a1a6", "text-3": "#8a8a90",
    "positive": "#19b447", "positive-text": "#3ecf6e", "positive-tint": (25/255, 180/255, 71/255, 0.18),
    "negative": "#e53937", "negative-text": "#f26363", "negative-tint": (229/255, 57/255, 55/255, 0.18),
    "bookmaker": "#eabb3f", "on-bookmaker": "#141415", "avg-against": "#5b7fd6",
    "projected": "#8e6ad3", "warning": "#d4a73a",
}
FORMATS = {"wide": (1600, 900, 64, 1.0), "tall": (1200, 1500, 72, 0.8), "square": (1080, 1350, 72, 0.8),
           # X-feed formats: 4:5 fills the mobile feed; type scaled up so it reads on a phone
           "x": (1200, 1500, 56, 1.3), "x_wide": (1600, 900, 56, 1.3)}
_STATE = {"s": 1.0}


def px(v):
    """Design pixels (at 1600 wide) to points, scaled for the current format."""
    return v * 0.72 * _STATE["s"]


DISPLAY = "Poppins"   # titles and big numbers (same family feel as the PropsData.io wordmark)


def setup():
    fams = set()
    for f in fm.findSystemFonts():
        lf = f.lower()
        if "/inter/" in lf or "geist" in lf or "poppins" in lf:
            fm.fontManager.addfont(f)
    names = {f.name for f in fm.fontManager.ttflist}
    plt.rcParams["font.family"] = "Geist" if "Geist" in names else "Inter"


def rbox(ax, x, y, w, h, color, r, **kw):
    """Rounded box in axes data coords; r in data units of x."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=color, ec=kw.pop("ec", "none"), lw=kw.pop("lw", 0), **kw))


def wrap(fig, text, size, weight, maxw, family=None):
    """Split text into lines that fit maxw pixels."""
    r = fig.canvas.get_renderer(); lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        tt = fig.text(0, 0, t, fontsize=size, weight=weight, **({"family": family} if family else {})); wd = tt.get_window_extent(r).width; tt.remove()
        if wd > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    return lines + ([cur] if cur else [])


def glyph(letter, color, size=160, fg=None, round_=True):
    """Made-up icon: coloured rounded square (or circle) with a letter, e.g. 'B' for bookmakers."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    from matplotlib.colors import to_rgba
    rgba = tuple(int(c * 255) for c in to_rgba(color))
    fgc = tuple(int(c * 255) for c in to_rgba(fg or T["on-bookmaker"]))
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if round_: d.rounded_rectangle([0, 0, size - 1, size - 1], radius=size // 4, fill=rgba)
    else: d.ellipse([0, 0, size - 1, size - 1], fill=rgba)
    path = fm.findfont(fm.FontProperties(family=plt.rcParams["font.family"], weight="bold"))
    f = ImageFont.truetype(path, int(size * 0.62))
    bb = d.textbbox((0, 0), letter, font=f)
    d.text(((size - bb[2] - bb[0]) / 2, (size - bb[3] - bb[1]) / 2), letter, font=f, fill=fgc)
    return np.asarray(im) / 255.0


def rounded(img, r=0.15):
    """Round the corners of an image array (flags)."""
    import numpy as np
    from PIL import Image, ImageDraw
    h, w = img.shape[:2]
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=int(min(w, h) * r), fill=255)
    out = img.copy()
    if out.shape[2] == 3:
        out = np.dstack([out, np.ones((h, w))])
    out[..., 3] = out[..., 3] * (np.asarray(m) / 255.0)
    return out


def load_png(path):
    """Any image file (PNG, WebP, JPEG) as an RGBA array."""
    import numpy as np
    from PIL import Image
    return np.asarray(Image.open(path).convert("RGBA")) / 255.0


def icon(fig, img, cx, cy, size, z=20):
    """Place an image centred at (cx, cy) in pixel coords (y down), size in px (longest side)."""
    W, H = fig.get_size_inches() * 100
    h, w = img.shape[0], img.shape[1]
    sw, sh = (size, size * h / w) if w >= h else (size * w / h, size)
    a = fig.add_axes([(cx - sw / 2) / W, 1 - (cy + sh / 2) / H, sw / W, sh / H], zorder=z)
    a.imshow(img); a.axis("off")
    return a


def legend_row(fig, items, x, y, size=None):
    """items = [(img, label)]; draws icon + label pairs left to right at pixel (x, y-centre). Returns end x."""
    s = _STATE["s"]; size = size or 34 * s
    r = fig.canvas.get_renderer(); W, H = fig.get_size_inches() * 100
    for img, label in items:
        icon(fig, img, x + size / 2, y, size)
        t = fig.text((x + size + 10) / W, 1 - y / H, label, color=T["text-2"], fontsize=px(20), va="center")
        x += size + 10 + t.get_window_extent(r).width + 30
    return x


def frame(fmt="wide", chip="", kicker="", title="", subtitle="", date="", odds=False, crest=None, legend=None,
          flag=None):
    """Returns (fig, content [x, y, w, h] in figure fraction, scale).
    crest: image array shown inline left of the title (team logo). flag: country flag (league content),
    shown left of the title as a rounded tile; crest wins if both are given. legend: [(img, label)] row under the
    subtitle that explains every mark in the image."""
    setup()
    W, H, M, s = FORMATS[fmt]
    _STATE["s"] = s
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=T["page"])
    bg = fig.add_axes([0, 0, 1, 1], zorder=-10); bg.axis("off")
    bg.set_xlim(0, W); bg.set_ylim(H, 0)            # pixel coords, y down
    fx = lambda v: v / W
    fy = lambda v: 1 - v / H

    # header: wordmark + context chip
    logo = mpimg.imread(os.path.join(HERE, "logo_wordmark.png"))
    lh = 44 * max(s, 0.85)
    lw = lh * logo.shape[1] / logo.shape[0]
    la = fig.add_axes([fx(M), fy(M + lh), fx(lw), lh / H]); la.imshow(logo); la.axis("off")
    cy = M + lh / 2
    if chip:
        t = fig.text(fx(W - M - 16), fy(cy), chip, color=T["text-2"], fontsize=px(20), weight="medium",
                     ha="right", va="center")
        r = fig.canvas.get_renderer(); bb = t.get_window_extent(r)
        cw, ch = bb.width + 32, bb.height + 16
        rbox(bg, W - M - cw, cy - ch / 2, cw, ch, T["fill"], 6)

    # headline block
    y = M + lh + 32
    tw = W - 2 * M
    tx0 = M
    if kicker:
        fig.text(fx(M), fy(y), kicker, color=T["text-3"], fontsize=px(22), weight="medium", va="top")
        y += 22 * s * 1.2 + 8
    if title:
        if crest is not None:  # team crest inline, left of the title
            cs = 64 * s
            icon(fig, crest, M + cs / 2, y + 52 * s * 0.55, cs)
            tx0 = M + cs + 18; tw -= cs + 18
        elif flag is not None:  # league: country flag tile
            fw = 74 * s
            icon(fig, rounded(flag, 0.14), M + fw / 2, y + 52 * s * 0.55, fw)
            tx0 = M + fw + 20; tw -= fw + 20
        for ln in wrap(fig, title, px(52), "bold", tw, family=DISPLAY):
            fig.text(fx(tx0), fy(y), ln, color=T["text"], fontsize=px(52), weight="bold", va="top",
                     family=DISPLAY)
            y += 52 * s * 1.12
        y += 8
    if subtitle:
        for ln in wrap(fig, subtitle, px(28), "normal", tw):
            fig.text(fx(M), fy(y), ln, color=T["text-2"], fontsize=px(28), va="top")
            y += 28 * s * 1.3
    if legend:
        y += 22
        legend_row(fig, legend, M, y + 17 * s)
        y += 34 * s + 6
    top = y + 32

    # footer
    fyy = H - M
    fig.text(fx(M), fy(fyy), date, color=T["text-3"], fontsize=px(18), weight="medium", va="bottom")
    items = ["Data: PropsData", "propsdata.io"] + (["18+"] if odds else [])
    xr = W - M
    r = fig.canvas.get_renderer()
    for it in reversed(items):
        t = fig.text(fx(xr), fy(fyy), it, color=T["text-3"], fontsize=px(18), weight="medium",
                     ha="right", va="bottom")
        xr -= t.get_window_extent(r).width + 32
    bottom = H - M - 18 * s - 24
    return fig, [fx(M), fy(bottom), fx(W - 2 * M), (bottom - top) / H], s


def panel(fig, rect, pad=24):
    """Draw a radius-poster panel behind rect (figure fraction). Returns inner rect."""
    W, H = fig.get_size_inches() * 100
    ax = fig.add_axes([0, 0, 1, 1], zorder=-5); ax.axis("off")
    ax.set_xlim(0, W); ax.set_ylim(0, H)
    x, y, w, h = rect[0] * W, rect[1] * H, rect[2] * W, rect[3] * H
    rbox(ax, x, y, w, h, T["panel"], 16)
    return [(x + pad) / W, (y + pad) / H, (w - 2 * pad) / W, (h - 2 * pad) / H]


def style_axes(ax, grid="y"):
    ax.set_facecolor("none")
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(colors=T["text-3"], labelsize=px(18), length=0)
    if grid:
        ax.grid(axis=grid, color=T["hairline"], lw=1, zorder=0)
