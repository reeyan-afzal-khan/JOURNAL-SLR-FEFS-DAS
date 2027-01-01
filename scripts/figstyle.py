"""Shared look of all figures: sizes, fonts and a color-blind-checked palette."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "paper" / "figures"

MM = 1 / 25.4
SINGLE, DOUBLE = 88.9 * MM, 184.2 * MM      # column and page width of an Elsevier two-column journal

INK, TEXT2, MUTED, GRID, PANEL = "#1c2733", "#5b6770", "#8a939b", "#e6eaee", "#f3f7fa"
ACCESS, PALE, DARK = "#00609c", "#d7e8f4", "#00406b"

# identity: how the features are made
HAND, LEARN, HYBRID = "#e07b39", "#1b6ca8", "#9b3f7d"
FTYPE = {"Handcrafted": HAND, "Learned": LEARN, "Hybrid": HYBRID}
# state: what the evidence says. Never used for anything else.
KEEP, COND, DROP, FEW = "#1a9988", "#dfa21c", "#b8404a", "#c3cad1"
VERDICT = {"Keep": KEEP, "Conditional": COND, "Discard first": DROP, "Too few studies": FEW}

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"], "font.size": 7.5,
    "mathtext.fontset": "custom", "mathtext.rm": "Arial", "mathtext.it": "Arial:italic", "mathtext.bf": "Arial:bold",
    "axes.titlesize": 8, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlecolor": INK, "axes.titlepad": 7,
    "axes.labelsize": 7.5, "axes.labelcolor": TEXT2, "axes.edgecolor": "#c9d2da", "axes.linewidth": .6,
    "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True, "axes.unicode_minus": True,
    "text.color": INK, "xtick.color": TEXT2, "ytick.color": INK, "xtick.labelsize": 7, "ytick.labelsize": 7.5,
    "xtick.major.size": 0, "ytick.major.size": 0, "xtick.major.pad": 3, "ytick.major.pad": 4, "xtick.minor.size": 0, "ytick.minor.size": 0,
    "grid.color": GRID, "grid.linewidth": .6, "grid.linestyle": "-",
    "legend.frameon": False, "legend.fontsize": 7, "legend.handlelength": .9, "legend.handleheight": .9, "legend.handletextpad": .5, "legend.columnspacing": 1.3,
    "figure.dpi": 150, "savefig.dpi": 300, "pdf.fonttype": 42, "svg.fonttype": "none", "lines.solid_capstyle": "round",
})


def save(fig, name):
    """Write a vector PDF for the paper and a PNG for slides and previews."""
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {"Title": name, "Creator": "make_figures.py", "CreationDate": None}
    fig.savefig(OUT / f"{name}.pdf", metadata=meta)
    fig.savefig(OUT / f"{name}.png", dpi=300)
    plt.close(fig)
    return name


def panel(ax, letter, title):
    ax.set_title(f"({letter}) {title}")


def box(ax, x, y, w, h, fc="white", ec="#c9d2da", lw=.7, r=1.2, z=2, **k):
    """Rounded box in data units; the axes are expected to use millimeters."""
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, zorder=z, **k)
    ax.add_patch(p)
    return p


def canvas(w_mm, h_mm):
    """Blank axes measured in millimeters, for schematics."""
    fig = plt.figure(figsize=(w_mm * MM, h_mm * MM))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w_mm)
    ax.set_ylim(0, h_mm)
    ax.axis("off")
    return fig, ax


def arrow(ax, a, b, color=MUTED, lw=.9, style="-|>", size=6, z=3, **k):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle=style, color=color, lw=lw, shrinkA=0, shrinkB=0, mutation_scale=size, **k), zorder=z)
