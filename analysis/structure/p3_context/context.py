# Plan 3: does a whistle's shape / sub-type depend on what came just before? Within-recording permutation tests.
import sys, numpy as np, pandas as pd; sys.path.insert(0, 'structure'); from common import load
rng = np.random.default_rng(0); cc = [f'c{i}' for i in range(30)]; NP = 1000
W = load(); W['ctx'] = np.where(W.prev_type.isna() | (W.gap > 10), 'start', np.where(W.prev_type == W.type, 'repeat', 'switch'))
W.loc[W.overlap, 'ctx'] = 'overlap'
def perm_within(labels, groups, stat):
    obs = stat(labels); null = []
    idx = [np.where(groups == g)[0] for g in np.unique(groups)]
    for _ in range(NP):
        l = labels.copy()
        for ix in idx: l[ix] = l[rng.permutation(ix)]
        null.append(stat(l))
    null = np.array(null); return obs, null.mean(), (np.sum(null >= obs) + 1) / (NP + 1)
def chi(lab, sub):
    t = pd.crosstab(lab, sub).to_numpy().astype(float); e = t.sum(1, keepdims=True) * t.sum(0, keepdims=True) / t.sum(); return ((t - e) ** 2 / (e + 1e-9)).sum()
def shape_dist(lab, X, a, b):
    return np.linalg.norm(X[lab == a].mean(0) - X[lab == b].mean(0))
rows = []
for ty in ['SW_Luna', 'SW_Neo', 'SW_Nikita', 'SW_Nana', 'SW_Yosefa', 'SW_Dana', 'NSW_1']:
    D = W[(W.type == ty) & W.ctx.isin(['repeat', 'switch', 'start'])].copy()
    # recordings must contain both repeat and switch to be informative
    keep = D.groupby('recording').ctx.transform(lambda s: s.isin(['repeat']).any() and s.isin(['switch']).any()); D = D[keep & D.ctx.isin(['repeat', 'switch'])]
    if len(D) < 60: continue
    lab, grp = D.ctx.to_numpy(), D.recording.to_numpy()
    o1, n1, p1 = perm_within(lab, grp, lambda l: chi(l, D.subtype.to_numpy()))
    Dc = D.dropna(subset=['c0']); Xc = np.c_[Dc[cc].to_numpy(), 2 * np.log(Dc.dur.to_numpy())]; Xc = (Xc - Xc.mean(0)) / Xc.std(0)
    o2, n2, p2 = perm_within(Dc.ctx.to_numpy(), Dc.recording.to_numpy(), lambda l: shape_dist(l, Xc, 'repeat', 'switch'))
    snr = D.groupby('ctx').snr_db.median()
    # which way: mean pitch & duration difference (switch minus repeat)
    dp = Dc[Dc.ctx == 'switch'][cc].to_numpy().mean() - Dc[Dc.ctx == 'repeat'][cc].to_numpy().mean(); dd = Dc[Dc.ctx == 'switch'].dur.median() - Dc[Dc.ctx == 'repeat'].dur.median()
    # does shape carry WHICH dolphin came before? (switch whistles only, prev types with >=15 cases)
    S = Dc[Dc.ctx == 'switch']; top = S.prev_type.value_counts(); top = top[top >= 15].index; S = S[S.prev_type.isin(top)]
    if len(top) >= 2:
        Xs = np.c_[S[cc].to_numpy(), 2 * np.log(S.dur.to_numpy())]; Xs = (Xs - Xs.mean(0)) / Xs.std(0); pl = S.prev_type.to_numpy()
        st = lambda l: np.mean([np.linalg.norm(Xs[l == a].mean(0) - Xs.mean(0)) * np.sqrt((l == a).sum()) for a in top])
        o3, n3, p3 = perm_within(pl, S.recording.to_numpy(), st); who = f'{p3:.3f} ({len(top)} previous types, n={len(S)})'
    else: who = 'n/a'
    rows.append(dict(type=ty, n_repeat=(lab == 'repeat').sum(), n_switch=(lab == 'switch').sum(), subtype_p=round(p1, 3), shape_effect=round(o2 / n2, 2), shape_p=round(p2, 3),
                     switch_minus_repeat_pitch_kHz=round(dp, 2), dur_diff_s=round(dd, 3), snr_repeat=round(snr.get('repeat', np.nan), 1), snr_switch=round(snr.get('switch', np.nan), 1), shape_depends_on_who_p=who))
R = pd.DataFrame(rows); print('Within-recording permutation tests (1000 perms). shape_effect = observed / null-mean distance between repeat and switch mean contours')
print(R.to_string(index=False)); R.to_csv('structure/p3_context/context.csv', index=False)
