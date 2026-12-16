"""The rising whistle that fills the 2021 audio: series structure, and the burst test without the classifier."""
import sys, io, glob
from common import *
import soundfile as sf, pyarrow.parquet as pq, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.stats import wilcoxon
rng = np.random.default_rng(0); D = Path(sys.argv[1]); FIG = Path(sys.argv[2]); e = pd.read_parquet(D / "derived/events_all.parquet"); K = ["file", "seg"]
w = e[e.kind == "whistle"].sort_values(K + ["a"]).copy(); w["dur"] = w.z - w.a
x = w[(w.year == 2021) & (w.f_start < 6300) & (w.f_end > w.f_start + 1500)].copy()
x["d"] = x.groupby(K).a.diff(); x["ser"] = (x.d.isna() | (x.d > 1.1)).cumsum(); x["pos"] = x.groupby("ser").cumcount(); x["n"] = x.groupby("ser").a.transform("size")
edge = x.groupby("ser").agg(a=("a", "min"), z=("z", "max"), L=("seg_s", "first"), p=("parts", "max"))
full = edge[(edge.a > 1.2) & (edge.z < edge.L - 1.2) & (edge.p == 1)].index; y = x[x.ser.isin(full)]   # series not cut by the edge of the segment
# also require no other whistle of any kind within 1.1 s after the end, so the last one is truly last
print("complete series", len(full)); print("length", y.groupby("ser").size().value_counts().sort_index().to_dict())
for c in ("dur", "f_start", "f_end"): print("\nmedian", c, "by position (rows = series length)"); print(y[y.n.between(1, 7)].pivot_table(index="n", columns="pos", values=c, aggfunc="median").round(2).to_string())
s = y[y.n >= 3]; last = s[s.pos == s.n - 1].set_index("ser").dur; prev = s[s.pos == s.n - 2].set_index("ser").dur; pp = s[s.pos == s.n - 3].set_index("ser").dur
print("\nlast minus second-last (s)", (last - prev).median().round(3), "last longer in", (last > prev).mean().round(3), "p", wilcoxon(last, prev).pvalue, "| control second-last minus third-last", (prev - pp).median().round(3), (prev > pp).mean().round(3))
iv = y[(y.pos > 0)]; print("interval by position"); print(iv[iv.n.between(2, 7)].pivot_table(index="n", columns="pos", values="d", aggfunc="median").round(2).to_string())

print("\nBurst before whistle using shape only, no classifier: falls from 9-16 kHz to below 7.5 kHz in 0.25-0.9 s vs everything else")
from unlabelled_tests_lib import lead
f = w[(w.a > .35) & (w.parts == 1)]; fall = f.f_start.between(9000, 16000) & (f.f_end < 7500) & f.dur.between(.25, .9)
for n, yy in (("2019-20", (2019, 2020)), ("2021", (2021,)), ("2023-24", (2023, 2024))):
    q = f[fall & f.year.isin(yy)]; o = f[~fall & f.year.isin(yy)]; o = o.sample(min(4000, len(o)), random_state=0)
    print(n, "falling n", len(q), "real", lead(e, q).mean().round(3), "random", lead(e, q, rng).mean().round(3), "| other whistles real", lead(e, o).mean().round(3), "random", lead(e, o, rng).mean().round(3))


def show(rows, name, pad=.5, nc=3):
    fig, ax = plt.subplots(-(-len(rows) // nc), nc, figsize=(6 * nc, 2.6 * -(-len(rows) // nc)))
    for p, (f_, sg, a, z, t) in zip(ax.ravel(), rows):
        fn = glob.glob(str(D / f"openwhistle/pretraining/data/{f_}-of*"))[0]; yy, sr = sf.read(io.BytesIO(pq.read_table(fn, columns=["audio"])["audio"][int(sg)].as_py()["bytes"]), dtype="float32")
        c = yy[int(max(0, a - pad) * sr):int((z + pad) * sr)]; p.specgram(c, NFFT=2048, noverlap=1700, Fs=sr, cmap="Greys"); p.set_ylim(0, 30000); p.set_title(t, fontsize=8)
    plt.tight_layout(); plt.savefig(FIG / name, dpi=70); plt.close()


g = y[y.n.between(3, 6)].groupby("ser").agg(f=("file", "first"), s=("seg", "first"), a=("a", "min"), z=("z", "max"), n=("n", "first")).drop_duplicates("f").sample(12, random_state=3)
show([(r.f, r.s, r.a, r.z, f"2021 {r.f} series of {r.n}") for r in g.itertuples()], "riser_2021.png")
