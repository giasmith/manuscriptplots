# ManuscriptPlots

A lightweight Matplotlib toolkit for producing consistent, publication-oriented scientific figures. Designed for researchers who want to focus on their analysis rather than formatting each plot.

ManuscriptPlots provides manuscript column widths, serif typography, print-friendly comparison plots, subplot labels, and vector/raster export without replacing Matplotlib. It is independent and not an official package of any publisher.

## Install

Install directly from the repository while the first PyPI release is being prepared:

    python -m pip install git+https://github.com/giasmith/manuscriptplots.git

Once a release reaches PyPI, install or upgrade with:

    python -m pip install -U manuscriptplots

Requires Python 3.10+, Matplotlib and NumPy.

## Quick start

    import manuscriptplots as mp
    import matplotlib.pyplot as plt

    # Illustrative values, not measurements from an experiment.
    with mp.style() as font:
        fig, ax = mp.subplots(column="single", height=2.2)
        mp.line_series(ax, [1, 2, 3], {
            "Method A": [0.70, 0.82, 0.88],
            "Method B": [0.65, 0.77, 0.83],
        })
        ax.set(xlabel="Epoch", ylabel="Validation F1", ylim=(0, 1))
        mp.save(fig, "figures/validation", overwrite=True)
        plt.show()

Use the temporary style context to preserve global settings. Or call mp.use() once at the start of a notebook to enable global styling.

## API

| Function | Purpose |
|---|---|
| style(), use(), rc() | Scoped or global Matplotlib settings |
| font_family() | Select an installed serif font |
| figure_size(), subplots() | Single/double-column or custom dimensions |
| line_series() | Multiple line series with distinct markers and line styles |
| grouped_bars() | Grouped comparison charts with hatching |
| learning_curves() | Training and validation diagnostic panels |
| panel_labels() | Numbered/labeled subplot panels |
| heatmap() | Annotated matrices |
| confidence_band() | Plot supplied uncertainty bounds |
| save() | PDF, PNG, SVG, EPS or TIFF export |

See [examples/gallery.py](examples/gallery.py) for learning curves, model comparison and uncertainty examples. Run it from the project root after installing the package.

## Publication details

- Default figure widths: 3.5 in (single) and 7.16 in (double), configurable.
- Times New Roman preferred; if unavailable, Liberation Serif, Nimbus Roman, or DejaVu Serif is selected. No proprietary fonts are distributed. Supply an authorized local font with font_path or set require_times=True to fail rather than substitute.
- Grayscale markers/hatching and an optional colorblind-conscious palette support print-friendly figures.
- Default raster export: 300 DPI, configurable to 600 DPI or more. Vector output is available as PDF or SVG. Embedded images remain raster.
- The confidence band helper plots bounds supplied by the caller; it does not estimate intervals.

These choices are starting points, not a guarantee of compliance with a particular journal. Always inspect the final figure at its printed size and follow the publisher's current artwork instructions.

## Development

    python -m pip install -e .
    python -m unittest discover -s tests -v

See [CONTRIBUTING.md](CONTRIBUTING.md) and [RELEASING.md](RELEASING.md) for the maintenance workflow. Report bugs and propose improvements using GitHub Issues.

## License

MIT, copyright Gia Smith. See [LICENSE](LICENSE).
