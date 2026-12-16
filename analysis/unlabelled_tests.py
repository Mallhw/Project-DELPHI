"""Do the labelled-set patterns repeat in the unlabelled audio?  python analysis/unlabelled_tests.py <data folder>"""
import sys
from common import *
rng = np.random.default_rng(0); D = Path(sys.argv[1]); e = pd.read_parquet(D / "derived/events_all.parquet")
K = ["file", "seg"]; w = e[e.kind == "whistle"].sort_values(K + ["a"]).copy(); B = e[e.kind == "burst"]
w["riser"] = (w.f_start < 6300) & (w.f_end > w.f_start + 1500); w["sure"] = w.conf >= .8
print("confident share by year", w.groupby("year").sure.mean().round(2).to_dict())
by = {k: (g.a.to_numpy(), g.z.to_numpy()) for k, g in B.groupby(K)}


def lead(q, shift=False):
    """Share of whistles with a burst ending from 0.35 s before to 0.1 s after whistle start."""
    hit = np.zeros(len(q), bool)
    for n, (f, s, a, L) in enumerate(zip(q.file, q.seg, q.a, q.seg_s)):
        if (f, s) in by:
            z = by[f, s][1]
            if shift: a = (a + rng.uniform(1, max(L - 1, 1.01))) % L   # random time in the same segment keeps its burst rate
            hit[n] = ((z >= a - .35) & (z <= a + .1)).any()
    return hit


print("\nBurst just before the whistle: real vs random moment in the same segment")
rows = []
for y, yy in (("2019-20", (2019, 2020)), ("2021", (2021,)), ("2023-24", (2023, 2024))):
    for t in ("NSW_1", "SW_Luna", "SW_Neo", "SW_Nikita", "SW_Nana", "SW_Dana"):
        q = w[w.year.isin(yy) & w.sure & (w.type == t) & (w.a > .35)]
        if len(q) >= 15: rows.append((y, t, len(q), q.groupby(K).ngroups, lead(q).mean(), np.mean([lead(q, True).mean() for _ in range(20)])))
print(pd.DataFrame(rows, columns=["years", "type", "n", "segments", "real", "random"]).round(3).to_string(index=False))

print("\nDana next to Neo, unlabelled 2019-20 (no recording ids, so the null shuffles across the whole year)")
for yy in ((2019,), (2020,), (2021,)):
    q = w[w.year.isin(yy) & w.sure & w.type.isin(TYPES[:8])]; c = q.type.to_numpy(); k = (q.file + "_" + q.seg.astype(str)).to_numpy(); g = np.r_[(q.a.to_numpy()[1:] - q.z.to_numpy()[:-1])]
    A = (k[1:] == k[:-1]) & (g < 6); f = lambda c, a: ((((c[1:] == "SW_Dana") & (c[:-1] == a)) | ((c[:-1] == "SW_Dana") & (c[1:] == a))) & A).sum()
    mixed = lambda c: (((c[1:] == "SW_Dana") ^ (c[:-1] == "SW_Dana")) & A).sum()
    sh = [rng.permutation(c) for _ in range(500)]
    print(yy, "Dana whistles", (c == "SW_Dana").sum(), "Dana mixed pairs", mixed(c), {a: (int(f(c, a)), round(float(np.mean([f(s, a) / max(mixed(s), 1) for s in sh]) * mixed(c)), 1)) for a in ("SW_Neo", "SW_Luna", "SW_Nikita", "SW_Nana")}, "(real, expected)")

print("\nRates per confident Luna whistle (cancels recording effort)")
T = pd.crosstab(w.type[w.sure], w.year[w.sure]); print((T / T.loc["SW_Luna"]).loc[["SW_Neo", "SW_Dana", "SW_Nikita", "SW_Nana", "NSW_1"]].round(3).to_string())
