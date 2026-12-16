"""Order tests on the expert labels, keeping only whistles an independent classifier also agrees on (confidence >= 0.8).

Cut-up whistles are joined first. Nulls shuffle the certain whistles among the certain slots.
"""
import sys
from common import *
rng = np.random.default_rng(0); DATA = Path(sys.argv[1]); w = whistles()
P = pd.read_parquet(DATA / "derived/label_predictions.parquet").set_index("whistle_id").loc[w.whistle_id]
cl = TYPES[:8] + ["other"]; pr = P[cl].to_numpy()
w["sure"] = (np.array(cl)[pr.argmax(1)] == w.type) & (pr.max(1) >= .8)
sp = (w.type == w.type.shift()) & (w.gap < .1)
g = w.groupby((~sp).cumsum()).agg(recording=("recording", "first"), date=("date", "first"), c=("c", "first"), start_s=("start_s", "first"), end_s=("end_s", "max"), sure=("sure", "max"))
g["gap"] = (g.start_s - g.end_s.shift()).where(g.recording == g.recording.shift()); g["bout"] = ((g.gap >= 6) | g.gap.isna()).cumsum()
c, b, ok, r = g.c.to_numpy(), g.bout.to_numpy(), g.sure.to_numpy(), pd.factorize(g.recording)[0]
idx = np.flatnonzero(ok); A = (b[1:] == b[:-1]) & ok[1:] & ok[:-1]
print(f"{len(w)} pieces -> {len(g)} calls, {ok.sum()} certain, {A.sum()} certain neighbour pairs")


def pairs(c):
    m = np.zeros((10, 10)); np.add.at(m, (c[:-1][A], c[1:][A]), 1); return m


def perm(by):
    o = c.copy(); o[idx] = c[idx][np.lexsort((rng.random(len(idx)), by[idx]))]; return o


def aba(c):
    t = (b[2:] == b[:-2]) & ok[2:] & ok[1:-1] & ok[:-2] & (c[1:-1] != c[:-2]); return (c[2:] == c[:-2])[t].mean(), t.sum()


direction = lambda m: np.abs(m - np.swapaxes(m, -1, -2)).sum((-1, -2)) / 2
O = pairs(c); shuf = [perm(b) for _ in range(3000)]; N = np.array([pairs(s) for s in shuf]); T = np.trace(N, axis1=1, axis2=2)
print(f"repeat: real {np.trace(O)/O.sum():.3f} shuffled {T.mean()/O.sum():.3f} p={p_value(np.trace(O), T):.4f}")
print(f"direction: real {direction(O):.0f} shuffled {direction(N).mean():.1f} p={p_value(direction(O), direction(N)):.4f}")
o, n = aba(c), [aba(s)[0] for s in shuf]; print(f"A-B-A: real {o[0]:.3f} shuffled {np.mean(n):.3f} p={p_value(o[0], n):.4f} (n={o[1]})")
print("\nWho is found next to whom (shuffled within each recording; total number of mixed pairs held equal)")
S = O + O.T; off = ~np.eye(10, dtype=bool); R = np.array([(lambda m: m + m.T)(pairs(perm(r))) for _ in range(3000)]); R = R / R[:, off].sum(1)[:, None, None] * S[off].sum()
rows = []
for i in range(8):
    for j in range(i):
        if R[:, i, j].mean() >= 4 or S[i, j] >= 8:
            hi = p_value(S[i, j], R[:, i, j]); lo = p_value(-S[i, j], -R[:, i, j])
            rows.append((TYPES[j], TYPES[i], int(S[i, j]), R[:, i, j].mean(), S[i, j] / R[:, i, j].mean(), min(1, 2 * min(hi, lo))))
q = pd.DataFrame(rows, columns=["a", "b", "real", "expected", "ratio", "p"]).sort_values("ratio", ascending=False); q["p_bonferroni"] = (q.p * len(q)).clip(upper=1)
print(q.round(4).to_string(index=False))
g["prev"] = np.r_[-1, c[:-1]]; g["pair"] = np.r_[False, A]; i, j = TYPES.index("SW_Dana"), TYPES.index("SW_Neo")
d = g[g.pair & (((g.c == i) & (g.prev == j)) | ((g.c == j) & (g.prev == i)))]
print(f"\nDana/Neo neighbours: {len(d)} pairs, {d.recording.nunique()} recordings, {d.date.nunique()} days | Neo then Dana {(d.c == i).sum()}, Dana then Neo {(d.c == j).sum()} | median gap {d.gap.median():.2f}s, overlapping {(d.gap < 0).mean():.0%}")
for a in ("SW_Neo", "SW_Luna", "SW_Nikita", "SW_Nana"):
    k = TYPES.index(a); e = g[g.pair & (((g.c == k) & (g.prev != k)) | ((g.c != k) & (g.prev == k)))]; print(a, "with any other type: overlapping", f"{(e.gap < 0).mean():.0%}", "median gap", round(e.gap.median(), 2))
