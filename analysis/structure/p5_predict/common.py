import numpy as np, pandas as pd
from sklearn.model_selection import GroupKFold
CSV = '/Users/matt/.claude/jobs/8f945097/tmp/delphi/.claude/worktrees/dates-and-order-breakdown/data/whistles.csv'
GAPS = ['start', 'overlap', '<0.5s', '0.5-2s', '2-10s', '>10s']
def load():
    W = pd.read_csv(CSV).sort_values(['recording', 'start_s']).reset_index(drop=True)
    W['tok_type'] = W.type; W['tok_sub'] = W.type + '/' + W.subtype.astype(str)
    gap = W.start_s - W.groupby('recording').end_s.shift()
    W['gapbin'] = np.select([gap.isna(), gap < 0, gap < .5, gap < 2, gap <= 10], GAPS[:5], GAPS[5])
    W['bout'] = (W.gapbin.isin(['start', '>10s'])).groupby(W.recording).cumsum()
    return W
def shuffled(W, mode, seed):
    """mode 'rec': permute tokens within recording; 'bout': within bout (gap>10 s). Timing/gap bins stay in place."""
    if mode == 'none': return W
    rng = np.random.default_rng(seed); W = W.copy(); key = ['recording'] if mode == 'rec' else ['recording', 'bout']
    for c in ['tok_type', 'tok_sub']:
        W[c] = W.groupby(key)[c].transform(lambda s: rng.permutation(s.to_numpy()))
    return W
def seqs(W, tok):
    return [(g[tok].tolist(), g.gapbin.tolist()) for _, g in W.groupby('recording', sort=False)]
def folds(W, k=5):
    recs = W.recording.unique(); g = GroupKFold(k)
    return [(recs[a], recs[b]) for a, b in g.split(recs, groups=recs)]
