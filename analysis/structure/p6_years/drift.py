import sys, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, 'structure/p6_years'); from common import cc, F, labelled
from sklearn.neighbors import NearestNeighbors
Q = pd.read_parquet('structure/p6_years/assigned.parquet'); L = labelled()
G = ['2019 ch0', '2020 ch0', '2021 ch0', '2023 ch0', '2023 ch1', '2024 ch0', '2024 ch1']
# (b) per-type detectors: threshold = 1st pct of NN-distance from OTHER labelled types (1% FP); sensitivity on own type, NN restricted to other recordings
print('== (b) per-type detector (1% false-positive rate on other labelled types): detections per 1000 clean contours ==')
rows = {}; XQ = F(Q)
for t in ['SW_Luna', 'SW_Neo', 'SW_Nikita', 'SW_Nana', 'SW_Yosefa', 'SW_Dana', 'SW_Shy', 'NSW_1', 'NSW_3']:
    g = L[L.type == t]; o = L[L.type != t]; nn = NearestNeighbors(n_neighbors=1).fit(F(g))
    tau = np.quantile(nn.kneighbors(F(o))[0][:, 0], .01)
    sens = []
    for rec in g.recording.unique():
        tr, te = g[g.recording != rec], g[g.recording == rec]
        if len(tr): sens.extend(NearestNeighbors(n_neighbors=1).fit(F(tr)).kneighbors(F(te))[0][:, 0] <= tau)
    hit = (nn.kneighbors(XQ)[0][:, 0] <= tau) & ~Q.upsweep.to_numpy(); Q[f'hit_{t}'] = hit
    r = (pd.Series(hit).groupby(Q.grp.to_numpy()).mean() * 1000).round(1)[G]
    r['labelled 2019-20 expected'] = round(1000 * (L.type == t).mean() * np.mean(sens) + 10 * (1 - (L.type == t).mean()), 1); r['sensitivity'] = round(np.mean(sens), 2); rows[t] = r
P = pd.DataFrame(rows).T; print(P.to_string()); P.to_csv('structure/p6_years/persistence_per1000.csv')
print('(floor from false positives alone ≈ 10 per 1000 at most; "labelled expected" = what the 2019-20 labelled mix would give)')
for t in ['SW_Dana', 'SW_Shy']:
    h = Q[Q[f'hit_{t}'] & (Q.year >= 2021)]; print(f'{t}: {len(h)} detections after 2020:', h.grp.value_counts().to_dict())
Q.to_parquet('structure/p6_years/assigned_hits.parquet')
# (c) drift
print('\n== (c) drift of median contour vs labelled median; null = bootstrap 95th pct of |median of n labelled − labelled median| ==')
rng = np.random.default_rng(0); out = []
fig, ax = plt.subplots(2, 4, figsize=(20, 8), sharey=True); ax = ax.ravel(); cols = dict(zip(G, plt.cm.viridis(np.linspace(0, .9, len(G)))))
for a, t in zip(ax, ['SW_Luna', 'SW_Neo', 'SW_Nana', 'SW_Yosefa', 'SW_Nikita', 'NSW_1', 'SW_Dana']):
    g = L[L.type == t]; m0 = g[cc].median().to_numpy(); d0 = g.dur.median(); u = np.linspace(0, 1, 30)
    a.fill_between(u, g[cc].quantile(.25), g[cc].quantile(.75), color='0.85', label='labelled IQR'); a.plot(u, m0, 'k', lw=3, label=f'labelled median (n={len(g)})')
    for grp in G:
        for tier, sel in [('known', Q.tier == 'known'), ('known+amb', Q.tier != 'unknown')]:
            s = Q[(Q.grp == grp) & (Q.pred == t) & sel & ~Q.upsweep]
            if len(s) < 25: continue
            m = s[cc].median().to_numpy(); dist = np.abs(m - m0).mean()
            boot = [np.abs(g.sample(len(s), replace=True, random_state=int(rng.integers(1e9)))[cc].median().to_numpy() - m0).mean() for _ in range(300)]
            out.append(dict(type=t, grp=grp, tier=tier, n=len(s), dist_kHz=dist, null95=np.quantile(boot, .95), start=m[0], end=m[-1], start_lab=m0[0], end_lab=m0[-1], dur=s.dur.median(), dur_lab=d0))
            if tier == 'known+amb': a.plot(u, m, color=cols[grp], lw=1.8, label=f'{grp} (n={len(s)})')
    a.set_title(t[3:] if t.startswith('SW_') else t, loc='left'); a.legend(fontsize=7, frameon=False); a.grid(alpha=.2)
ax[-1].axis('off'); [a.set_ylabel('pitch (kHz)') for a in ax[::4]]; [a.set_xlabel('time (start → end, normalised)') for a in ax[4:]]
fig.suptitle('Median contour of each type by year/hydrophone (unlabelled, open-set assigned, known+ambiguous tiers) vs labelled 2019–20 (black, grey IQR)', x=.01, ha='left', weight='bold')
fig.tight_layout(); fig.savefig('structure/p6_years/drift.png', dpi=80)
D = pd.DataFrame(out); D['ratio'] = D.dist_kHz / D.null95; print(D[D.tier == 'known+amb'].round(2).to_string(index=False)); D.to_csv('structure/p6_years/drift.csv', index=False)
print('\nknown tier only (more selection, drift attenuated):'); print(D[D.tier == 'known'][['type', 'grp', 'n', 'dist_kHz', 'null95', 'ratio']].round(2).to_string(index=False))
