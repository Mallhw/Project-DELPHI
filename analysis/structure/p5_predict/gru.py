import sys, numpy as np, pandas as pd, torch, torch.nn as nn
from common import load, shuffled, seqs, folds, GAPS
torch.set_num_threads(1)
class M(nn.Module):
    def __init__(s, V, use_gap, h=64):
        super().__init__(); s.use_gap = use_gap; s.e = nn.Embedding(V + 1, 32); s.g = nn.Embedding(len(GAPS), 8)
        s.rnn = nn.GRU(32 + (8 if use_gap else 0), h, batch_first=True); s.o = nn.Linear(h + (8 if use_gap else 0), V); s.d = nn.Dropout(.2)
    def forward(s, prev, gap):   # prev: previous token (V = BOS); gap: gap bin of the CURRENT whistle (known before its type)
        x = s.e(prev)
        if s.use_gap: x = torch.cat([x, s.g(gap)], -1)
        h, _ = s.rnn(s.d(x)); h = s.d(h)
        if s.use_gap: h = torch.cat([h, s.g(gap)], -1)
        return s.o(h)
def batch(S, vocab):
    V = len(vocab); L = max(len(t) for t, _ in S); n = len(S)
    P = torch.full((n, L), V); Y = torch.full((n, L), -100); G = torch.zeros((n, L), dtype=torch.long)
    for i, (t, g) in enumerate(S):
        ids = [vocab[x] for x in t]; P[i, 0] = V; P[i, 1:len(ids)] = torch.tensor(ids[:-1]); Y[i, :len(ids)] = torch.tensor(ids); G[i, :len(ids)] = torch.tensor([GAPS.index(x) for x in g])
    return P, G, Y
def nll(m, B):
    P, G, Y = B; lo = m(P, G); return nn.functional.cross_entropy(lo.reshape(-1, lo.shape[-1]), Y.reshape(-1), ignore_index=-100)
def fit(Str, Ste, vocab, use_gap, seed=0):
    torch.manual_seed(seed); n = len(Str); idx = np.random.default_rng(seed).permutation(n)
    tr = [Str[i] for i in idx[: int(.85 * n)]]; va = [Str[i] for i in idx[int(.85 * n):]]
    m = M(len(vocab), use_gap); opt = torch.optim.Adam(m.parameters(), 3e-3, weight_decay=1e-4); Btr, Bva, Bte = batch(tr, vocab), batch(va, vocab), batch(Ste, vocab)
    best, state, bad = 1e9, None, 0
    for ep in range(150):
        m.train(); opt.zero_grad(); l = nll(m, Btr); l.backward(); opt.step()
        m.eval()
        with torch.no_grad(): v = nll(m, Bva).item()
        if v < best - 1e-4: best, state, bad = v, {k: x.clone() for k, x in m.state_dict().items()}, 0
        else:
            bad += 1
            if bad > 15: break
    m.load_state_dict(state); m.eval()
    with torch.no_grad(): return nll(m, Bte).item() / np.log(2)
if __name__ == '__main__':
    tok = sys.argv[1]; order = sys.argv[2]; seed = int(sys.argv[3]); W0 = shuffled(load(), order, seed)
    vocab = {x: i for i, x in enumerate(sorted(W0[tok].unique()))}; rows = []
    for f, (trr, ter) in enumerate(folds(W0)):
        Str, Ste = seqs(W0[W0.recording.isin(trr)], tok), seqs(W0[W0.recording.isin(ter)], tok); nte = sum(len(t) for t, _ in Ste)
        for ug in [False, True]: rows.append(dict(tok=tok, order=order, seed=seed, fold=f, model='gru+gap' if ug else 'gru', bits=fit(Str, Ste, vocab, ug), n=nte))
    pd.DataFrame(rows).to_csv(f'gru_{tok}_{order}_{seed}.csv', index=False); print(tok, order, seed, 'done')
