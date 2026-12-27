"""Illustrative data only: examples of the plotting API, not experimental results."""
import manuscriptplots as mp
import matplotlib.pyplot as plt

with mp.style():
    fig, axes = mp.learning_curves([1, 2, 3], [.50, .35, .30], [.70, .82, .88],
                                  validation_label="Validation F1")
    mp.save(fig, "figures/learning_curves", overwrite=True)
    fig, ax = mp.subplots()
    mp.grouped_bars(ax, ["F1", "AP"], {"Model A": [.88, .75], "Model B": [.83, .70]})
    ax.set(ylabel="Score", ylim=(0, 1.1))
    mp.save(fig, "figures/model_comparison", overwrite=True)
    fig, ax = mp.subplots()
    mp.line_series(ax, [1, 2, 3], {"Illustrative estimate": [.4, .5, .6]})
    mp.confidence_band(ax, [1, 2, 3], [.3, .4, .5], [.5, .6, .7])
    ax.set(xlabel="Step", ylabel="Illustrative estimate")
    mp.save(fig, "figures/uncertainty", overwrite=True)
    plt.show()
