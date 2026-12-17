"""Do OpenWhistle sounds follow Zipf's law? Rank-frequency fits on expert types, sub-types and automatic clusters.

    python analysis/zipf.py <data folder>      # needs derived/events (extract_events.py) and derived/zipf/moby_dick.txt

Two controls matter more than the slope itself:
  random cloud = featureless Gaussian noise with the same spread as the whistles, clustered the same way. It has no
                 categories, so any 'Zipf' it shows comes from the method.
  English      = Moby Dick words, cut to the same sample size: what a known Zipf source looks like here.
"""
import glob, json, re, sys
from collections import Counter
from common import *
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.optimize import minimize
from scipy.stats import kendalltau
from sklearn.cluster import MiniBatchKMeans
from sklearn.decomposition import PCA

DATA = Path(sys.argv[1]); OUT = DATA / "derived/zipf"; rng = np.random.default_rng(0)
N_SAMPLE, KS = 10_000, (50, 200, 1000)

# log of unnormalised probability at rank r. All share the same support (the K observed ranks), so AIC is comparable.
MODELS = {"zipf": (lambda r, t: -t[0] * np.log(r), [1.]),
          "mandelbrot": (lambda r, t: -t[0] * np.log(r + np.exp(t[1])), [1.2, 0.]),
          "exponential": (lambda r, t: -np.exp(t[0]) * r, [-3.]),
          "lognormal": (lambda r, t: -t[0] * np.log(r) - t[1] * np.log(r) ** 2, [.5, .1])}


def fit(n, model):
    r = np.arange(1, len(n) + 1.); f, t0 = MODELS[model]

    def nll(t):
        v = f(r, t); m = v.max(); return -(n * (v - m - np.log(np.exp(v - m).sum()))).sum() / n.sum()
    best = min((minimize(nll, np.array(t0) * s, method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-5, fatol=1e-10)) for s in (1, .3, 2)), key=lambda o: o.fun)
    v = f(r, best.x); p = np.exp(v - v.max()); return best.x, 2 * len(t0) + 2 * best.fun * n.sum(), p / p.sum()


def ks(n, p):
    return np.abs(np.cumsum(n) / n.sum() - np.cumsum(p)).max()


def rank(labels):
    return np.sort(np.asarray(list(Counter(np.asarray(labels).tolist()).values())))[::-1]


def describe(labels, name, boot=200):
    n = rank(labels); r = np.arange(1, len(n) + 1); lr, ln = np.log(r), np.log(n)
    b, a = np.polyfit(lr, ln, 1); fits = {m: fit(n, m) for m in MODELS}; aic = {m: f[1] for m, f in fits.items()}
    p = fits["zipf"][2]; d = ks(n, p); null = []
    for _ in range(boot):                       # perfect-Zipf samples of the same size, re-ranked and refitted
        s = np.sort(rng.multinomial(n.sum(), p))[::-1]; s = s[s > 0]; null.append(ks(s, fit(s, "zipf")[2]))
    q = n / n.sum()
    return dict(name=name, N=int(n.sum()), K=len(n), top_share=q[0], line_slope=b, line_r2=np.corrcoef(lr, ln)[0, 1] ** 2, zipf_a=fits["zipf"][0][0],
                misfit=d, misfit_expected=np.mean(null), p_zipf=p_value(d, null), best=min(aic, key=aic.get),
                **{f"dAIC_{m}": aic[m] - min(aic.values()) for m in MODELS}, entropy_bits=-(q * np.log2(q)).sum(), counts=n.tolist())


def calls():
    """Expert labels with cut-up pieces of one looping whistle joined (same rule as strict_order_tests.py)."""
    w = whistles(); sp = (w.type == w.type.shift()) & (w.gap < .1)
    g = w.groupby((~sp).cumsum()).agg(type=("type", "first"), recording=("recording", "first"), bout=("bout", "first"), s=("start_s", "first"), e=("end_s", "max"))
    return w, g.assign(dur=g.e - g.s)


def features():
    """Every detected whistle picture, shrunk to 32 pitches x 40 times, as 30 principal components."""
    f = OUT / "features.npz"
    if f.exists():
        z = np.load(f); return z["X"], z["pcs"]
    A = []
    for p in sorted(glob.glob(str(DATA / "derived/events/*.npy"))):
        a = np.load(p).astype("f4") / 255; A.append(a.reshape(len(a), 32, 2, 40, 4).mean((2, 4)).reshape(len(a), -1))
    A = np.concatenate(A); pca = PCA(30, random_state=0).fit(A[rng.choice(len(A), 40_000, replace=False)]); X = pca.transform(A).astype("f4")
    print("30 components keep", pca.explained_variance_ratio_.sum().round(2), "of the variance")
    np.savez(f, X=X, pcs=pca.explained_variance_ratio_); return X, pca.explained_variance_ratio_


def cluster(X, K, how):
    # two methods with opposite habits: k-means evens sizes out, average linkage lets a few clusters grow huge
    if how == "kmeans":
        return MiniBatchKMeans(K, random_state=0, n_init=3, batch_size=4096).fit_predict(X)
    return fcluster(cluster.tree, K, "maxclust")


def brevity(lab, dur, n_perm=2000):
    d = pd.DataFrame(dict(l=np.asarray(lab), d=np.asarray(dur))).groupby("l").d.agg(["size", "mean"]); d = d[d["size"] >= 2]
    t = kendalltau(d["size"], d["mean"])[0]; nul = [kendalltau(rng.permutation(d["size"]), d["mean"])[0] for _ in range(n_perm)]
    return t, p_value(-t, -np.array(nul)), len(d)


if __name__ == "__main__":
    rows, brev = [], []
    w, g = calls(); print(f"{len(w)} labelled pieces -> {len(g)} calls")
    rows += [describe(g.type, "expert types"), describe(g.drop_duplicates(["bout", "type"]).type, "expert types, once per bout"), describe(w.subtype, "expert sub-types (90)"),
             describe(w.drop_duplicates(["bout", "subtype"]).subtype, "expert sub-types, once per bout")]
    recs = [x.type.to_numpy() for _, x in g.groupby("recording")]
    boot = [fit(rank(np.concatenate([recs[i] for i in rng.integers(0, len(recs), len(recs))])), "zipf")[0][0] for _ in range(500)]
    print("expert types exponent, 95% range when whole recordings are resampled:", np.percentile(boot, [2.5, 97.5]).round(2))
    brev += [("expert types", *brevity(g.type, g.dur)), ("expert sub-types", *brevity(w.subtype, w.duration_s))]

    e = pd.read_parquet(DATA / "derived/events_all.parquet"); e = e[e.kind == "whistle"].reset_index(drop=True); X, _ = features(); assert len(X) == len(e)
    one = ~((e.year == 2023) & (e.hyd != 1)) & ~((e.year == 2024) & (e.hyd != 1))     # 2023-24 recorded some moments twice
    sets = {"all years": one} | {str(y): one & (e.year == y) for y in sorted(e.year.unique())} | {"all but 2021": one & (e.year != 2021)}
    for name, m in sets.items():
        i = np.flatnonzero(m); i = rng.choice(i, min(N_SAMPLE, len(i)), replace=False); R = X[i]
        G = rng.multivariate_normal(R.mean(0), np.cov(R.T), len(R)).astype("f4")
        for how in ("kmeans", "linkage"):
            for src, Y in (("whistles", R), ("random cloud", G)):
                if how == "linkage": cluster.tree = linkage(Y, "average")
                for K in KS:
                    lab = cluster(Y, K, how); rows.append(describe(lab, f"{name} | {how} {K} | {src}", 100) | dict(set=name, how=how, k=K, src=src))
                    if src == "whistles": brev.append((f"{name} | {how} {K}", *brevity(lab, (e.z - e.a).to_numpy()[i])))
        print("done", name, flush=True)

    T = re.findall(r"[a-z']+", (OUT / "moby_dick.txt").read_text(encoding="utf8").lower())
    for n in (len(g), N_SAMPLE): rows.append(describe(T[50_000:50_000 + n], f"English words, {n}"))
    for k, n in ((10, len(g)), (90, len(w))):             # fair comparison: English with as few 'types' as the labels have
        top = {x for x, _ in Counter(T).most_common(k)}; rows.append(describe([t for t in T[50_000:] if t in top][:n], f"English, {k} commonest words only"))
    R = pd.DataFrame(rows); R.to_json(OUT / "results.json", orient="records"); pd.set_option("display.width", 250, "display.max_rows", 200, "display.max_colwidth", 60)
    print(R[["name", "N", "K", "top_share", "line_slope", "line_r2", "zipf_a", "misfit", "misfit_expected", "p_zipf", "best", "dAIC_zipf", "dAIC_mandelbrot", "dAIC_exponential", "dAIC_lognormal"]].round(3).to_string(index=False))
    print("\nLaw of brevity (negative tau = common sounds are shorter)"); B = pd.DataFrame(brev, columns=["name", "tau", "p", "types"]); B.to_csv(OUT / "brevity.csv", index=False); print(B.round(4).to_string(index=False))
