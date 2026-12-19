# One caller or two? Received-level (SNR) difference between paired whistles.
import sys, numpy as np, pandas as pd; sys.path.insert(0, 'structure'); from common import load
from scipy.stats import mannwhitneyu
rng = np.random.default_rng(0); W = load(); W['prev_snr'] = W.groupby('recording').snr_db.shift(); W['ov_len'] = W.run_end - W.start_s
W['dsnr'] = (W.snr_db - W.prev_snr).abs()
G = {'A. quick self-repeat (same type, no overlap, gap <1 s) ~ one dolphin': ~W.overlap & (W.type == W.prev_type) & (W.gap < 1),
     'B. overlap, DIFFERENT types (>100 ms) ~ two dolphins': W.overlap & (W.type != W.prev_type) & (W.ov_len > .1) & W.prev_type.notna(),
     'C. overlap, SAME type (>100 ms) ~ ?': W.overlap & (W.type == W.prev_type) & (W.ov_len > .1)}
D = {k: W.loc[m, 'dsnr'].dropna().to_numpy() for k, m in G.items()}
for k, v in D.items(): print(f'{k}: n={len(v)}, median level difference {np.median(v):.1f} dB, share >3 dB {np.mean(v > 3):.0%}, >6 dB {np.mean(v > 6):.0%}')
a, b, c = D.values()
print(f'\nC vs A (one dolphin): p={mannwhitneyu(c, a).pvalue:.2g};  C vs B (two dolphins): p={mannwhitneyu(c, b).pvalue:.2g}')
# where does C sit between A and B? fraction of the way, using medians
print(f'C sits {(np.median(c) - np.median(a)) / (np.median(b) - np.median(a)):.0%} of the way from "one dolphin" to "two dolphins" (by median)')
# per type for C
C = W[G['C. overlap, SAME type (>100 ms) ~ ?']].dropna(subset=['dsnr']); A = W[G[list(G)[0]]].dropna(subset=['dsnr'])
for t in ['SW_Luna', 'SW_Neo', 'NSW_1', 'SW_Nikita']:
    c1, a1 = C[C.type == t].dsnr, A[A.type == t].dsnr
    if len(c1) >= 15: print(f'  {t:10s}: same-type overlap {c1.median():.1f} dB (n={len(c1)}) vs self-repeat {a1.median():.1f} dB (n={len(a1)}), p={mannwhitneyu(c1, a1).pvalue:.2g}')
