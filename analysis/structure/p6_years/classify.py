# Open-set type assignment of unlabelled contours. Known = within q50 per-type distance (held-out by recording);
# unknown = beyond q90; ambiguous between. Same classifier on unlabelled 2019/2020 gives the baseline.
import sys, numpy as np, pandas as pd
sys.path.insert(0, 'structure/p6_years'); from common import cc, F, noise, labelled
from sklearn.neighbors import NearestNeighbors
from sklearn.model_selection import GroupKFold
L = labelled(); T = L.type.to_numpy(); XL = F(L); K = 5
def predict(Xtr, ttr, Xte):
    d, i = NearestNeighbors(n_neighbors=K).fit(Xtr).kneighbors(Xte); lab = np.array([pd.Series(ttr[r]).mode()[0] for r in i])
    return lab, np.array([d[k][ttr[i[k]] == lab[k]].min() for k in range(len(lab))])
lab = np.empty(len(L), object); dd = np.zeros(len(L))
for tr, te in GroupKFold(5).split(XL, T, L.recording): lab[te], dd[te] = predict(XL[tr], T[tr], XL[te])
ok = lab == T; types = sorted(set(T))
def q(t, p): m = (T == t) & ok; return np.quantile(dd[m] if m.sum() >= 5 else dd[T == t], p)
T50 = {t: q(t, .5) for t in types}; T90 = {t: q(t, .9) for t in types}
kn = dd <= np.array([T50[l] for l in lab])
print(f'held-out by recording: closed-set acc {ok.mean():.3f} (macro {pd.Series(ok).groupby(T).mean().mean():.3f}); "known" tier keeps {kn.mean():.0%} with acc {ok[kn].mean():.3f}')
print('per-type precision in known tier:', pd.Series(ok[kn]).groupby(lab[kn]).mean().round(2).to_dict())
# held-out labelled: share per predicted type in known tier (the 2019-20 reference composition seen through this classifier)
B = pd.read_parquet('contour/bout_contours.parquet'); B = B[(B.dur >= .3) & (B.dur <= 1.2)]
lb, db = predict(XL, T, F(B)); print(f'upsweep loops: known-tier {np.mean(db <= np.array([T50[l] for l in lb])):.0%}, unknown-tier {np.mean(db > np.array([T90[l] for l in lb])):.0%}')
R = pd.read_parquet('structure/p6_years/contours.parquet'); R['noise'] = noise(R).to_numpy(); Q = R[~R.noise].copy()
lq, dq = predict(XL, T, F(Q)); Q['pred'] = lq; Q['d'] = dq
Q['tier'] = np.where(dq <= np.array([T50[l] for l in lq]), 'known', np.where(dq > np.array([T90[l] for l in lq]), 'unknown', 'ambiguous'))
tplX = np.c_[B[cc].to_numpy(), 2 * np.log(B.dur.to_numpy())]; tpl = np.median(tplX, 0)
Q['upsweep'] = np.abs(np.c_[Q[cc].to_numpy(), 2 * np.log(Q.dur.to_numpy())] - tpl).mean(1) < 1.22
Q['grp'] = Q.year.astype(str) + ' ' + Q.hyd.str.replace('channel_', 'ch'); Q['type'] = np.where(Q.tier == 'known', Q.pred, Q.tier)
Q.to_parquet('structure/p6_years/assigned.parquet')
ref = pd.Series(lab[kn]).value_counts(normalize=True)
print(f'\nunlabelled contours {len(R)}; tracker-noise removed {R.noise.mean():.0%}; kept {len(Q)}')
print('tier share by group (%):'); print((pd.crosstab(Q.grp, Q.tier, normalize='index') * 100).round(1).assign(n=Q.groupby('grp').size(), upsweep=(Q.groupby('grp').upsweep.mean() * 100).round(1)).to_string())
kq = Q[(Q.tier == 'known') & ~Q.upsweep]
tab = (pd.crosstab(kq.grp, kq.pred, normalize='index') * 100).round(1); tab.loc['labelled 2019-20 (held-out)'] = (ref * 100).round(1); tab['n'] = kq.groupby('grp').size()
print('\nwithin the KNOWN tier (upsweep excluded): share of each type (%):'); print(tab.to_string())
tab.to_csv('structure/p6_years/type_share.csv')
# per-type false-accept floor for unseen types at T50
fa = {t: [] for t in types}
for ho in types:
    tr = T != ho; lb2, d2 = predict(XL[tr], T[tr], XL[~tr]); a = d2 <= np.array([T50[l] for l in lb2])
    for t in types:
        if t != ho: fa[t].append(np.mean(a & (lb2 == t)))
print('\nfloor: share of an unseen type absorbed as t (known tier), mean over held-out types (%):', {k: round(100 * np.mean(v), 1) for k, v in fa.items()})
pd.Series({k: np.mean(v) for k, v in fa.items()}).to_json('structure/p6_years/far.json'); pd.DataFrame({'T50': T50, 'T90': T90}).to_csv('structure/p6_years/thresholds.csv')
