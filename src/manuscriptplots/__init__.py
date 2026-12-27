"""Publication-oriented plotting helpers for scientific manuscripts."""
from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from collections.abc import Mapping, Sequence
import warnings
import matplotlib as mpl
from matplotlib import font_manager
import matplotlib.pyplot as plt
import numpy as np

__version__ = "0.1.0"
WIDTHS = {"single": 3.5, "double": 7.16}
COLORS = ("#202020", "#666666", "#9b9b9b", "#dddddd")
COLORBLIND = ("#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9")
MARKERS = ("o", "s", "^", "D", "v", "P", "X")
LINESTYLES = ("-", "--", "-.", ":")
HATCHES = ("", "///", "\\\\\\", "xx", "...", "++", "oo")

def font_family(*, font_path=None, require_times=False):
    """Return selected local font. Optional font_path must be a licensed local font."""
    if font_path is not None:
        path = Path(font_path).expanduser()
        if not path.is_file():
            raise FileNotFoundError(path)
        font_manager.fontManager.addfont(str(path))
        family = font_manager.FontProperties(fname=str(path)).get_name()
        if require_times and family != "Times New Roman":
            raise ValueError("The supplied font is not Times New Roman.")
        return family
    installed = {f.name for f in font_manager.fontManager.ttflist}
    if "Times New Roman" in installed:
        return "Times New Roman"
    if require_times:
        raise RuntimeError("Times New Roman is not installed; supply a licensed font_path.")
    return next((f for f in ("Liberation Serif", "Nimbus Roman", "DejaVu Serif") if f in installed), "DejaVu Serif")

def rc(*, font_path=None, require_times=False, color=False, font_size=8.5):
    """Create an explicit rcParams dictionary (does not mutate global configuration)."""
    if font_size <= 0:
        raise ValueError("font_size must be positive")
    family = font_family(font_path=font_path, require_times=require_times)
    return {
        "font.family": family, "font.size": font_size,
        "axes.labelsize": font_size + .5, "axes.titlesize": font_size + .5,
        "xtick.labelsize": font_size - .5, "ytick.labelsize": font_size - .5,
        "legend.fontsize": font_size - .5, "axes.linewidth": .65,
        "lines.linewidth": 1.25, "lines.markersize": 4.0,
        "axes.spines.top": False, "axes.spines.right": False,
        "xtick.direction": "out", "ytick.direction": "out",
        "xtick.major.width": .6, "ytick.major.width": .6,
        "axes.prop_cycle": mpl.cycler(color=list(COLORBLIND if color else COLORS)),
        "legend.frameon": False, "figure.facecolor": "white",
        "axes.facecolor": "white", "savefig.facecolor": "white",
        "savefig.dpi": 300, "pdf.fonttype": 42, "ps.fonttype": 42,
        "svg.fonttype": "none", "mathtext.fontset": "stix",
        "axes.unicode_minus": True,
    }

def use(**kwargs):
    """Opt in to global styling for a notebook or script; returns selected font."""
    settings = rc(**kwargs)
    mpl.rcParams.update(settings)
    return settings["font.family"]

@contextmanager
def style(**kwargs):
    """Temporary plotting style; restores previous Matplotlib settings on exit."""
    settings = rc(**kwargs)
    with mpl.rc_context(settings):
        yield settings["font.family"]

def figure_size(column="single", *, height=None, aspect=0.65):
    """Return (width,height) in inches. A numeric width may also be supplied."""
    if isinstance(column, str):
        if column not in WIDTHS:
            raise ValueError("column must be 'single', 'double', or a numeric width in inches")
        width = WIDTHS[column]
    else:
        width = float(column)
    height = float(height if height is not None else width * aspect)
    if not np.isfinite([width, height]).all() or width <= 0 or height <= 0:
        raise ValueError("figure dimensions must be positive and finite")
    return width, height

def subplots(nrows=1, ncols=1, *, column="single", height=None, aspect=.65, **kwargs):
    """Matplotlib subplots at manuscript dimensions; use with style() or use()."""
    kwargs.setdefault("layout", "constrained")
    return plt.subplots(nrows, ncols, figsize=figure_size(column, height=height, aspect=aspect), **kwargs)

def panel_labels(axes, labels=None, *, x=0, y=1.055, fontsize=None, **kwargs):
    """Add (a), (b), ... labels to axes in row-major order."""
    flat = np.asarray(axes, dtype=object).ravel()
    labels = list(labels) if labels is not None else [f"({chr(97+i)})" if i<26 else f"({i+1})" for i in range(len(flat))]
    if len(labels) != len(flat):
        raise ValueError("Provide one label per axis")
    opts = dict(ha="left", va="bottom", fontweight="normal")
    if fontsize is not None:
        opts["fontsize"] = fontsize
    opts.update(kwargs)
    return [ax.text(x, y, label, transform=ax.transAxes, **opts) for ax,label in zip(flat, labels)]

def line_series(ax, x, series: Mapping, *, color=False, markers=True, legend=True, **kwargs):
    """Plot named series with distinct grayscale/color, marker and line combinations."""
    x = np.asarray(x)
    if x.ndim != 1 or not len(x) or not series:
        raise ValueError("x must be nonempty, one-dimensional and series must not be empty")
    palette = COLORBLIND if color else ("#111111", "#555555", "#888888", "#333333")
    artists = []
    for i, (name, y) in enumerate(series.items()):
        y = np.asarray(y)
        if y.shape != x.shape:
            raise ValueError(f"Series {name!r} must have shape {x.shape}")
        props = dict(color=palette[i % len(palette)], linestyle=LINESTYLES[i % len(LINESTYLES)],
                     marker=MARKERS[i % len(MARKERS)] if markers else None,
                     markerfacecolor="white", label=str(name))
        props.update(kwargs)
        artists.extend(ax.plot(x, y, **props))
    if legend and len(series) > 1:
        ax.legend()
    return artists

def grouped_bars(ax, categories: Sequence, series: Mapping, *, color=False, annotate=False,
                 fmt="%.3f", legend=True, width=.8, **kwargs):
    """Grouped bars with hatch patterns; all series must match category count."""
    x = np.arange(len(categories))
    if not len(x) or not series or not 0 < width <= 1:
        raise ValueError("Provide categories and series, with 0 < width <= 1")
    m = len(series)
    containers = []
    for i, (name, vals) in enumerate(series.items()):
        vals = np.asarray(vals, dtype=float)
        if vals.shape != x.shape:
            raise ValueError(f"Series {name!r} must have shape {x.shape}")
        opts = dict(color=COLORBLIND[i % len(COLORBLIND)] if color else ("#444444" if i==0 else "white"),
                    edgecolor="black", linewidth=.65, hatch=HATCHES[i % len(HATCHES)], label=str(name))
        opts.update(kwargs)
        b = ax.bar(x + (i-(m-1)/2)*width/m, vals, width=width/m*.94, **opts)
        if annotate:
            ax.bar_label(b, fmt=fmt, padding=2, fontsize=mpl.rcParams["font.size"]-.5)
        containers.append(b)
    ax.set_xticks(x, categories)
    if legend and m > 1:
        ax.legend()
    return containers

def learning_curves(epochs, loss, validation, *, validation_label="Validation F1",
                    loss_label="Training loss", validation_percent=False):
    """Two-panel training loss and validation score plot; does not invent missing metrics."""
    epochs = np.asarray(epochs)
    loss = np.asarray(loss, dtype=float)
    validation = np.asarray(validation, dtype=float)
    if epochs.ndim != 1 or not len(epochs) or epochs.shape != loss.shape or epochs.shape != validation.shape:
        raise ValueError("epochs, loss and validation must be equally sized one-dimensional arrays")
    fig, axes = subplots(1, 2, column="double", height=2.25)
    line_series(axes[0], epochs, {loss_label: loss}, legend=False)
    line_series(axes[1], epochs, {validation_label: validation*100 if validation_percent else validation}, legend=False,
                linestyle="--", marker="s")
    for ax in axes:
        ax.set_xlabel("Epoch"); ax.set_xticks(epochs)
        ax.grid(axis="y", color="#d0d0d0", linewidth=.45)
    axes[0].set_ylabel(loss_label)
    axes[1].set_ylabel(validation_label + (" (%)" if validation_percent else ""))
    panel_labels(axes)
    return fig, axes

def heatmap(ax, matrix, *, row_labels=None, col_labels=None, annotate=True, fmt=".2f",
            cmap="viridis", colorbar=True, **kwargs):
    """Annotated heatmap (e.g. confusion matrix or model ablation table)."""
    a = np.asarray(matrix, dtype=float)
    if a.ndim != 2 or not a.size or not np.isfinite(a).any():
        raise ValueError("matrix must be a nonempty 2D array containing finite values")
    im = ax.imshow(a, cmap=cmap, **kwargs)
    if row_labels is not None:
        if len(row_labels) != a.shape[0]: raise ValueError("row_labels length mismatch")
        ax.set_yticks(range(a.shape[0]), row_labels)
    if col_labels is not None:
        if len(col_labels) != a.shape[1]: raise ValueError("col_labels length mismatch")
        ax.set_xticks(range(a.shape[1]), col_labels)
    if annotate:
        for r,c in np.ndindex(a.shape):
            v=a[r,c]
            if not np.isfinite(v): continue
            rgba=im.cmap(im.norm(v))
            luminance=.2126*rgba[0]+.7152*rgba[1]+.0722*rgba[2]
            ax.text(c,r,format(v,fmt),ha="center",va="center",color="black" if luminance>.53 else "white",
                    fontsize=mpl.rcParams["font.size"]-.5)
    if colorbar: ax.figure.colorbar(im,ax=ax,shrink=.85)
    return im

def confidence_band(ax, x, lower, upper, *, color="#888888", alpha=.22, **kwargs):
    """Plot user-supplied uncertainty bounds; does not estimate confidence intervals."""
    x,lo,hi = (np.asarray(v, dtype=float) for v in (x,lower,upper))
    if x.ndim != 1 or x.shape != lo.shape or x.shape != hi.shape or np.any(lo>hi):
        raise ValueError("x, lower, upper must match, with lower <= upper")
    return ax.fill_between(x,lo,hi,color=color,alpha=alpha,linewidth=0,**kwargs)

def save(fig, path, *, formats=("pdf","png"), dpi=300, overwrite=False):
    """Export vector PDF/SVG and raster PNG at the figure's exact physical dimensions."""
    path=Path(path).expanduser()
    if isinstance(formats,str): formats=(formats,)
    formats=tuple(str(f).lower().lstrip(".") for f in formats)
    if not formats or any(f not in ("pdf","png","svg","eps","tiff") for f in formats):
        raise ValueError("formats must contain PDF, PNG, SVG, EPS or TIFF")
    if path.suffix.lower().lstrip(".") in ("pdf","png","svg","eps","tiff"):
        path=path.with_suffix("")
    paths=[Path(str(path)+"."+f) for f in formats]
    if not overwrite and any(p.exists() for p in paths):
        raise FileExistsError("Output exists; pass overwrite=True to replace it")
    if dpi <= 0: raise ValueError("dpi must be positive")
    path.parent.mkdir(parents=True,exist_ok=True)
    for p in paths:
        fig.savefig(p,dpi=dpi,facecolor="white",bbox_inches=None)
    return paths
