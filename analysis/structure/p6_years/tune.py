import numpy as np, pandas as pd
from sklearn.neighbors import NearestNeighbors
from sklearn.model_selection import GroupKFold
cc = [f'c{i}' for i in range(30)]
def noise(D):
    rng = D[cc].max(axis=1) - D[cc].min(axis=1); return ((D[cc].median(axis=1) < 4.2) & (rng < .8)) | (D.dur < .2) | (rng < .25)
W = pd.read_csv('delphi/.claude/worktrees/dates-and-order-breakdown/data/whistles.csv')[['whistle_id', 'recording']]
L = pd.read_parquet('contour/labelled_contours.parquet').merge(W, left_on='id', right_on='whistle_id'); L = L[~noise(L) & (L.type != 'NSW_2')].reset_index(drop=True); T = L.type.to_numpy()
B = pd.read_parquet('contour/bout_contours.parquet'); B = B[(B.dur >= .3) & (B.dur <= 1.2)]
FE = {'kHz+2logd': lambda D: np.c_[D[cc].to_numpy(), 2 * np.log(D.dur.to_numpy())],
      'log2f*6+2logd': lambda D: np.c_[np.log2(D[cc].to_numpy()) * 6, 2 * np.log(D.dur.to_numpy())],
      'log2f*6+4logd': lambda D: np.c_[np.log2(D[cc].to_numpy()) * 6, 4 * np.log(D.dur.to_numpy())],
      'log2f*6+slope+2logd': lambda D: np.c_[np.log2(D[cc].to_numpy()) * 6, np.diff(np.log2(D[cc].to_numpy()), axis=1) * 40, 2 * np.log(D.dur.to_numpy())]}
types = sorted(set(T))
for name, F in FE.items():
    XL = F(L); 
    for K in [1, 5]:
        lab = np.empty(len(L), object); dd = np.zeros(len(L))
        for tr, te in GroupKFold(5).split(XL, T, L.recording):
            nn = NearestNeighbors(n_neighbors=K).fit(XL[tr]); d, i = nn.kneighbors(XL[te]); tt = T[tr]
            lab[te] = [pd.Series(tt[r]).mode()[0] for r in i]; dd[te] = [d[k][tt[i[k]] == lab[te][k]].min() for k in range(len(te))]
        ok = lab == T; macro = pd.Series(ok).groupby(T).mean().mean()
        # LOTO + upsweep at several acceptance quantiles
        res = []
        for q in [.5, .7, .9]:
            thr = {t: np.quantile(dd[(T == t) & ok], q) for t in types}; acc = dd <= np.array([thr[l] for l in lab])
            fa = []
            for ho in types:
                tr = T != ho; nn = NearestNeighbors(n_neighbors=K).fit(XL[tr]); d, i = nn.kneighbors(XL[~tr]); tt = T[tr]
                lb = np.array([pd.Series(tt[r]).mode()[0] for r in i]); dm = np.array([d[k][tt[i[k]] == lb[k]].min() for k in range(len(lb))])
                fa.append(np.mean(dm <= np.array([thr[l] for l in lb])))
            nn = NearestNeighbors(n_neighbors=K).fit(XL); d, i = nn.kneighbors(F(B)); lb = np.array([pd.Series(T[r]).mode()[0] for r in i]); dm = np.array([d[k][T[i[k]] == lb[k]].min() for k in range(len(lb))])
            res.append(f'q{q}: kept {acc.mean():.0%} acc@kept {ok[acc].mean():.2f} unseen-type FA {np.mean(fa):.0%} upsweep FA {np.mean(dm <= np.array([thr[l] for l in lb])):.0%}')
        print(f'{name:22s} K={K} closed acc {ok.mean():.3f} macro {macro:.3f} | ' + ' | '.join(res))
