"""Draw the Zipf figure from derived/zipf/results.json.   python analysis/zipf_figure.py <data folder>"""
import json, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np

R = {r["name"]: r for r in json.load(open(Path(sys.argv[1]) / "derived/zipf/results.json"))}
BLUE, ORANGE, INK, GREY = "#2a78d6", "#eb6834", "#0b0b0b", "#8a8984"
PANELS = [("10 expert types", "expert types", "English, 10 commonest words only", "English, 10 commonest words"),
          ("90 expert sub-types", "expert sub-types (90)", "English, 90 commonest words only", "English, 90 commonest words"),
          ("1,000 automatic clusters", "all years | linkage 1000 | whistles", "all years | linkage 1000 | random cloud", "Random noise, clustered the same way")]
plt.rcParams.update({"font.family": "Helvetica", "font.size": 10, "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": "#c9c8c2"})
fig, ax = plt.subplots(1, 3, figsize=(13, 4.9), facecolor="#fcfcfb")
for x, (title, a, b, lab) in zip(ax, PANELS):
    for k, c, l, m in ((a, BLUE, "Dolphin whistles", "o"), (b, ORANGE, lab, "s")):
        n = np.array(R[k]["counts"]); x.plot(np.arange(1, len(n) + 1), n / n.sum() * 100, m, color=c, ms=5 if len(n) < 500 else 2.5, mec="#fcfcfb", mew=.4 if len(n) < 500 else 0, label=l)
    r = np.arange(1, R[a]["K"] + 1); p = r ** -R[a]["zipf_a"]; x.plot(r, p / p.sum() * 100, color=GREY, lw=2, label="Best Zipf fit to the whistles", zorder=0)
    x.set(xscale="log", yscale="log", xlabel="Rank (1 = most common)", facecolor="#fcfcfb"); x.set_title(title, loc="left", fontweight="bold")
    x.grid(color="#e8e7e2", lw=.6); x.set_axisbelow(True); x.spines[["top", "right"]].set_visible(False); x.tick_params(colors="#52514e", which="both", length=0)
    x.yaxis.set_major_formatter(lambda v, _: f"{v:g}%"); x.xaxis.set_major_formatter(lambda v, _: f"{v:,.0f}"); x.legend(frameon=False, loc="lower left", fontsize=8.5)
ax[0].set_ylabel("Share of all sounds"); ax[0].set_xticks([1, 2, 3, 5, 10]); ax[0].minorticks_off()
fig.suptitle("Whistle counts fall away from Zipf's straight line", x=.01, ha="left", fontsize=14, fontweight="bold"); fig.tight_layout()
fig.savefig(Path(__file__).parent / "figures/zipf.png", dpi=150)
