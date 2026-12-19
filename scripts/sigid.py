"""SIGID-style signature-whistle test (Janik et al. 2013): a whistle type is a candidate signature whistle if
>= 75% of its renditions occur within 1-10 s (onset to onset) of another rendition of the same type in the same
recording/segment, with at least MIN_N renditions. Because frequent types can pass by chance, we also report the
proportion expected when type labels are shuffled within each group (timing kept), and a one-sided p-value."""
import numpy as np, pandas as pd
LO, HI, THR, MIN_N = 1.0, 10.0, 0.75, 4

def in_bout(df, group='group', t='onset', typ='type'):
    """Boolean per row: another rendition of the same type starts 1-10 s before or after it in the same group."""
    out = np.zeros(len(df), bool); d = df.reset_index(drop=True)
    for _, g in d.groupby(group):
        tt, ty, ix = g[t].to_numpy(), g[typ].to_numpy(), g.index.to_numpy()
        dt = np.abs(tt[:, None] - tt[None, :]); same = ty[:, None] == ty[None, :]
        out[ix] = ((dt >= LO) & (dt <= HI) & same).any(1)
    return out

def sigid(df, group='group', t='onset', typ='type', n_shuffle=200, seed=0):
    d = df.reset_index(drop=True); obs = pd.Series(in_bout(d, group, t, typ)).groupby(d[typ]).mean()
    rng = np.random.default_rng(seed); null = []
    for _ in range(n_shuffle):
        s = d.copy(); s[typ] = s.groupby(group)[typ].transform(lambda x: rng.permutation(x.to_numpy()))
        null.append(pd.Series(in_bout(s, group, t, typ)).groupby(s[typ]).mean())
    null = pd.concat(null, axis=1)
    r = pd.DataFrame({'n': d[typ].value_counts(), 'in_bout': obs, 'shuffled': null.mean(1),
                      'p': ((null.ge(obs, axis=0)).sum(1) + 1) / (n_shuffle + 1)})
    r['SIGID_pass'] = (r.in_bout >= THR) & (r.n >= MIN_N)
    return r.sort_values('n', ascending=False)
