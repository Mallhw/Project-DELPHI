import json, pickle, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.signal import savgol_filter
SW = ['SW_Luna', 'SW_Neo', 'SW_Nikita', 'SW_Nana', 'SW_Yosefa', 'SW_Dana', 'SW_Shy']
COL = dict(zip(SW, ['#E69F00', '#56B4E9', '#009E73', '#D55E00', '#CC79A7', '#0072B2', '#B8A600'])); CLS = {1: '#1b9e77', 0: '#9a9a9a', -1: '#7570b3'}
E = pd.read_parquet('elements_theta1.0.parquet'); S = pd.read_parquet('S_theta1.0.parquet'); B = pd.read_parquet('bout2021_elements.parquet')
C = pickle.load(open('contours_hr.pkl', 'rb')); con = {w: (t, f) for w, t, f in C['lab'] + C['bout']}
fig = plt.figure(figsize=(19, 15)); gs = fig.add_gridspec(3, 6, height_ratios=[1, 1.35, 1.15], hspace=.62, wspace=.45)
# A: examples
ex = {}
for t in ['SW_Luna', 'SW_Neo', 'SW_Nikita', 'SW_Nana', 'SW_Yosefa']:
    g = S[S.type == t]; n = g.groupby('wid').size(); ex[t] = n[n == n.median()].index[0]
ex['2021_upsweep'] = B.groupby('wid').size().pipe(lambda n: n[n == 3].index[0])
for k, (t, w) in enumerate(ex.items()):
    a = fig.add_subplot(gs[0, k]); tt, ff = con[w]; g0 = tt[0]
    for _, e in E[E.wid == w].iterrows():
        m = (tt - g0 >= e.t0 - 1e-4) & (tt - g0 <= e.t1 + 1e-4); a.plot(tt[m] - g0, ff[m] / 1000, color=CLS[e.cls], lw=3.2, solid_capstyle='butt')
        a.axvline(e.t0, color='#ddd', lw=.8, zorder=0)
    a.set_title(('2021 upsweep loop' if t == '2021_upsweep' else t[3:]) + f' · {len(E[E.wid == w])} elements', fontsize=10, loc='left'); a.set_ylim(3, 17); a.set_xlabel('s', fontsize=8); a.tick_params(labelsize=8)
    if k == 0: a.set_ylabel('pitch (kHz)')
fig.axes[0].set_title('A · contours cut into elements (rule: slope of smoothed log-pitch > +1 oct/s = rise, < -1 = fall, else flat; pieces < 40 ms merged)\n\nLuna · ' + str(len(E[E.wid == ex['SW_Luna']])) + ' elements', fontsize=10, loc='left')
fig.axes[0].title.set_fontweight('normal')
for c, n in [(1, 'rise'), (0, 'flat'), (-1, 'fall')]: fig.axes[0].plot([], [], color=CLS[c], lw=4, label=n)
fig.axes[0].legend(fontsize=8, frameon=False, loc='lower left')
# B: element map
a = fig.add_subplot(gs[1, :3])
for t in SW:
    g = S[S.type == t]; a.scatter(2 ** g.f0, 2 ** g.f1, s=6 + 30 * 2 ** g.ldur, color=COL[t], alpha=.45, lw=0, label=t[3:])
for r, mk in [('main rise', 'x'), ('low start', '+')]:
    g = B[B.role == r]; a.scatter(2 ** g.f0, 2 ** g.f1, s=22, color='black', marker=mk, lw=1, alpha=.7, label=f'2021 {r}')
a.plot([3, 17], [3, 17], color='#bbb', lw=1, ls='--'); a.set_xscale('log'); a.set_yscale('log'); ticks = [4, 5, 6, 8, 10, 12, 16]
a.set_xticks(ticks); a.set_xticklabels(ticks); a.set_yticks(ticks); a.set_yticklabels(ticks); a.set_xlim(3.3, 17); a.set_ylim(3.3, 17)
a.set_xlabel('element start pitch (kHz)'); a.set_ylabel('element end pitch (kHz)'); a.text(12, 4.2, 'falls', color='#777'); a.text(4.2, 12, 'rises', color='#777'); a.text(10, 9, 'flats', color='#777', rotation=40)
a.legend(fontsize=8, ncol=5, frameon=False, loc='upper center', bbox_to_anchor=(.5, -.1), markerscale=1.5); a.set_title('B · all elements of 881 signature whistles; 2021 loops in black', fontsize=11, loc='left', weight='bold')
# D: usage heatmap (top clusters)
Cl = pd.read_csv('clusters_theta1.0.csv'); Cl = Cl[Cl.n_users >= 2].head(12)
U = pd.crosstab(S.type, S.c, values=S.wid, aggfunc='nunique').fillna(0).div(S.groupby('type').wid.nunique(), axis=0).reindex(SW)[Cl.c]
a = fig.add_subplot(gs[1, 3:]); im = a.imshow(U.to_numpy() * 100, cmap='Blues', vmin=0, vmax=80, aspect='auto')
a.set_yticks(range(7)); a.set_yticklabels([t[3:] for t in SW]); a.set_xticks(range(len(Cl)))
a.set_xticklabels([f"{r.kind.split()[0]} {r.start_kHz:.1f}→{r.end_kHz:.1f}k\n{r.dur_ms:.0f} ms" for r in Cl.itertuples()], fontsize=7.5, rotation=60, ha='right')
for i in range(7):
    for j in range(len(Cl)):
        v = U.iloc[i, j] * 100
        if v >= 10: a.text(j, i, f'{v:.0f}', ha='center', va='center', fontsize=7.5, color='white' if v > 45 else '#222')
a.set_title('D · element types used by ≥2 dolphins: % of each dolphin\'s whistles containing it', fontsize=11, loc='left', weight='bold')
# C: z-scores vs nulls
a = fig.add_subplot(gs[2, :2]); tests = [('sharing_theta1.0_swap.json', 'swap null'), ('sharing_theta1.0_swap_noshortflat.json', 'swap, no short flats'),
    ('sharing_theta0.6_swap.json', 'swap, θ=0.6'), ('sharing_theta1.6_swap.json', 'swap, θ=1.6'), ('sharing_theta1.0_scale.json', 'shape only (scale null)')]
mets = [('saving', 1, 'dictionary saving'), ('xnn', -1, 'closeness across dolphins'), ('shared', 1, '# shared types')]
for i, (f, nm) in enumerate(tests):
    J = json.load(open(f))
    for j, (m, sg, lab) in enumerate(mets):
        v = np.array([n[m] for n in J['null']]); z = sg * (J['real'][m] - v.mean()) / v.std(); a.scatter(z, i + (j - 1) * .2, color=['#1b9e77', '#d95f02', '#7570b3'][j], s=40, label=lab if i == 0 else None)
a.axvline(0, color='#999', lw=1); a.axvspan(-2, 2, color='#eee', zorder=0); a.set_yticks(range(len(tests))); a.set_yticklabels([t[1] for t in tests], fontsize=9); a.invert_yaxis()
a.set_xlabel('z vs null (positive = more sharing than chance; grey band = |z|<2)'); a.legend(fontsize=8, frameon=False, loc='lower right')
a.set_title('C · sharing beyond chance', fontsize=11, loc='left', weight='bold')
# E: recombination
R = pd.read_csv('recombination_pairs.csv'); F = pd.read_csv('recombination_within.csv')
a = fig.add_subplot(gs[2, 2:4]); a.scatter(R.element_overlap, R.sequence_overlap, color='#444', s=25, label='pairs of different dolphins')
a.scatter(F.eo, F.so, color='#d95f02', s=30, marker='s', label='same dolphin, two halves')
for r in R[R.element_overlap > .55].itertuples(): a.annotate(r.pair, (r.element_overlap, r.sequence_overlap), fontsize=7.5, xytext=(4, -3), textcoords='offset points')
a.plot([0, 1], [0, .65], color='#d95f02', lw=1, ls=':'); a.set_xlim(0, 1); a.set_ylim(0, .85); a.set_xlabel('element-type overlap'); a.set_ylabel('element-sequence (pair) overlap')
a.legend(fontsize=8, frameon=False, loc='upper left'); a.set_title('E · shared elements, mostly in different orders', fontsize=11, loc='left', weight='bold')
# F: 2021 typicality
a = fig.add_subplot(gs[2, 4:]); bins = np.linspace(0, 1, 21)
for r, c in [('main rise', 'black'), ('low start', '#888')]: a.hist(B[B.role == r].nn_pct, bins=bins, histtype='step', lw=2, color=c, density=True, label=f'2021 {r}')
a.axhline(1, color='#1b9e77', lw=1.5, ls='--', label='known elements (reference)'); a.set_xlabel('distance to nearest labelled element, percentile among known elements'); a.set_ylabel('density')
a.legend(fontsize=8, frameon=False, loc='upper left'); a.set_title('F · 2021 main rise is unlike any known element', fontsize=11, loc='left', weight='bold')
fig.suptitle('Are dolphin signature whistles built from shared building blocks? (OpenWhistle labelled set, Nov 2019–Mar 2020)', x=.01, ha='left', fontsize=14, weight='bold', y=.995)
fig.subplots_adjust(top=.93); fig.savefig('building_blocks.png', dpi=80, bbox_inches='tight')
