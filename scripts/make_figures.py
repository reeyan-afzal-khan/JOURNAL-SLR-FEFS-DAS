"""Draw every figure of the paper from the review workbook.

    python scripts/make_figures.py                 all figures
    python scripts/make_figures.py scorecard       only the named figures
"""
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from decimal import ROUND_HALF_UP, Decimal

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Patch, Polygon, Rectangle, Wedge

import figstyle as fs
from figstyle import (ACCESS, COND, DARK, DOUBLE, DROP, FEW, FTYPE, GRID, HAND, HYBRID, INK, KEEP, LEARN, MM, MUTED, PALE, PANEL, SINGLE, TEXT2, VERDICT, arrow, box, canvas, panel, plt, save)
from review import book, by_study, domains, facts, scorecard

WHITE = dict(edgecolor="white", linewidth=1.1)


def r1(x):
    """One decimal, with halves rounded up as readers expect."""
    return str(Decimal(str(round(float(x), 4))).quantize(Decimal("0.1"), ROUND_HALF_UP))


# ---------------------------------------------------------------- 1 pipeline
def simulate(seed=7):
    """Illustrative DAS record: a passing vehicle, digging at one spot, and noise."""
    r = np.random.default_rng(seed)
    nx, nt = 90, 420
    x, t = np.arange(nx), np.arange(nt)
    d = r.normal(0, .23, (nt, nx))
    for off, amp in ((0, 1.0), (16, .75)):
        c = 6 + (t - 40 - off) * .22
        w = np.exp(-((x[None, :] - c[:, None]) / 3.0) ** 2)
        d += amp * w * np.sin(2 * np.pi * (t[:, None] * .085 + x[None, :] * .05))
    for t0 in range(60, 400, 52):
        e = np.exp(-np.clip(t - t0, 0, None) / 11.0) * (t >= t0)
        d += 2.6 * e[:, None] * np.exp(-((x - 70) / 3.4) ** 2)[None, :] * np.sin(2 * np.pi * .19 * (t - t0))[:, None]
    return d


def fig_pipeline():
    W, H = 181.9, 72
    fig, ax = canvas(W, H)
    cols = [(1.0, 43), (48.5, 47), (100, 35.5), (140, 41)]
    heads = ["1  Sense", "2  Extract features", "3  Select", "4  Learn and decide"]
    for (x, w), t in zip(cols, heads):
        box(ax, x, 1, w, 70, fc=PANEL, ec="#dbe3ea", r=1.8, z=1)
        ax.text(x + 3, 66.2, t, fontsize=8.5, fontweight="bold", color=ACCESS, va="center")
    for (x, w), (x2, _) in zip(cols, cols[1:]):
        arrow(ax, (x + w + .4, 36), (x2 - .4, 36), color=ACCESS, lw=1.4, size=8)
    # --- sense
    d = simulate()
    box(ax, 4, 51, 11, 8, fc=ACCESS, ec=ACCESS, r=.9)
    ax.text(9.5, 55, "Laser\nunit", color="white", fontsize=7, ha="center", va="center", linespacing=1.0)
    xs = np.linspace(15, 41, 200)
    ys = 55 + .55 * np.exp(-((xs - 34) / 1.6) ** 2) * np.sin((xs - 34) * 6)
    ax.plot(xs, ys, color=INK, lw=1.1, zorder=3)
    ax.text(28, 58.2, "Optical fiber", fontsize=7, color=TEXT2, ha="center")
    for r_ in (1.4, 2.5, 3.6):
        ax.add_patch(Wedge((34, 51.4), r_, 40, 140, width=.32, fc=HAND, ec="none", zorder=3))
    ax.text(34, 48.2, "Vibration", fontsize=7, color=TEXT2, ha="center")
    ia = fig.add_axes([8.5 / W, 8.6 / H, 32.5 / W, 35.4 / H])
    ia.imshow(d, aspect="auto", cmap=fs.plt.matplotlib.colors.LinearSegmentedColormap.from_list("w", [DARK, "#4f93c4", "#f4f8fb", "#f0a878", "#a8481a"]), vmin=-1.7, vmax=1.7, interpolation="bilinear")
    ia.set_xticks([]), ia.set_yticks([])
    for s in ia.spines.values():
        s.set(visible=True, color="#c9d2da", linewidth=.6)
    ia.text(22, 34, "vehicle", fontsize=7, color=INK, ha="left", bbox=dict(fc="white", ec="none", pad=.8, alpha=.85))
    ia.text(70, 404, "digging", fontsize=7, color=INK, ha="center", va="bottom", bbox=dict(fc="white", ec="none", pad=.8, alpha=.85))
    ax.text(24.7, 5.4, "Distance along fiber (channels)", fontsize=7, color=TEXT2, ha="center", va="center")
    ax.text(5.9, 26.3, "Time", fontsize=7, color=TEXT2, ha="center", va="center", rotation=90)
    # --- extract
    s = d[:, 70]
    x0, w0 = cols[1]
    rows = [("Time", "energy, peaks"), ("Frequency", "band energy"), ("Time–frequency", "STFT, wavelets"), ("Spatial", "neighbors, moveout"), ("Learned", "filters, tokens")]
    for n, (t, sub) in enumerate(rows):
        y = 51.4 - n * 12
        box(ax, x0 + 2.5, y, w0 - 5, 10.6, r=1)
        ax.text(x0 + 19.6, y + 6.9, t, fontsize=7.6, fontweight="bold", va="center")
        ax.text(x0 + 19.6, y + 3.2, sub, fontsize=7, color=TEXT2, va="center")
        a = fig.add_axes([(x0 + 4) / W, (y + 1.5) / H, 13.6 / W, 7.6 / H])
        a.axis("off")
        if n == 0:
            a.plot(s[40:260], color=LEARN, lw=.6)
        elif n == 1:
            p = np.convolve(np.abs(np.fft.rfft(s * np.hanning(len(s)))), np.ones(5) / 5, "same")[2:140]
            a.fill_between(range(len(p)), p, color=LEARN, alpha=.22, lw=0), a.plot(p, color=LEARN, lw=.8)
        elif n == 2:
            k = 48
            sp = np.array([np.abs(np.fft.rfft(s[i:i + k] * np.hanning(k), 96))[1:34] for i in range(0, len(s) - k, 5)]).T
            a.imshow(np.sqrt(sp), aspect="auto", origin="lower", cmap=plt.matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#eef5fa", "#4f93c4", DARK]), interpolation="bilinear")
        elif n == 3:
            for j, c in enumerate(range(12, 60, 9)):
                a.plot(np.arange(60, 330), d[60:330, c] * .75 + j * 1.9, color=LEARN, lw=.45)
        else:
            r = np.random.default_rng(3)
            for j in range(3):
                for i in range(7):
                    a.add_patch(Rectangle((i * 1.1, j * 1.1), .92, .92, fc=plt.matplotlib.colors.LinearSegmentedColormap.from_list("b", [PALE, LEARN, DARK])(r.random()), ec="none"))
            a.set_xlim(-.1, 7.8), a.set_ylim(-.2, 3.4)
    # --- select
    x0, w0 = cols[2]
    groups = [("Keep", KEEP, "✓", ("Source-band energy", "Spatial context")), ("Conditional", COND, "~", ("Learned compact code", "Envelope energy", "Wavelets, MFCC")), ("Discard first", DROP, "×", ("Other sub-bands", "Phase components", "Channel number"))]
    y = 60.4
    for t, c, g, items in groups:
        ax.text(x0 + 7.6, y, t, fontsize=7.4, fontweight="bold", va="center")
        ax.text(x0 + 4.6, y - .05, g, fontsize=7, fontweight="bold", color=INK if c == COND else "white", va="center", ha="center", family="DejaVu Sans", bbox=dict(boxstyle="circle,pad=.14", fc=c, ec="none"))
        for t2 in items:
            y -= 5.2
            box(ax, x0 + 2.5, y - 2.2, w0 - 5, 4.4, r=.7, fc="#eceff2" if c == DROP else "white", ec="#dfe4e8" if c == DROP else "#c9d2da")
            ax.text(x0 + 4.6, y - .05, t2, fontsize=7, color=TEXT2 if c == DROP else INK, va="center")
        y -= 5.9
    # --- learn
    x0, w0 = cols[3]
    mods = [("Trees or SVM", "4 to 1,002 features"), ("Compact CNN", "10³–10⁵ parameters"), ("Transformer", "10⁶–10⁸ parameters")]
    for n, (t, sub) in enumerate(mods):
        y = 50.4 - n * 11.2
        box(ax, x0 + 2.5, y, w0 - 5, 9.6, r=1)
        cx, cy = x0 + 8.6, y + 4.8
        if n == 0:
            P = [(0, 2.8), (-2.2, 0), (2.2, 0), (-3.4, -2.8), (-1.1, -2.8), (1.1, -2.8), (3.4, -2.8)]
            for a_, b_ in ((0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)):
                ax.plot([cx + P[a_][0], cx + P[b_][0]], [cy + P[a_][1], cy + P[b_][1]], color=HAND, lw=.7, zorder=3)
            for p in P:
                ax.add_patch(Circle((cx + p[0], cy + p[1]), .72, fc=HAND, ec="white", lw=.4, zorder=4))
        elif n == 1:
            for j, (hh, xx) in enumerate(((6.2, -3.4), (4.6, -1.2), (3.2, .8), (1.9, 2.6))):
                ax.add_patch(Rectangle((cx + xx, cy - hh / 2), 1.3, hh, fc=LEARN, ec="white", lw=.4, zorder=4))
        else:
            r = np.random.default_rng(1)
            for i in range(5):
                for j in range(5):
                    ax.add_patch(Rectangle((cx - 3.4 + i * 1.4, cy - 3.4 + j * 1.4), 1.22, 1.22, fc=LEARN, alpha=.15 + .85 * r.random() ** 1.6, ec="none", zorder=4))
        ax.text(x0 + 14.4, y + 6.1, t, fontsize=7.2, fontweight="bold", va="center")
        ax.text(x0 + 14.4, y + 2.9, sub, fontsize=7, color=TEXT2, va="center")
    arrow(ax, (x0 + w0 / 2, 27.4), (x0 + w0 / 2, 23.6), color=ACCESS, lw=1.1, size=7)
    box(ax, x0 + 2.5, 6.2, w0 - 5, 17, fc=ACCESS, ec=ACCESS, r=1)
    ax.text(x0 + w0 / 2, 19.3, "Decision", color="white", fontsize=7.8, fontweight="bold", ha="center", va="center")
    ax.text(x0 + w0 / 2, 12.2, "event class and position\nalarm and false-alarm rate\nlatency on the target device", color="white", fontsize=7, ha="center", va="center", linespacing=1.3)
    return save(fig, "pipeline")


# ---------------------------------------------------------------- 2 PRISMA
def fig_prisma():
    f = facts()
    W, H = 181.9, 115
    fig, ax = canvas(W, H)
    ax.set_ylim(-3, 112)

    def node(x, y, w, h, title, lines=(), n=None, fc="white", ec="#b9c6d1", tc=INK):
        box(ax, x, y, w, h, fc=fc, ec=ec, r=1.2)
        top = y + h - 4.1 if lines else y + h / 2
        ax.text(x + 3, top, title, fontsize=7.6, fontweight="bold", color=tc, va="center")
        if n is not None:
            ax.text(x + w - 3, top, f"{n:,}", fontsize=8.4, fontweight="bold", color=tc if fc != "white" else ACCESS, ha="right", va="center")
        for i, (a, b) in enumerate(lines):
            yy = top - 4.35 - i * 3.75
            ax.text(x + 3, yy, a, fontsize=7, color=TEXT2, va="center")
            if b != "":
                ax.text(x + w - 3, yy, f"{b:,}" if isinstance(b, int) else b, fontsize=7, color=INK, ha="right", va="center")

    for y, h, t in ((82, 26, "Identification"), (22, 57, "Screening"), (2, 17, "Included")):
        box(ax, .6, y, 6.4, h, fc=ACCESS, ec=ACCESS, r=1.2)
        ax.text(3.8, y + h / 2, t, rotation=90, color="white", fontsize=7.6, fontweight="bold", ha="center", va="center")
    X1, X2, X3 = 10, 70, 131
    W1, W2, W3 = 54, 55, 50
    D = f["by_database"]
    ax.text(X1, 110, "Databases", fontsize=7.6, color=TEXT2, va="center")
    ax.text(X3, 110, "Other methods", fontsize=7.6, color=TEXT2, va="center")
    node(X1, 82, W1, 26, "Records identified", [(k, D[k]) for k in ("OpenAlex", "Scopus", "Web of Science", "Europe PMC", "IEEE Xplore")], f["identified"])
    node(X2, 92, W2, 16, "Removed before screening", [("Duplicates", f["duplicates"]), ("Not open access", f["closed"])], f["duplicates"] + f["closed"])
    node(X3, 97, W3, 11, "Reference lists, hand search", [], f["sought_other"])
    node(X1, 66, W1, 11, "Records screened", [], f["screened"])
    s = f["codes_screening"]
    node(X2, 47.5, W2, 31.5, "Excluded on title and abstract", [("Not a primary, peer-reviewed paper", s["EC2"]), ("Signal restoration only", s["EC4"]), ("Not optical DAS data", s["EC1"]), ("No learned model", s["EC5"]), ("Not in English", s["EC3"]), ("No codable representation", s["EC6"])], f["excluded_screening"])
    node(X1, 47.5, W1, 11, "Reports sought", [], f["sought_db"])
    E = book()["elig"]
    q = lambda r, c, v: int(((E["Route"] == r) & (E[c] == v)).sum())
    node(X2, 34.5, W2, 10, "Reports not retrieved", [], q("Databases", "Full Text", "Not retrieved"))
    node(X1, 26, W1, 11, "Full texts assessed", [], q("Databases", "Full Text", "Retrieved"))
    c = f["codes_fulltext"]
    node(X2, 2, W2, 29.5, "Excluded after full-text reading", [("Quality score below 2.5 of 4", c["EC8"]), ("Not optical DAS data", c["EC1"]), ("Full text not in English", c["EC3"]), ("No learned model", c["EC5"]), ("Earlier report of an included study", c["EC7"])], q("Databases", "Decision", "Exclude"))
    node(X3, 66, W3, 11, "Reports sought", [], f["sought_other"])
    node(X3, 47.5, W3, 11, "Reports not retrieved", [], q("Other methods", "Full Text", "Not retrieved"))
    node(X3, 26, W3, 11, "Full texts assessed", [], q("Other methods", "Full Text", "Retrieved"))
    n1, n2 = q("Databases", "Decision", "Include"), q("Other methods", "Decision", "Include")
    node(X1, 2, W1, 17, "Studies included", [("From databases", n1), ("From other methods", n2)], f["included"], fc=PALE, ec=ACCESS)
    m = X1 + W1 / 2
    for a, b in ((82, 77.4), (66, 58.9), (47.5, 37.4), (26, 19.4)):
        arrow(ax, (m, a), (m, b))
    arrow(ax, (X1 + W1, 100), (X2 - .3, 100))
    arrow(ax, (X1 + W1, 71.5), (X2 - .3, 71.5))
    arrow(ax, (X1 + W1, 53), (X1 + W1 + 3, 53), style="-")
    ax.plot([X1 + W1 + 3, X1 + W1 + 3], [53, 39.5], color=MUTED, lw=.9, zorder=3, solid_capstyle="butt")
    arrow(ax, (X1 + W1 + 3, 39.5), (X2 - .3, 39.5))
    arrow(ax, (X1 + W1, 29), (X2 - .3, 29))
    m3 = X3 + W3 / 2
    arrow(ax, (m3, 97), (m3, 77.4)), arrow(ax, (m3, 66), (m3, 58.9)), arrow(ax, (m3, 47.5), (m3, 37.4))
    ax.plot([m3, m3, m], [26, -1.8, -1.8], color=MUTED, lw=.9, zorder=1, solid_joinstyle="miter")
    arrow(ax, (m, -1.85), (m, 1.7))
    return save(fig, "prisma")


# ---------------------------------------------------------------- 3 landscape
def fig_landscape():
    C = book()["inc"]
    fig = plt.figure(figsize=(DOUBLE, 66 * MM))
    ax = fig.add_axes([.035, .10, .255, .70])
    yrs = list(range(2020, 2027))
    base = np.zeros(7)
    for t in FTYPE:
        v = np.array([((C["Year"] == y) & (C["Feature Type"] == t)).sum() for y in yrs])
        ax.bar(yrs, v, .66, bottom=base, color=FTYPE[t], label=t, **WHITE)
        for x, b, k in zip(yrs, base, v):
            if k >= 3:
                ax.text(x, b + k / 2, k, ha="center", va="center", color="white", fontsize=7)
        base += v
    for x, k in zip(yrs, base):
        ax.text(x, k + .6, int(k), ha="center", va="bottom", fontsize=7.2, fontweight="bold")
    ax.set_xticks(yrs), ax.set_ylim(0, max(34, 1.1 * base.max())), ax.grid(axis="y"), ax.set_yticks(range(0, int(base.max()) + 1, 10)), ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", labelsize=7, colors=TEXT2)
    panel(ax, "a", "Studies per year")
    ax = fig.add_axes([.500, .10, .220, .70])
    apps = [a for a, _ in Counter(C["Application Domain"]).most_common()][::-1]
    base = np.zeros(len(apps))
    for t in FTYPE:
        v = np.array([((C["Application Domain"] == a) & (C["Feature Type"] == t)).sum() for a in apps])
        ax.barh(range(len(apps)), v, .66, left=base, color=FTYPE[t], **WHITE)
        for y, b, k in zip(range(len(apps)), base, v):
            if k >= 2:
                ax.text(b + k / 2, y, k, ha="center", va="center", color="white", fontsize=7)
        base += v
    for y, k in enumerate(base):
        ax.text(k + .5, y, int(k), va="center", fontsize=7.2, fontweight="bold")
    ax.set_yticks(range(len(apps)), apps), ax.set_xlim(0, max(28, 1.12 * base.max())), ax.set_xticks(range(0, int(base.max()) + 1, 10)), ax.grid(axis="x"), ax.spines["left"].set_visible(False)
    panel(ax, "b", "Applications")
    ax = fig.add_axes([.835, .10, .15, .70])
    top = Counter(C["Country"]).most_common(6)
    rest = len(C) - sum(n for _, n in top)
    lab = [a for a, _ in top] + [f"{C['Country'].nunique() - 6} others"]
    v = [n for _, n in top] + [rest]
    y = np.arange(len(v))[::-1]
    ax.barh(y, v, .66, color=[ACCESS] * 6 + ["#aebac4"], **WHITE)
    for a, b in zip(y, v):
        ax.text(b + 1, a, b, va="center", fontsize=7.2, fontweight="bold")
    ax.set_yticks(y, lab), ax.set_xlim(0, 1.25 * max(v)), ax.set_xticks(range(0, max(v) + 1, 25 if max(v) < 80 else 40)), ax.grid(axis="x"), ax.spines["left"].set_visible(False)
    panel(ax, "c", "Countries")
    fig.legend(handles=[Patch(fc=c, label=f"{t} features") for t, c in FTYPE.items()], loc="upper left", bbox_to_anchor=(.025, 1.005), ncol=3)
    return save(fig, "landscape")


# ---------------------------------------------------------------- 4 sunburst
def fig_sunburst():
    C = book()["inc"]
    fig, ax = plt.subplots(figsize=(SINGLE, 70 * MM))
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set_aspect("equal"), ax.axis("off"), ax.set_xlim(-2.07, 1.72), ax.set_ylim(-1.492, 1.492)
    n = len(C)
    short = {"Support vector machine": "SVM", "Autoencoder or generative": "Autoencoder", "Hidden Markov model": "HMM", "Gaussian mixture": "GMM", "Shallow neural network": "Shallow net", "Recurrent network": "Recurrent", "Learned threshold": "Threshold",
             "Logistic regression": "Logistic", "Graph network": "Graph net", "CNN + recurrent": "CNN + RNN", "Self-supervised": "Self-superv."}
    ang = 90.0
    mix = lambda c, k: tuple(1 - (1 - v) * k for v in plt.matplotlib.colors.to_rgb(c))
    for t in ("Learned", "Handcrafted", "Hybrid"):
        sub = C[C["Feature Type"] == t]
        a = 360 * len(sub) / n
        ax.add_patch(Wedge((0, 0), .80, ang - a, ang, width=.52, fc=FTYPE[t], ec="white", lw=1.6))
        mid = np.deg2rad(ang - a / 2)
        ax.text(.555 * np.cos(mid), .555 * np.sin(mid), f"{t.replace('Handcrafted', 'Hand-\ncrafted')}\n{len(sub)}", color="white", ha="center", va="center", fontsize=7, fontweight="bold", linespacing=1.1)
        cnt = Counter(sub["Model Family"]).most_common()
        big = [(k, v) for k, v in cnt if v >= 3]
        one = [k for k, v in cnt for _ in range(v) if v < 3]
        if one:
            big.append((f"{len(one)} other" if len(one) > 1 else short.get(one[0], one[0]), len(one)))
        st = ang
        for j, (k, v) in enumerate(big):
            w = 360 * v / n
            ax.add_patch(Wedge((0, 0), 1.16, st - w, st, width=.34, fc=mix(FTYPE[t], .62 - .3 * j / max(len(big) - 1, 1)), ec="white", lw=1.2))
            m = np.deg2rad(st - w / 2)
            c, s = np.cos(m), np.sin(m)
            ax.text(.99 * c, .99 * s, v, ha="center", va="center", fontsize=7, color=INK)
            ax.text(1.21 * c, 1.21 * s, short.get(k, k), ha="left" if c > .12 else "right" if c < -.12 else "center", va="center" if abs(s) < .93 else ("bottom" if s > 0 else "top"), fontsize=7, color=INK)
            st -= w
        ang -= a
    ax.text(0, .055, n, ha="center", va="center", fontsize=12.5, fontweight="bold", color=INK)
    ax.text(0, -.115, "studies", ha="center", va="center", fontsize=7, color=TEXT2)
    return save(fig, "sunburst")


# ---------------------------------------------------------------- 5 map of methods
def fig_taxonomy():
    f = facts()
    left = [("Time", "Time", "energy, RMS, peaks, kurtosis, zero crossings"), ("Frequency", "Frequency", "band energy, power spectral density, centroid"),
            ("Time-frequency", "Time–frequency", "STFT, S-transform, synchrosqueezing"), ("Wavelet", "Wavelet", "packet energy, discrete transform"),
            ("Cepstral", "Cepstral", "MFCC, log-mel bands"), ("Mode decomposition", "Mode decomposition", "EMD, VMD, feature mode decomposition"),
            ("Spatial", "Spatial", "neighbor weighting, coherence, covariance"), ("Spatiotemporal image", "Spatiotemporal image", "time–distance window read as a picture"),
            ("Learned", "Learned representation", "filters, latent codes, tokens, graphs")]
    right = [("Filter", "Filter", "correlation, mutual information, kurtosis"), ("Wrapper", "Wrapper", "recursive elimination, Boruta, subset search"),
             ("Embedded", "Embedded", "tree gain, SHAP ranking"), ("Band, channel or mode choice", "Band, channel or mode", "source band, active channels, one mode"),
             ("Projection", "Projection", "PCA, partial least squares"), ("Learned bottleneck", "Learned bottleneck", "autoencoder code"),
             ("Model compression", "Model compression", "pruning, quantization, distillation, search"), ("Masking or token study", "Masking or tokens", "hidden patches, attention, activation maps"),
             ("None", "No such step", "all inputs kept")]
    W, H = 181.9, 84.6
    fig, ax = canvas(W, H)
    row, top = 7.55, 71.2
    k = 28.5 / max(sum(v.values()) for t in (f["domain_ftype"], f["selection_ftype"]) for v in t.values())       # millimeters per study
    for x0, w, head, rows, table in ((.5, 89, "(a) Feature extraction", left, f["domain_ftype"]), (92.4, 89, "(b) Selection and reduction", right, f["selection_ftype"])):
        box(ax, x0, .8, w, H - 8.4, fc=PANEL, ec="#dbe3ea", r=1.6, z=1)
        ax.text(x0 + 1, H - 3.6, head, fontsize=8.4, fontweight="bold", color=INK, va="center")
        for i, (key, name, members) in enumerate(rows):
            y = top - i * row - (2.0 if key in ("Learned", "None") else 0)
            if key in ("Learned", "None"):
                ax.plot([x0 + 2.5, x0 + w - 2.5], [y + 4.9, y + 4.9], color="#cfd9e2", lw=.7, zorder=2)
            ax.text(x0 + 3, y + 1.35, name, fontsize=7.6, fontweight="bold", va="center", color=TEXT2 if key == "None" else INK)
            ax.text(x0 + 3, y - 1.75, members, fontsize=7, color=TEXT2, va="center")
            x = x0 + 54.5
            total = sum(table[key].values())
            for t in ("Handcrafted", "Learned", "Hybrid"):
                n = table[key].get(t, 0)
                if n:
                    ax.add_patch(Rectangle((x, y - 1.9), n * k, 3.8, fc=FTYPE[t], ec=PANEL, lw=.35, zorder=3, alpha=.4 if key == "None" else 1))
                    x += n * k
            ax.text(x + 1, y, str(total), fontsize=7.4, fontweight="bold", va="center", color=TEXT2 if key == "None" else INK)
    ax.legend(handles=[Patch(fc=FTYPE[t], label=t) for t in ("Handcrafted", "Learned", "Hybrid")], loc="center right", bbox_to_anchor=(1.0, (H - 3.6) / H), ncol=3, fontsize=7, borderaxespad=0)
    return save(fig, "taxonomy")


# ---------------------------------------------------------------- 5 evidence map
def fig_evidencemap():
    C = book()["inc"]
    doms = ["Time", "Frequency", "Time-frequency", "Wavelet", "Cepstral", "Mode decomposition", "Entropy", "Spatial", "Spatiotemporal image", "Learned"][::-1]
    apps = [a for a, _ in Counter(C["Application Domain"]).most_common()]
    M = np.array([[sum(d in domains(c) for c in C.loc[C["Application Domain"] == a, "Feature Domain"]) for a in apps] for d in doms])
    fig, ax = plt.subplots(figsize=(SINGLE, 83 * MM))
    fig.subplots_adjust(left=.32, right=.90, top=.64, bottom=.012)
    cm = plt.matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#bcd8ea", "#4f93c4", ACCESS, DARK])
    for i in range(len(doms)):
        for j in range(len(apps)):
            v = M[i, j]
            if v:
                r = .47 * np.sqrt(v / M.max())
                ax.add_patch(Circle((j, i), max(r, .10), fc=cm(v / M.max()), ec="none", zorder=3))
                if r > .24:
                    ax.text(j, i - .015, v, ha="center", va="center", fontsize=7, color="white" if v > 5 else INK, zorder=4)
                else:
                    ax.text(j + r + .07, i - .015, v, ha="left", va="center", fontsize=7, color=TEXT2, zorder=4)
            else:
                ax.plot(j, i, ".", color="#d5dbe0", ms=2, zorder=2)
    ax.set_xlim(-.55, len(apps) - .45), ax.set_ylim(-.55, len(doms) - .45), ax.set_aspect("equal")
    for k in np.arange(-.5, len(doms), 1):
        ax.axhline(k, color=GRID, lw=.6, zorder=1)
    ax.set_yticks(range(len(doms)), [d.replace("Time-f", "Time–f") for d in doms])
    ax.xaxis.tick_top()
    ax.set_xticks(range(len(apps)), apps, rotation=55, ha="left", rotation_mode="anchor", color=INK, fontsize=7)
    for s in ax.spines.values():
        s.set_visible(False)
    return save(fig, "evidence-map")


# ---------------------------------------------------------------- 6 scorecard
ACTION = {
    "Band energy in the source band": "Set one to three bands from the physics.",
    "Learned compact code": "Pays with few labels. Train it on the task.",
    "Spatial and cross-channel context": "Use only channels that the event reaches.",
    "Time-frequency images": "Useful when the spectrum drifts in time.",
    "Mode decomposition (EMD, VMD)": "Keep one mode, if latency allows.",
    "Amplitude and energy": "Cheap baseline. Never the only feature.",
    "Spectral descriptors": "A few are enough; most can be swapped.",
    "Shape factors and higher moments": "Keep one: kurtosis, crest or impulse.",
    "Wavelet features": "Two or three sub-bands carry the gain.",
    "Cepstral coefficients (MFCC)": "Test against plain band energy first.",
    "Other image encodings": "Try a small raw-signal network first.",
    "Sub-bands outside the source band": "Filter or decimate them away.",
    "Phase components": "Drop STFT phase and phase correlation.",
    "Entropy": "A feature to try, not a rule to pick modes.",
    "Autoregressive coefficients": "One study. Needs more tests.",
    "Zero-crossing rate": "Two studies. Cheap to test.",
    "Location and acquisition identity": "Not as input: it leaks the recording.",
}


def fig_scorecard():
    R = scorecard()
    fig = plt.figure(figsize=(DOUBLE, 104 * MM))
    ax = fig.add_axes([.262, .073, .272, .852])
    y = np.arange(len(R))[::-1].astype(float)
    order = ["Keep", "Conditional", "Discard first", "Too few studies"]
    gap = {v: -k * .55 for k, v in enumerate(order)}
    y = np.array([a + gap[r["verdict"]] for a, r in zip(y, R)])
    for a, r in zip(y, R):
        few = r["verdict"] == "Too few studies"
        al = .55 if few else 1
        ax.barh(a, r["supports"], .62, left=r["neutral"] / 2, color=KEEP, alpha=al, **WHITE)
        ax.barh(a, r["neutral"], .62, left=-r["neutral"] / 2, color=COND, alpha=al, **WHITE)
        ax.barh(a, -r["against"], .62, left=-r["neutral"] / 2, color=DROP, alpha=al, **WHITE)
        for v, x in ((r["supports"], r["neutral"] / 2 + r["supports"] / 2), (r["neutral"], 0), (r["against"], -r["neutral"] / 2 - r["against"] / 2)):
            if v:
                ax.text(x, a - .02, v, ha="center", va="center", color=INK if v == r["neutral"] and x == 0 else "white", fontsize=7)
    ax.set_yticks(y, [r["family"].replace("Time-f", "Time–f") for r in R]), ax.set_ylim(y.min() - .7, y.max() + .65)
    left, right = (max(r["neutral"] / 2 + r[k] for r in R) for k in ("against", "supports"))
    ax.set_xlim(-max(6.8, left + .5), max(12.6, right + .6))
    t = list(range(-5 * int(left // 5), int(right) + 1, 5))
    ax.set_xticks(t, [str(abs(v)) for v in t]), ax.grid(axis="x"), ax.spines["left"].set_visible(False)
    ax.text(-.6, -.062, "Against", transform=ax.get_xaxis_transform(), ha="right", va="center", fontsize=7, color=TEXT2), ax.text(.6, -.062, "In support", transform=ax.get_xaxis_transform(), ha="left", va="center", fontsize=7, color=TEXT2)
    top = y.max() + 1.15
    tr = ax.get_yaxis_transform()
    for x, t in ((1.085, "Studies"), (1.195, "Verdict"), (1.70, "What to do")):
        ax.text(x, top, t, transform=tr, fontsize=7, color=TEXT2, va="center", ha="center" if t == "Studies" else "left")
    sym = {"Keep": "✓", "Conditional": "~", "Discard first": "×", "Too few studies": "?"}
    for a, r in zip(y, R):
        v = r["verdict"]
        ax.text(1.085, a, r["studies"], transform=tr, ha="center", va="center", fontsize=7.4)
        ax.text(1.215, a - .02, sym[v], transform=tr, ha="center", va="center", fontsize=8, fontweight="bold", color="white" if v in ("Keep", "Discard first") else INK, family="DejaVu Sans",
                bbox=dict(boxstyle="circle,pad=.16", fc=VERDICT[v], ec="none"))
        ax.text(1.268, a, v, transform=tr, va="center", fontsize=7.4, fontweight="bold" if v in ("Keep", "Discard first") else "normal")
        ax.text(1.70, a, ACTION[r["family"]], transform=tr, va="center", fontsize=7, color=TEXT2 if v == "Too few studies" else INK)
    for k in range(1, 4):
        a = [yy for yy, r in zip(y, R) if r["verdict"] == order[k]]
        b = [yy for yy, r in zip(y, R) if r["verdict"] == order[k - 1]]
        m = (max(a) + min(b)) / 2
        ax.plot([-.95, 2.70], [m, m], transform=tr, color="#c9d2da", lw=.6, clip_on=False)
    fig.legend(handles=[Patch(fc=DROP, label="Against"), Patch(fc=COND, label="Neutral"), Patch(fc=KEEP, label="In support")], loc="upper left", bbox_to_anchor=(.25, 1.003), ncol=3)
    return save(fig, "scorecard")


# ---------------------------------------------------------------- source bands
def fig_bands():
    """Frequency range that carried the target. An open lower end fades out."""
    d = book()
    B, I = d["bands"], d["inc"].set_index("Study ID")["Label"]
    tone = {"Tested": (DARK, "Compared with other bands"), "Spectra": ("#4f93c4", "Read from spectra"), "Chosen": ("#aebac4", "Set in advance")}
    left, n = .06, len(B)
    high = 17 + 5.7 * n                            # millimeters: the legend, the axis and two lines of text per row
    fig, ax = plt.subplots(figsize=(SINGLE, high * MM))
    fig.subplots_adjust(left=.475, right=.97, top=1 - 7.8 / high, bottom=9.2 / high)
    for i, (_, r) in enumerate(B.iloc[::-1].iterrows()):
        lo, hi, c = r["Low (Hz)"], float(r["High (Hz)"]), tone[r["Basis"]][0]
        if lo == lo:
            ax.barh(i, hi - lo, .5, left=lo, color=c, zorder=3, lw=0)
        else:
            e = np.geomspace(left, hi, 60)
            for k in range(59):
                ax.barh(i, e[k + 1] - e[k], .5, left=e[k], color=c, alpha=min(1, .06 + 1.25 * (k / 58) ** 1.5), zorder=3, lw=0)
        ax.text(-.03, i + .22, r["Target"], transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=7)
        ax.text(-.03, i - .23, I[r["Study ID"]], transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=7, color=TEXT2)
        before, inside = lo == lo and hi > 100, lo != lo and hi > 300             # the shaded range takes the room on the right
        ax.text(lo / 1.25 if before else .075 if inside else hi * 1.25, i, f"{'< ' if lo != lo else f'{lo:g}–'}{hi:,g} Hz", ha="right" if before else "left", va="center", fontsize=7, color=INK, zorder=4)
    ax.axvspan(4e3, 1e4, color="#f6ddd0", zorder=.5, lw=0)
    ax.text(6.3e3, n / 2 - .5, "highest frequency in the two common benchmarks", rotation=90, ha="center", va="center", fontsize=7, color="#8a4516")
    ax.set_xscale("log"), ax.set_xlim(left, 1.3e4), ax.set_ylim(-.6, n - .4), ax.minorticks_off(), ax.set_yticks([])
    ax.set_xticks([.1, 1, 10, 100, 1e3, 1e4], ["0.1", "1", "10", "100", "1 k", "10 k"]), ax.grid(axis="x"), ax.spines["left"].set_visible(False)
    ax.set_xlabel("Frequency (Hz, log scale)")
    fig.legend(handles=[Patch(fc=c, label=t) for c, t in tone.values()], loc="upper left", bbox_to_anchor=(.0, 1.005), ncol=3, columnspacing=1.0)
    return save(fig, "bands")


# ---------------------------------------------------------------- 7 comparisons
def swarm(v, width, step=.135):
    """Vertical offsets that keep neighboring dots apart."""
    v = np.asarray(v, float)
    out = np.zeros(len(v))
    placed = []
    for i in np.argsort(np.abs(v - np.median(v))):
        for k in range(40):
            off = ((k + 1) // 2) * step * (1 if k % 2 else -1)
            if all(abs(v[i] - a) > width or abs(off - b) >= step * .98 for a, b in placed):
                break
        out[i] = off
        placed.append((v[i], off))
    return out


NAMES = {"Band or mode choice": "Source band or mode\ninstead of broad band", "Spatial context": "Add spatial context", "Handcrafted vs learned": "Learned network instead\nof handcrafted features", "Feature fusion": "Fuse feature domains", "Projection or compression": "Project or compress\nthe input", "Model compression": "Compress the model", "Transformer vs smaller model": "Transformer instead of\na smaller network",
         "Feature selection": "Select a feature subset", "Transfer to new data": "Test on a new day,\nsite or data set"}


def fig_comparisons():
    P = book()["pairs"]
    P = P[P["Points"] & P["Comparison"].isin(NAMES)]
    kinds = sorted(NAMES, key=lambda k: P.loc[P["Comparison"] == k, "Gain"].median())
    fig, ax = plt.subplots(figsize=(SINGLE, 112 * MM))
    fig.subplots_adjust(left=.36, right=.865, top=.925, bottom=.078)
    ax.axvline(0, color="#9aa5ae", lw=.8, zorder=1)
    for i, k in enumerate(kinds):
        v = P.loc[P["Comparison"] == k, "Gain"].astype(float).to_numpy()
        ax.axhline(i - .5, color=GRID, lw=.6, zorder=0)
        off = swarm(v, 2.7, .125)
        off = .09 + off * min(1, .31 / max(np.abs(off).max(), 1e-9))
        ax.scatter(v, i + off, s=12, color=LEARN, edgecolor="white", linewidth=.5, zorder=3, clip_on=False)
        s = by_study(P[P["Comparison"] == k])
        if s["low"] is not None:
            ax.plot([s["low"], s["high"]], [i - .40, i - .40], color=HAND, lw=1.5, zorder=2.6, solid_capstyle="butt")
            for e in (s["low"], s["high"]):
                ax.plot([e, e], [i - .46, i - .34], color=HAND, lw=1.1, zorder=2.6, solid_capstyle="butt")
        ax.scatter([s["median"]], [i - .40], s=24, marker="D", color=HAND, edgecolor="white", linewidth=.6, zorder=3.2)
        ax.text(1.17, i, f"{(v > 0).sum()}/{len(v)}", transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=7.2)
    ax.text(1.17, len(kinds) - .38, "Gains", transform=ax.get_yaxis_transform(), ha="right", va="bottom", fontsize=7, color=TEXT2)
    ax.set_yticks(range(len(kinds)), [NAMES[k] for k in kinds], linespacing=1.0, fontsize=7.1)
    ax.set_ylim(-.5, len(kinds) - .5), ax.set_xlim(-86, 60), ax.set_xticks([-80, -40, 0, 40], ["−80", "−40", "0", "+40"]), ax.grid(axis="x"), ax.spines["left"].set_visible(False)
    ax.set_xlabel("Change in score (percentage points)")
    fig.legend(handles=[Line2D([], [], marker="o", ls="", color=LEARN, mec="white", ms=4.6, label="One comparison"), Line2D([], [], color=HAND, lw=1.5, marker="D", ms=4.6, mec="white", label="Median of studies, 95% interval")], loc="upper left", bbox_to_anchor=(.0, 1.005), ncol=2, handlelength=1.6)
    return save(fig, "comparisons")


# ---------------------------------------------------------------- 8 reduction
HOW = {"ekechukwu2021well": "best single band", "pan2022cable": "forest importance", "chen2023pattern": "PCA",
       "yuan2024intrusion": "PCA", "han2025abnormal": "ANOVA, correlation", "kozmin2025intelligent": "wavelet channel rank",
       "kozmin2025semi": "joint autoencoder", "liu2025rapidb": "VMD spectral scalars", "rodriguez2025automatic": "RFE with XGBoost",
       "almukhametov2026argus": "effect size, overlap", "gkontzis2026hybrid": "PCA", "khan2026event": "consensus of eight",
       "sawi2026rapid": "correlation, SHAP", "zhang2026pipeline": "t-SNE screening", "peng2020distributed": "sparse autoencoder",
       "chien2023automatic": "autoencoder", "yang2023real": "PCA", "rahman2024remote": "ANOVA", "liu2026calstack": "ANOVA, PCA"}


def fig_reduction():
    C = book()["inc"].dropna(subset=["Features Before", "Features After"])
    rows = [(r["Label"], HOW[r["Citation Key"]], r["Features Before"], r["Features After"]) for _, r in C.iterrows()]
    rows.sort(key=lambda r: r[3] / r[2], reverse=True)
    high = 17 + 5.9 * len(rows)                    # millimeters: the legend, the axis and two lines of text per row
    fig, ax = plt.subplots(figsize=(SINGLE, high * MM))
    fig.subplots_adjust(left=.43, right=.895, top=1 - 7.6 / high, bottom=9.2 / high)
    for i, (l, h, b, a) in enumerate(rows):
        ax.plot([a, b], [i, i], color="#b9cfe0", lw=2.4, zorder=2)
        ax.scatter([b], [i], s=24, color="white", edgecolor=TEXT2, linewidth=1, zorder=3)
        ax.scatter([a], [i], s=26, color=LEARN, edgecolor="white", linewidth=.6, zorder=4)
        ax.text(-.02, i + .20, l, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=7.1)
        ax.text(-.02, i - .23, h, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=7, color=TEXT2)
        cut = 100 * (1 - a / b)
        ax.text(1.20, i, f"−{cut:.0f}%" if cut < 99 else f"−{cut:.1f}%", transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=7.2)
    ax.set_xscale("log"), ax.set_xlim(.8, 3e4), ax.set_xticks([1, 10, 100, 1e3, 1e4], ["1", "10", "100", "1,000", "10,000"]), ax.minorticks_off()
    ax.set_ylim(-.6, len(rows) - .4), ax.set_yticks([]), ax.grid(axis="x"), ax.spines["left"].set_visible(False)
    ax.set_xlabel("Number of input values (log scale)")
    fig.legend(handles=[Line2D([], [], marker="o", ls="", mfc="white", mec=TEXT2, ms=5, label="Before"), Line2D([], [], marker="o", ls="", color=LEARN, mec="white", ms=5.4, label="After")], loc="upper left", bbox_to_anchor=(.385, 1.005), ncol=2)
    return save(fig, "reduction")


# ---------------------------------------------------------------- 9 size against accuracy
def fig_size():
    B = book()["bench"]
    B = B[(B["Protocol"] == "Released split")]
    st = {"CNN": (LEARN, "o"), "Transformer": (HAND, "s"), "Other network": (HYBRID, "^"), "Classical": ("white", "D")}
    fig, ax = plt.subplots(figsize=(SINGLE, 78 * MM))
    fig.subplots_adjust(left=.115, right=.975, top=.905, bottom=.13)
    err = lambda r: 100 - r["Accuracy (%)"].astype(float)
    for k, (c, m) in st.items():
        g = B[B["Model Class"] == k]
        ax.scatter(g["Parameters"].astype(float), err(g), s=36 if m != "D" else 26, color=c, marker=m, edgecolor="white" if k != "Classical" else TEXT2, linewidth=.7 if k != "Classical" else 1, zorder=3, label=k)
    lab = {"DAS-NanoNet": (-5, 6, "left"), "DAS-MAE": (5, 5, "center"), "DAStatFormer": (0, -11, "center"), "CNN baseline": (0, -11, "center"), "CNN-KAN": (0, 6, "center"), "Φ-GLMAE": (-5.5, -2, "right"), "ResNet-18": (6, -5.5, "left"), "SE-ResNet": (6, 1, "left"),
           "STFMambaFormer": (5, .5, "left"), "Pure KAN": (-6, -2.5, "right"), "CNN-LSTM": (6, -2.5, "left"), "LSTM": (6, -2.5, "left"), "SVM": (6, -2.5, "left"), "Random forest": (6, -2.5, "left")}
    for _, r in B.iterrows():
        dx, dy, ha = lab[r["Model"]]
        ax.annotate(r["Model"], (float(r["Parameters"]), 100 - float(r["Accuracy (%)"])), xytext=(dx, dy), textcoords="offset points", fontsize=7, ha=ha, color=INK)
    p = B.set_index("Model")["Parameters"].astype(float)
    ax.plot([p["DAS-NanoNet"], p["DAS-MAE"]], [.32, .32], color=TEXT2, lw=.7, ls=(0, (3, 2)), zorder=1.5)
    ax.text(3.2e4, .345, f"same error, {p['DAS-MAE'] / p['DAS-NanoNet']:,.0f} times the size".replace("20,129", "20,000"), fontsize=7, color=TEXT2, ha="center", va="top")
    ax.set_xscale("log"), ax.set_yscale("log"), ax.set_xlim(500, 1.5e8), ax.set_ylim(20, .085), ax.minorticks_off()
    ax.set_yticks([.1, .3, 1, 3, 10], ["0.1", "0.3", "1", "3", "10"])
    ax.set_xticks([1e3, 1e4, 1e5, 1e6, 1e7, 1e8], ["1 k", "10 k", "100 k", "1 M", "10 M", "100 M"]), ax.grid(axis="both")
    ax.set_xlabel("Trainable parameters (log scale)"), ax.set_ylabel("Test error (%, log scale, best at top)"), ax.tick_params(axis="y", labelsize=7, colors=TEXT2)
    fig.legend(loc="upper left", bbox_to_anchor=(.09, 1.005), ncol=4, handletextpad=.2, columnspacing=1.1)
    return save(fig, "size")


# ---------------------------------------------------------------- 10 leakage and transfer
def fig_generalization():
    d = book()
    B, P = d["bench"], d["pairs"]
    fig = plt.figure(figsize=(DOUBLE, 72 * MM))
    ax = fig.add_axes([.112, .13, .295, .68])
    T = B[(B["Protocol"] == "Blocked split") & B["Published Accuracy (%)"].notna()]
    L = P[(P["Comparison"] == "Split protocol") & P["Data or Model"].str.startswith("Tomasov")]
    rnd = {r["Data or Model"].replace("Tomasov ", ""): r["Value To"] for _, r in L.iterrows()}
    rows = sorted(((r["Model"].replace(" (dense 1024)", ""), float(r["Published Accuracy (%)"]), rnd[r["Model"].replace(" (dense 1024)", "")], float(r["Accuracy (%)"])) for _, r in T.iterrows()), key=lambda r: r[3])
    for i, (m, p, q, b) in enumerate(rows):
        ax.plot([min(p, q, b), max(p, q, b)], [i, i], color="#d5dbe0", lw=2, zorder=2)
        ax.scatter([p], [i], s=26, color="white", edgecolor=TEXT2, linewidth=1, zorder=3)
        ax.scatter([q], [i], s=26, color=HAND, edgecolor="white", linewidth=.6, zorder=4, marker="s")
        ax.scatter([b], [i], s=30, color=LEARN, edgecolor="white", linewidth=.6, zorder=5)
        ax.text(b - 1.5, i, r1(b), ha="right", va="center", fontsize=7)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows]), ax.set_ylim(-.6, len(rows) - .4), ax.set_xlim(47, 102), ax.set_xticks([50, 60, 70, 80, 90, 100]), ax.grid(axis="x"), ax.spines["left"].set_visible(False)
    ax.set_xlabel("Accuracy (%)"), ax.set_title("(a) Same model, three test protocols", pad=21)
    ax.legend(handles=[Line2D([], [], marker="o", ls="", mfc="white", mec=TEXT2, ms=5, label="Published"), Line2D([], [], marker="s", ls="", color=HAND, mec="white", ms=5, label="Random split"), Line2D([], [], marker="o", ls="", color=LEARN, mec="white", ms=5.4, label="Blocked split")],
              loc="lower left", bbox_to_anchor=(-.03, 1.0), ncol=3, borderpad=.2)
    ax = fig.add_axes([.745, .13, .200, .68])
    I = d["inc"].set_index("Study ID")["Label"]
    T = P[(P["Comparison"] == "Transfer to new data") & (P["Citation Key"] != TWELVE)]
    name = {"One week later": "one week later", "One week later, other CNN": "one week later, other CNN", "Next day": "next day", "Second site, no distillation": "second site", "Second site, distilled": "second site, distilled", "Other site": "other site", "Other array": "other array",
            "Later dates": "date left out", "Other recordings": "recording left out", "Other system": "other data, 4 classes", "Other task": "other task"}
    rows = sorted(((I[r["Study ID"]], name[r["Data or Model"]], float(r["Value From"]), float(r["Value To"])) for _, r in T.iterrows()), key=lambda r: r[2] - r[3], reverse=True)
    for i, (l, t, a, b) in enumerate(rows):
        ax.plot([a, b], [i, i], color="#b9cfe0", lw=2, zorder=2)
        ax.scatter([a], [i], s=22, color="white", edgecolor=TEXT2, linewidth=1, zorder=3)
        ax.scatter([b], [i], s=26, color=LEARN, edgecolor="white", linewidth=.6, zorder=4)
        ax.text(1.19, i, "−" + r1(a - b), transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=7)
        ax.text(-.02, i, f"{l}, {t}", transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=7)
    ax.set_yticks([]), ax.set_ylim(-.6, len(rows) - .4), ax.set_xlim(0, 103), ax.set_xticks([0, 25, 50, 75, 100]), ax.grid(axis="x"), ax.spines["left"].set_visible(False)
    ax.set_xlabel("Score (%)")
    ax.set_title("(b) Same model, familiar and new data", pad=21, x=-1.30)
    ax.legend(handles=[Line2D([], [], marker="o", ls="", mfc="white", mec=TEXT2, ms=5, label="Familiar data"), Line2D([], [], marker="o", ls="", color=LEARN, mec="white", ms=5.4, label="New data")], loc="lower left", bbox_to_anchor=(-.05, 1.0), ncol=2, borderpad=.2)
    return save(fig, "generalization")


# ---------------------------------------------------------------- twelve networks at home and elsewhere
TWELVE = "rahaman2026deep"


def fig_secondsite():
    P = book()["pairs"]
    T = P[(P["Comparison"] == "Transfer to new data") & (P["Citation Key"] == TWELVE)]
    rows = sorted(((r["Data or Model"].split(", ", 1)[1], float(r["Value From"]), float(r["Value To"])) for _, r in T.iterrows()), key=lambda r: r[2])
    fig, ax = plt.subplots(figsize=(SINGLE, 70 * MM))
    fig.subplots_adjust(left=.395, right=.90, top=.90, bottom=.135)
    ax.axvline(50, color="#9aa5ae", lw=.8, ls=(0, (3, 2)), zorder=1)
    for i, (l, a, b) in enumerate(rows):
        ax.plot([a, b], [i, i], color="#b9cfe0", lw=2, zorder=2)
        ax.scatter([a], [i], s=22, color="white", edgecolor=TEXT2, linewidth=1, zorder=3)
        ax.scatter([b], [i], s=26, color=LEARN, edgecolor="white", linewidth=.6, zorder=4)
        ax.text(1.13, i, r1(b), transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=7)
    ax.text(51, 5.5, "guessing", fontsize=7, color=TEXT2, ha="left", va="center")
    ax.set_yticks(range(len(rows)), [l[0].upper() + l[1:] for l, _, _ in rows], fontsize=7.1), ax.set_ylim(-.6, len(rows) - .4)
    ax.set_xlim(46, 102), ax.set_xticks([50, 60, 70, 80, 90, 100]), ax.grid(axis="x"), ax.spines["left"].set_visible(False)
    ax.set_xlabel("Balanced accuracy (%)")
    fig.legend(handles=[Line2D([], [], marker="o", ls="", mfc="white", mec=TEXT2, ms=5, label="Site of the training data"), Line2D([], [], marker="o", ls="", color=LEARN, mec="white", ms=5.4, label="Second site")], loc="upper left", bbox_to_anchor=(.30, 1.005), ncol=2)
    return save(fig, "second-site")


# ---------------------------------------------------------------- 11 validation and openness
def fig_validation():
    C = book()["inc"]
    yrs = list(range(2020, 2027))
    fig, axs = plt.subplots(2, 1, figsize=(SINGLE, 98 * MM), sharex=True)
    fig.subplots_adjust(left=.075, right=.985, top=.865, bottom=.06, hspace=.62)
    sets = [("Validation Level", [("Level 1: random or unspecified split", "#c5ced6", "Random or unclear"), ("Level 2: separate recordings, events or times", "#4f93c4", "Separate recordings"), ("Level 3: new day, site, array or data set", DARK, "New day, site or data")], "a", "How the main result was tested"),
            ("Dataset Availability", [("Not stated", "#c5ced6", "Not stated"), ("Not available", "#93a1ad", "Not shared"), ("On request", "#4f93c4", "On request"), ("Public", DARK, "Public")], "b", "Whether the data can be obtained")]
    for ax, (col, parts, l, title) in zip(axs, sets):
        base = np.zeros(7)
        for k, c, lab in parts:
            v = np.array([((C["Year"] == y) & (C[col] == k)).sum() for y in yrs])
            ax.bar(yrs, v, .66, bottom=base, color=c, label=lab, **WHITE)
            for x, b, n in zip(yrs, base, v):
                if n >= 4:
                    ax.text(x, b + n / 2, n, ha="center", va="center", fontsize=7, color=INK if c == "#c5ced6" else "white")
            base += v
        ax.set_xticks(yrs), ax.set_ylim(0, max(31.5, 1.03 * base.max())), ax.set_yticks(range(0, int(base.max()) + 1, 10)), ax.grid(axis="y"), ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", labelsize=7, colors=TEXT2), ax.tick_params(axis="x", labelbottom=True)
        ax.set_title(f"({l}) {title}", pad=20)
        ax.legend(loc="lower left", bbox_to_anchor=(-.03, 1.0), ncol=4, columnspacing=.9, borderpad=0.2, fontsize=7)
    return save(fig, "validation")


# ---------------------------------------------------------------- 12 decision framework
def fig_framework():
    W, H = 181.9, 80
    fig, ax = canvas(W, H)
    steps = [("1", "Fix the band", "Take the pass band from\nthe source physics.\nFilter and decimate."),
             ("2", "Split first", "Hold out recordings,\ndays or sites before any\nfeature is computed."),
             ("3", "Start small", "Twelve features: band\nenergies, envelope and\nneighboring channels."),
             ("4", "Add on proof", "Add one conditional family\nat a time. Keep it only if\nthe held-out score rises."),
             ("5", "Select", "Rank in the training folds\nwith several methods.\nKeep what is stable.")]
    w, gap, y, h = 33.2, 3.7, 52.5, 26.5
    for i, (n, t, s) in enumerate(steps):
        x = .5 + i * (w + gap)
        box(ax, x, y, w, h, fc=PANEL, ec="#cfd9e2", r=1.6)
        ax.add_patch(Circle((x + 5.2, y + h - 6), 3.1, fc=ACCESS, ec="none", zorder=4))
        ax.text(x + 5.2, y + h - 6.1, n, color="white", fontsize=8.2, fontweight="bold", ha="center", va="center", zorder=5)
        ax.text(x + 9.8, y + h - 6, t, fontsize=8.2, fontweight="bold", va="center")
        ax.text(x + 2.6, y + h - 12.2, s, fontsize=7, color=TEXT2, va="top", linespacing=1.38)
        if i < 4:
            arrow(ax, (x + w + .3, y + h / 2), (x + w + gap - .3, y + h / 2), color=ACCESS, lw=1.2, size=7)
    xm = .5 + 4 * (w + gap) + w / 2
    # decision row, read from right to left
    cy = 28

    def diamond(cx, t, rw=20.5, rh=12.5):
        ax.add_patch(Polygon([(cx - rw, cy), (cx, cy + rh), (cx + rw, cy), (cx, cy - rh)], closed=True, fc="white", ec=ACCESS, lw=1, zorder=3))
        ax.text(cx, cy, t, fontsize=7, ha="center", va="center", linespacing=1.25, zorder=4)

    d1, d2 = 161, 103.5
    arrow(ax, (d1, y), (d1, cy + 12.8), color=ACCESS, lw=1.2, size=7)
    diamond(d1, "Trees or SVM on the\nselected features meet\nthe target?")
    diamond(d2, "Compact CNN on raw\ndata meets the target\non held-out data?")
    arrow(ax, (d1 - 20.8, cy), (d2 + 20.8, cy), color=ACCESS, lw=1.2, size=7)
    ax.text((d1 + d2) / 2, cy + 2, "no", fontsize=7, color=TEXT2, ha="center")
    ax.text(d1 + 1.6, cy - 14.6, "yes", fontsize=7, color=TEXT2)
    ax.text(d2 + 1.6, cy - 14.6, "yes", fontsize=7, color=TEXT2)
    arrow(ax, (d1, cy - 12.8), (d1, 11.3), color=ACCESS, lw=1.2, size=7)
    arrow(ax, (d2, cy - 12.8), (d2, 11.3), color=ACCESS, lw=1.2, size=7)
    box(ax, d1 - 19.8, 1, 39.6, 10, fc=KEEP, ec=KEEP, r=1.2)
    ax.text(d1, 6, "Use the feature model.\nIt is small and easy to explain.", color="white", fontsize=7, ha="center", va="center", linespacing=1.25)
    box(ax, d2 - 22, 1, 44, 10, fc=KEEP, ec=KEEP, r=1.2)
    ax.text(d2, 6, "Use the compact network, then\nprune or distill it for the device.", color="white", fontsize=7, ha="center", va="center", linespacing=1.25)
    arrow(ax, (d2 - 20.8, cy), (55.3, cy), color=ACCESS, lw=1.2, size=7)
    ax.text((d2 - 20.8 + 55.3) / 2, cy + 2, "no", fontsize=7, color=TEXT2, ha="center")
    box(ax, .5, 14, 54.5, 28, fc="#fdf6e6", ec=COND, r=1.4)
    ax.text(3.6, 37.6, "Transformer or foundation model", fontsize=7.8, fontweight="bold", va="center")
    ax.text(3.6, 33.6, "Only with a clear reason:", fontsize=7, color=TEXT2, va="center")
    for i, t in enumerate(("a large unlabeled archive to pre-train on", "long-range context across time or fiber", "a measured gain on new days or sites", "a latency budget that allows it")):
        ax.add_patch(Circle((4.6, 29.4 - i * 3.9), .55, fc=COND, ec="none", zorder=4))
        ax.text(6.6, 29.4 - i * 3.9, t, fontsize=7, va="center")
    ax.text(.5, 6, "Report for every model: held-out unit, class counts,\nfeature count, parameters, latency and false alarms.", fontsize=7, color=TEXT2, va="center", linespacing=1.35)
    return save(fig, "framework")


FIGS = {f.__name__[4:]: f for f in (fig_pipeline, fig_prisma, fig_landscape, fig_sunburst, fig_taxonomy, fig_evidencemap, fig_scorecard, fig_bands, fig_comparisons, fig_reduction, fig_size, fig_generalization, fig_secondsite, fig_validation, fig_framework)}


def run(name):
    return FIGS[name]()


if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if not a.startswith("-")] or list(FIGS)
    bad = [w for w in want if w not in FIGS]
    if bad:
        sys.exit(f"Unknown figure: {', '.join(bad)}. Choose from: {', '.join(FIGS)}")
    if len(want) == 1:
        print(run(want[0]))
    else:
        with ProcessPoolExecutor(4) as ex:
            print("Drew " + ", ".join(ex.map(run, want)))
