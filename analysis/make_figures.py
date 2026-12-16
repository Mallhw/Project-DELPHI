"""Figures for FINDINGS.md. Numbers are copied from the scripts named in each title's section."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pathlib
O = pathlib.Path(__file__).parent / "figures"; BLUE, GREY, INK = "#2a78d6", "#b9b8b2", "#333331"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "axes.edgecolor": GREY})


def pairs(ax, names, real, chance, fmt, xl):
    for i, (r, c) in enumerate(zip(real, chance)):
        ax.barh(i - .19, r, .34, color=BLUE, label="real" if i == 0 else None); ax.barh(i + .19, c, .34, color=GREY, label="expected by chance" if i == 0 else None)
        ax.text(r, i - .19, " " + fmt.format(r), va="center", fontsize=10); ax.text(c, i + .19, " " + fmt.format(c), va="center", fontsize=10)
    ax.set_yticks(range(len(names)), names); ax.invert_yaxis(); ax.set_xlabel(xl); ax.tick_params(length=0); ax.legend(frameon=False, loc="lower right")


f, a = plt.subplots(figsize=(8, 4.2)); pairs(a, ["Dana + Neo", "Luna + Nikita", "Neo + Nikita", "Luna + Neo", "Luna + Dana"], [148, 45, 18, 19, 2], [28.4, 51.0, 27.4, 79.1, 8.3], "{:.0f}", "neighbouring pairs (unmistakable whistles only)")
a.set_title("The Dana whistle sits next to the Neo whistle 5x more than chance", loc="left", fontsize=12); a.set_xlim(0, 170); plt.tight_layout(); plt.savefig(O / "dana_neo.png", dpi=130); plt.close()
f, a = plt.subplots(figsize=(8, 4.6)); pairs(a, ["NSW_1, 2019-20", "NSW_1, 2021", "NSW_1, 2023-24", "Luna, 2019-20", "Luna, 2021", "Luna, 2023-24"], [66, 79, 75, 15, 2, 5], [41, 31, 35, 14, 3, 6], "{:.0f}%", "% of whistles with a burst right before them")
a.set_title("A burst comes right before NSW_1, not before Luna's whistle\n(unlabelled audio; NSW_1 n = 38, 56, 12)", loc="left", fontsize=12); a.set_xlim(0, 100); plt.tight_layout(); plt.savefig(O / "burst.png", dpi=130); plt.close()
D = {2: [.60, .65], 3: [.60, .61, .74], 4: [.58, .58, .60, .73], 5: [.55, .55, .58, .59, .69], 6: [.53, .53, .55, .56, .57, .64]}
f, ax = plt.subplots(1, 5, figsize=(11, 3.2), sharey=True)
for a, (n, v) in zip(ax, D.items()):
    a.bar(range(1, n + 1), v, .7, color=[GREY] * (n - 1) + [BLUE]); a.set_title(f"series of {n}", fontsize=11); a.set_xticks(range(1, n + 1)); a.tick_params(length=0); a.text(n, v[-1] + .01, f"{v[-1]:.2f}", ha="center", fontsize=10)
ax[0].set_ylabel("median length (s)"); ax[2].set_xlabel("position in the series"); f.suptitle("2021 rising whistle: the last one in a series is the longest", x=.01, ha="left", fontsize=12); plt.tight_layout(); plt.savefig(O / "last_is_longest.png", dpi=130); plt.close()
