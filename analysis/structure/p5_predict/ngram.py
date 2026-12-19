import sys, numpy as np, pandas as pd
from collections import Counter, defaultdict
from common import load, shuffled, seqs, folds, GAPS
KS = [.1, .3, 1, 3, 10, 30, 100]
class NG:
    def __init__(s, S, V, k1=1, k2=1, kg=1):
        s.V = V; s.k1, s.k2, s.kg = k1, k2, kg; s.u = Counter(); s.b = defaultdict(Counter); s.t = defaultdict(Counter); s.g = defaultdict(Counter); s.gu = defaultdict(Counter)
        rep = n = 0
        for toks, gaps in S:
            p1 = p2 = '<s>'
            for x, g in zip(toks, gaps):
                s.u[x] += 1; s.b[p1][x] += 1; s.t[(p2, p1)][x] += 1; s.g[(p1, g)][x] += 1; s.gu[g][x] += 1
                if p1 != '<s>': n += 1; rep += (x == p1)
                p2, p1 = p1, x
        s.N = sum(s.u.values()); s.rep = rep / max(n, 1)
    def uni(s, x): return (s.u[x] + .5) / (s.N + .5 * len(s.V))
    def bi(s, x, p1): c = s.b[p1]; return (c[x] + s.k1 * s.uni(x)) / (sum(c.values()) + s.k1)
    def tri(s, x, p2, p1): c = s.t[(p2, p1)]; return (c[x] + s.k2 * s.bi(x, p1)) / (sum(c.values()) + s.k2)
    def bigap(s, x, p1, g): c = s.g[(p1, g)]; return (c[x] + s.kg * s.bi(x, p1)) / (sum(c.values()) + s.kg)
    def gaponly(s, x, g): c = s.gu[g]; return (c[x] + s.kg * s.uni(x)) / (sum(c.values()) + s.kg)
    def repeat(s, x, p1):
        if p1 == '<s>': return s.uni(x)
        return s.rep if x == p1 else (1 - s.rep) * s.uni(x) / (1 - s.uni(p1))
    def score(s, S, model):
        out = []
        for toks, gaps in S:
            p1 = p2 = '<s>'
            for x, g in zip(toks, gaps):
                p = dict(uni=lambda: s.uni(x), bi=lambda: s.bi(x, p1), tri=lambda: s.tri(x, p2, p1), bigap=lambda: s.bigap(x, p1, g),
                         gaponly=lambda: s.gaponly(x, g), repeat=lambda: s.repeat(x, p1))[model]()
                # switch-conditional: given we know x != p1, how well does the model rank the new type?
                sw = None
                if p1 != '<s>' and x != p1 and model in ('uni', 'bi'):
                    sw = p / (1 - (s.uni(p1) if model == 'uni' else s.bi(p1, p1)))
                out.append(dict(lp=-np.log2(p), cat='first' if p1 == '<s>' else ('repeat' if x == p1 else 'switch'), sw=None if sw is None else -np.log2(sw), gap=g))
                p2, p1 = p1, x
        return pd.DataFrame(out)
def tune(S, V, field):
    """pick a smoothing constant on an inner split (by recording)"""
    n = len(S); idx = np.random.default_rng(0).permutation(n); tr = [S[i] for i in idx[: int(.8 * n)]]; va = [S[i] for i in idx[int(.8 * n):]]
    model = dict(k1='bi', k2='tri', kg='bigap')[field]; best = None
    for k in KS:
        m = NG(tr, V, **{**BEST, field: k}); l = m.score(va, model).lp.mean()
        if best is None or l < best[0]: best = (l, k)
    return best[1]
MODELS = ['uni', 'repeat', 'bi', 'tri', 'gaponly', 'bigap']
def run(W, tok):
    global BEST
    V = sorted(W[tok].unique()); res = []
    for f, (trr, ter) in enumerate(folds(W)):
        Str, Ste = seqs(W[W.recording.isin(trr)], tok), seqs(W[W.recording.isin(ter)], tok)
        BEST = dict(k1=1, k2=1, kg=1)
        for fld in ['k1', 'k2', 'kg']: BEST[fld] = tune(Str, V, fld)
        m = NG(Str, V, **BEST)
        for mod in MODELS: d = m.score(Ste, mod); d['model'] = mod; d['fold'] = f; res.append(d)
    return pd.concat(res)
if __name__ == '__main__':
    W0 = load(); rows = []; detail = {}
    for tok in ['tok_type', 'tok_sub']:
        for mode, seeds in [('none', [0]), ('rec', range(5)), ('bout', range(5))]:
            for sd in seeds:
                R = run(shuffled(W0, mode, sd), tok)
                for mod, g in R.groupby('model'):
                    rows.append(dict(tok=tok, order=mode, seed=sd, model=mod, bits=g.lp.mean(), sw_bits=g.sw.dropna().mean() if g.sw.notna().any() else np.nan))
                if mode == 'none': detail[tok] = R
    T = pd.DataFrame(rows); T.to_csv('ngram_results.csv', index=False)
    print(T.groupby(['tok', 'order', 'model'])[['bits', 'sw_bits']].mean().round(3).unstack('order').to_string())
    # decomposition of bigram gain over unigram (real order)
    for tok, R in detail.items():
        u = R[R.model == 'uni'].reset_index(drop=True); b = R[R.model == 'bi'].reset_index(drop=True); rp = R[R.model == 'repeat'].reset_index(drop=True)
        sav = (u.lp - b.lp); tot = sav.sum()
        print(f'\n[{tok}] bigram saves {sav.mean():.3f} bits/whistle over unigram; share of total saving from: ' + ', '.join(f'{c} {sav[u.cat == c].sum() / tot:.0%} (n={int((u.cat == c).sum())})' for c in ['repeat', 'switch', 'first']))
        print(f'   per-event bits saved: repeat {sav[u.cat == "repeat"].mean():.2f}, switch {sav[u.cat == "switch"].mean():.2f}; repeat rate {(u.cat == "repeat").sum() / (u.cat != "first").sum():.3f}')
        print(f'   given a switch, choosing WHICH new token: unigram {u.sw.dropna().mean():.3f} vs bigram {b.sw.dropna().mean():.3f} bits -> {u.sw.dropna().mean() - b.sw.dropna().mean():.3f} bits saved')
        for gb in ['overlap', '<0.5s', '0.5-2s', '2-10s', '>10s']:
            m = u.gap == gb; print(f'   gap {gb:7s} n={m.sum():5d}: bigram saves {sav[m].mean():.3f} bits; repeat share {(u.cat[m] == "repeat").mean():.2f}')
        R.to_parquet(f'detail_{tok}.parquet')
