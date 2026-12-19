# Step 3: do different dolphins' signature whistles share element types beyond chance?
# Dictionary = Gaussian mixture over element features (start pitch, end pitch [octaves], log2 duration, curvature), K chosen by BIC.
# NULL ("unaligned repertoires"): each dolphin's whole element set gets its own random pitch shift (U[-0.5, 0.5] octave, both ends
# together) and duration scaling (U[-0.5, 0.5] in log2), kept inside the real pitch range. This keeps every dolphin's own
# repertoire intact (same shapes, same sequences, same internal variety) but removes any alignment BETWEEN dolphins.
import sys, json, numpy as np, pandas as pd
from sklearn.mixture import GaussianMixture
from concurrent.futures import ProcessPoolExecutor
FEAT = ['f0', 'f1', 'ldur', 'curv']; SW = ['SW_Luna', 'SW_Neo', 'SW_Nikita', 'SW_Nana', 'SW_Yosefa', 'SW_Dana', 'SW_Shy']; CAP = 150
def load(theta, seed=0):
    import os; E = pd.read_parquet(f'elements_theta{theta}.parquet'); S = E[E.type.isin(SW)]
    if os.environ.get('NOSHORTFLAT'): S = S[~((S.cls == 0) & (2 ** S.ldur < .08))]          # drop flats < 80 ms
    keep = S.groupby('type').wid.apply(lambda w: pd.Series(w.unique()).sample(min(CAP, w.nunique()), random_state=seed)).explode()
    S = S[S.wid.isin(set(keep))].reset_index(drop=True); mu, sd = S[FEAT].mean(), S[FEAT].std(); return E, S, mu, sd
def fit(X, Ks, seed=0):
    best = None
    for k in Ks:
        if k * 5 > len(X): break
        g = GaussianMixture(k, covariance_type='full', reg_covar=1e-3, n_init=2, random_state=seed).fit(X); b = g.bic(X)
        if best is None or b < best[0]: best = (b, g)
    return best[1]
def nparam(g): d = g.means_.shape[1]; return g.n_components * (d + d * (d + 1) / 2) + g.n_components - 1
def stats(S, mu, sd, seed=0, feats=None):
    feats = feats or FEAT; X = ((S[feats] - mu[feats]) / sd[feats]).to_numpy(); N = len(X); typ = S.type.to_numpy()
    gp = fit(X, range(2, 41, 2), seed); lab = gp.predict(X)
    Lpool = -gp.score_samples(X).sum() / np.log(2) + nparam(gp) / 2 * np.log2(N); Lsep = 0
    for t in SW:
        Xt = X[typ == t]; gt = fit(Xt, range(1, 11), seed); Lsep += -gt.score_samples(Xt).sum() / np.log(2) + nparam(gt) / 2 * np.log2(len(Xt))
    # usage: share of a dolphin's whistles that contain >=1 element of cluster c
    U = pd.crosstab(S.type, lab, values=S.wid, aggfunc='nunique').fillna(0).div(S.groupby('type').wid.nunique(), axis=0)
    users = (U >= .10).sum(0); shared = int((users >= 2).sum()); shared3 = int((users >= 3).sum())
    P = pd.crosstab(S.type, lab, normalize='index')                                  # element-share profile per dolphin
    O = np.array([[np.minimum(P.loc[a], P.loc[b]).sum() for b in SW] for a in SW]); ov = O[np.triu_indices(len(SW), 1)].mean()
    # mutual information dolphin<->element cluster (bits); lower = more shared
    J = pd.crosstab(S.type, lab, normalize=True).to_numpy(); pi, pj = J.sum(1, keepdims=True), J.sum(0, keepdims=True)
    mi = np.nansum(J * np.log2(J / (pi * pj) + 1e-300))
    # nearest element from ANOTHER dolphin (standardised units)
    from sklearn.neighbors import NearestNeighbors
    xo = []
    for t in SW:
        a, b = X[typ == t], X[typ != t]; xo.append(NearestNeighbors(n_neighbors=1).fit(b).kneighbors(a)[0][:, 0])
    return dict(K=gp.n_components, shared=shared, shared3=shared3, overlap=ov, mi=mi, saving=(Lsep - Lpool) / N, xnn=float(np.median(np.concatenate(xo))), O=O.tolist())
SHAPE = ['dpitch', 'ldur', 'curv']
def addshape(S): S = S.copy(); S['dpitch'] = S.f1 - S.f0; return S
def null_rep(args):
    theta, r, kind = args; E, S, mu, sd = load(theta); rng = np.random.default_rng(1000 + r); S = addshape(S)
    mu, sd = S[FEAT + ['dpitch']].mean(), S[FEAT + ['dpitch']].std()
    if kind == 'swap':                     # each dolphin moved to ANOTHER dolphin's median pitch & duration (derangement)
        while True:
            perm = rng.permutation(len(SW))
            if not np.any(perm == np.arange(len(SW))): break
        med = {t: (S.loc[S.type == t, ['f0', 'f1']].stack().median(), S.loc[S.type == t, 'ldur'].median()) for t in SW}
        for i, t in enumerate(SW):
            m = S.type == t; tgt = med[SW[perm[i]]]; d = tgt[0] - med[t][0]
            S.loc[m, 'f0'] += d; S.loc[m, 'f1'] += d; S.loc[m, 'ldur'] += tgt[1] - med[t][1]
        return stats(S, mu, sd, seed=r)
    if kind == 'scale':                    # shape-only: random per-dolphin scaling of pitch excursion and duration
        for t in SW:
            m = S.type == t; S.loc[m, 'dpitch'] *= 2 ** rng.uniform(-.5, .5); S.loc[m, 'ldur'] += rng.uniform(-.5, .5)
        return stats(S, mu, sd, seed=r, feats=SHAPE)
    lo, hi = S[['f0', 'f1']].stack().quantile([.1, .9])
    for t in SW:
        m = S.type == t; med = S.loc[m, ['f0', 'f1']].stack().median()
        while True:
            d = rng.uniform(-.5, .5)
            if lo <= med + d <= hi: break
        S.loc[m, 'f0'] += d; S.loc[m, 'f1'] += d; S.loc[m, 'ldur'] += rng.uniform(-.5, .5)
    return stats(S, mu, sd, seed=r)
if __name__ == '__main__':
    theta = float(sys.argv[1]); nnull = int(sys.argv[2]); kind = sys.argv[3]
    E, S, mu, sd = load(theta); S = addshape(S); mu, sd = S[FEAT + ['dpitch']].mean(), S[FEAT + ['dpitch']].std()
    real = stats(S, mu, sd, feats=SHAPE if kind == 'scale' else None)
    with ProcessPoolExecutor(10) as ex: nulls = list(ex.map(null_rep, [(theta, r, kind) for r in range(nnull)]))
    json.dump(dict(theta=theta, kind=kind, n_el=len(S), n_wh=S.wid.nunique(), real=real, null=nulls), open(f'sharing_theta{theta}_{kind}{"_noshortflat" if __import__("os").environ.get("NOSHORTFLAT") else ""}.json', 'w'))
    print(f'theta={theta} null={kind}: {S.wid.nunique()} signature whistles (<= {CAP}/dolphin), {len(S)} elements')
    for k in ['K', 'shared', 'shared3', 'overlap', 'mi', 'saving', 'xnn']:
        v = np.array([n[k] for n in nulls]); z = (real[k] - v.mean()) / (v.std() + 1e-12)
        p_hi = (np.sum(v >= real[k]) + 1) / (len(v) + 1); p_lo = (np.sum(v <= real[k]) + 1) / (len(v) + 1)
        print(f'  {k:8s} real {real[k]:7.3f} | null mean {v.mean():7.3f} sd {v.std():.3f} | z {z:+.1f} | p(null>=real) {p_hi:.3f} p(null<=real) {p_lo:.3f}')
