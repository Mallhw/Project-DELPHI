# Recombination: dolphins that share element TYPES - do they also share the same element SEQUENCES (= similar whole whistles),
# or do they put shared elements into different sequences (= building blocks recombined)?
import numpy as np, pandas as pd, itertools
S = pd.read_parquet('S_theta1.0.parquet').sort_values(['wid', 'pos']); SW = ['SW_Luna', 'SW_Neo', 'SW_Nikita', 'SW_Nana', 'SW_Yosefa', 'SW_Dana', 'SW_Shy']
short = (S.cls == 0) & (2 ** S.ldur < .08); S = S[~short]                     # ignore generic short flats
uni = {t: S[S.type == t].c.value_counts(normalize=True) for t in SW}
seqs = S.groupby('wid').agg(type=('type', 'first'), seq=('c', lambda x: tuple(x)))
def bigr(t):
    b = [(s[i], s[i + 1]) for s in seqs[seqs.type == t].seq for i in range(len(s) - 1)]; return pd.Series(b).value_counts(normalize=True) if b else pd.Series(dtype=float)
bi = {t: bigr(t) for t in SW}
ov = lambda a, b: float(np.minimum(a, b.reindex(a.index).fillna(0)).sum())
rows = []
for a, b in itertools.combinations(SW, 2):
    rows.append(dict(pair=f"{a[3:]}–{b[3:]}", element_overlap=ov(uni[a], uni[b]), sequence_overlap=ov(bi[a], bi[b])))
R = pd.DataFrame(rows).sort_values('element_overlap', ascending=False); R['ratio'] = R.sequence_overlap / R.element_overlap
print(R.round(2).to_string(index=False)); R.to_csv('recombination_pairs.csv', index=False)
# whole-sequence sharing: identical element-type sequences used by >=2 dolphins
full = seqs.groupby('seq').type.agg(lambda x: sorted(set(x))); full = full[full.map(len) >= 2]
print(f'\nexact element sequences used by >=2 dolphins: {len(full)}', {' '.join(map(str, k)): [t[3:] for t in v] for k, v in full.head(12).items()})
print('share of whistles whose full sequence is also used by another dolphin:', f"{seqs.seq.isin(full.index).mean():.0%}")
# reference: same dolphin, two random halves of its whistles (= what "same whole whistle" looks like)
rng = np.random.default_rng(0); ref = []
for t in SW:
    w = seqs[seqs.type == t]
    for r in range(20):
        m = rng.random(len(w)) < .5; A, B = w[m], w[~m]
        ua = pd.Series([c for s in A.seq for c in s]).value_counts(normalize=True); ub = pd.Series([c for s in B.seq for c in s]).value_counts(normalize=True)
        ba = pd.Series([(s[i], s[i + 1]) for s in A.seq for i in range(len(s) - 1)]).value_counts(normalize=True); bb = pd.Series([(s[i], s[i + 1]) for s in B.seq for i in range(len(s) - 1)]).value_counts(normalize=True)
        ref.append(dict(type=t, eo=ov(ua, ub), so=ov(ba, bb)))
F = pd.DataFrame(ref).groupby('type').mean(); F['ratio'] = F.so / F.eo
print('\nwithin-dolphin halves (same whole whistle):'); print(F.round(2).to_string()); print('median within ratio', round(F.ratio.median(), 2), '| median cross-dolphin ratio', round(R.ratio.median(), 2))
top = R[R.element_overlap >= .4]; print('cross pairs with element overlap >= 0.4: median ratio', round(top.ratio.median(), 2), 'n', len(top))
F.to_csv('recombination_within.csv')
