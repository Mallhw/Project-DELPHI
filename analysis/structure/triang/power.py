import sys, numpy as np, pandas as pd; sys.path.insert(0, 'structure/triang'); from gcc import load, gcc, SR
from concurrent.futures import ProcessPoolExecutor
if __name__ == '__main__':
    R = pd.read_parquet('structure/triang/gcc.parquet'); C = R[R.kind == 'control'].sample(30, random_state=0); S = R[R.kind == 'same window'].sort_values('pnr', ascending=False).head(5)
    need = {}
    for _, r in pd.concat([C, S]).iterrows(): need.setdefault(r.fa, set()).add(r.ra); need.setdefault(r.fb, set()).add(r.rb)
    with ProcessPoolExecutor(8) as ex: A = {k: v for o in ex.map(load, [(f, sorted(x)) for f, x in need.items()]) for k, v in o.items()}
    res = {s: [] for s in ['0 dB', '-10 dB', '-20 dB']}; lags = []
    rng = np.random.default_rng(0)
    for _, r in C.iterrows():
        a = A[(r.fa, r.ra)][0]; b = A[(r.fb, r.rb)][0]; n = min(len(a), len(b)); a, b = a[:n], b[:n]; d = int(.0123 * SR)
        for s, g in [('0 dB', 1), ('-10 dB', .316), ('-20 dB', .1)]:
            x = np.r_[np.zeros(d), a[:-d]] * g * b.std() / (a.std() + 1e-12) + b    # simulated 2nd hydrophone: delayed, weaker copy of a, plus b's noise
            lag, pnr = gcc(a, x); res[s].append(pnr); lags.append(abs(lag * 1000 + 12.3) < .05) if s == '0 dB' else None
    base = C.pnr
    print(f'controls (not simultaneous): peak-to-noise median {base.median():.0f}, max {base.max():.0f}')
    for s, v in res.items(): print(f'simulated simultaneous pair, shared sound at {s}: median {np.median(v):.0f}, beats max control in {np.mean(np.array(v) > R[R.kind == "control"].pnr.max()):.0%}')
    print(f'true delay (12.3 ms) recovered at 0 dB: {np.mean(lags):.0%}')
    print('\ntop identical-window pairs (best candidates):'); print(S[['year', 'ch_a', 'ch_b', 'start', 'dur', 'lag_ms', 'pnr']].round(2).to_string(index=False))
