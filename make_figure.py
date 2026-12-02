import matplotlib
matplotlib.use("Agg")           # no GUI needed; writes straight to file
import matplotlib.pyplot as plt

ARCHS = ["laser", "net", "ion", "detox"]
DENSITIES = ["0.05", "0.30", "0.60"]
WIDTH = 0.25
X = range(len(ARCHS))

# ---- your 30-catalog results: [laser, net, ion, detox] ----
A_mass     = {"0.05": [0.3, 8.5, 277.9, 216.8],
              "0.30": [0.2, 40.9, 1385.3, 1192.8],
              "0.60": [0.1, 74.2, 2559.6, 2343.3]}
A_mass_sd  = {"0.05": [0.0, 5.6, 86.5, 76.6],
              "0.30": [0.0, 40.5, 183.7, 206.3],
              "0.60": [0.0, 67.3, 448.9, 452.0]}

A_obj      = {"0.05": [0.90, 0.03, 0.09, 0.97],
              "0.30": [0.72, 0.09, 0.46, 1.06],
              "0.60": [0.47, 0.16, 0.89, 1.24]}
A_obj_sd   = {"0.05": [0.04, 0.01, 0.02, 0.05],
              "0.30": [0.03, 0.06, 0.06, 0.05],
              "0.60": [0.03, 0.10, 0.13, 0.12]}

B_mass     = {"0.05": [0.4, 15.1, 467.8, 137.4],
              "0.30": [0.3, 54.9, 2202.7, 760.6],
              "0.60": [0.2, 89.4, 4202.0, 1558.0]}
B_mass_sd  = {"0.05": [0.0, 10.0, 102.5, 31.0],
              "0.30": [0.0, 42.6, 426.4, 185.0],
              "0.60": [0.0, 94.9, 798.3, 342.7]}

B_obj      = {"0.05": [1.46, 0.05, 0.16, 0.64],
              "0.30": [1.17, 0.13, 0.77, 0.71],
              "0.60": [0.76, 0.21, 1.41, 0.80]}
B_obj_sd   = {"0.05": [0.05, 0.02, 0.03, 0.03],
              "0.30": [0.04, 0.08, 0.13, 0.06],
              "0.60": [0.04, 0.15, 0.27, 0.10]}


def panel(ax, data, err, title, ylabel, log=False):
    for i, d in enumerate(DENSITIES):
        offsets = [pos + (i - 1) * WIDTH for pos in X]
        ax.bar(offsets, data[d], WIDTH,
               yerr=err[d], capsize=2,
               label="catalog fraction " + d)
    ax.set_xticks(list(X))
    ax.set_xticklabels(ARCHS)
    ax.set_title(title, fontsize=10)
    ax.set_ylabel(ylabel, fontsize=9)
    if log:
        ax.set_yscale("log")


fig, axes = plt.subplots(2, 2, figsize=(9, 6.5))

panel(axes[0][0], A_mass, A_mass_sd, "Part A — equal Dv",
      "mass removed per mission (kg)", log=True)
panel(axes[0][1], B_mass, B_mass_sd, "Part B — equal launch mass",
      "mass removed per mission (kg)", log=True)
panel(axes[1][0], A_obj, A_obj_sd, "Part A — equal Dv",
      "objects removed per mission")
panel(axes[1][1], B_obj, B_obj_sd, "Part B — equal launch mass",
      "objects removed per mission")

# one shared legend instead of four
handles, labels = axes[0][0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=3, fontsize=9)

fig.tight_layout(rect=[0, 0.06, 1, 1])   # leave room for the legend
fig.savefig("fig2_regime_map.png", dpi=300, bbox_inches="tight")
print("written: fig2_regime_map.png")
