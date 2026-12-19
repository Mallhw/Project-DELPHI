# Are identically-timed pieces on different hydrophones the SAME moment? GCC-PHAT on raw 96 kHz audio.
import io, numpy as np, pandas as pd, pyarrow.parquet as pq, soundfile as sf
from scipy.signal import butter, sosfiltfilt
from scipy.signal.windows import tukey
from concurrent.futures import ProcessPoolExecutor
SR = 96000; SOS = butter(4, [2000, 40000], 'bandpass', fs=SR, output='sos'); MAXLAG = int(.2 * SR)
D = '/Users/matt/Worker/data/openwhistle/pretraining/data/'
def load(args):
    f, rows = args; t = pq.read_table(D + f, columns=['audio']); out = {}
    for r in rows:
        y, sr = sf.read(io.BytesIO(t.column('audio')[r].as_py()['bytes']), dtype='float32'); out[(f, r)] = (y if y.ndim == 1 else y[:, 0], sr)
    return out
def gcc(a, b):
    n = min(len(a), len(b)); w = tukey(n, .2); a, b = sosfiltfilt(SOS, a[:n]) * w, sosfiltfilt(SOS, b[:n]) * w; N = 1 << int(np.ceil(np.log2(2 * n)))
    A, B = np.fft.rfft(a, N), np.fft.rfft(b, N); R = A * np.conj(B); R /= np.abs(R) + 1e-12; c = np.fft.irfft(R, N)
    c = np.r_[c[-MAXLAG:], c[:MAXLAG + 1]]; ac = np.abs(c); z = int(.0002 * SR); ac[MAXLAG - z: MAXLAG + z + 1] = 0; k = np.argmax(ac); pnr = ac[k] / (np.median(ac) + 1e-12)
    return (k - MAXLAG) / SR, pnr
if __name__ == '__main__':
    M = pd.read_parquet('structure/triang/meta.parquet'); rng = np.random.default_rng(0)
    Y = M[M.year.isin([2023, 2024])].copy(); Y['w'] = Y.year.astype(str) + '|' + Y.start_time.round(1).astype(str) + '-' + Y.end_time.round(1).astype(str)
    P = []
    for w, g in Y.groupby('w'):
        if g.hydrophone.nunique() > 1:
            for i in range(len(g)):
                for j in range(i + 1, len(g)):
                    if g.hydrophone.iloc[i] != g.hydrophone.iloc[j]: P.append(('same window', g.iloc[i], g.iloc[j]))
    # control: cross-channel, same year, no time overlap
    for _ in range(300):
        y = rng.choice([2023, 2023, 2023, 2024]); G = Y[Y.year == y]; a = G.sample(1, random_state=rng.integers(1e9)).iloc[0]
        B = G[(G.hydrophone != a.hydrophone) & ((G.start_time > a.end_time) | (G.end_time < a.start_time))]; P.append(('control', a, B.sample(1, random_state=rng.integers(1e9)).iloc[0]))
    need = {}
    for _, a, b in P:
        for x in (a, b): need.setdefault(x.file, set()).add(int(x.row))
    with ProcessPoolExecutor(8) as ex: AUD = {k: v for o in ex.map(load, [(f, sorted(r)) for f, r in need.items()]) for k, v in o.items()}
    out = []
    for kind, a, b in P:
        ya, sra = AUD[(a.file, int(a.row))]; yb, srb = AUD[(b.file, int(b.row))]
        if sra != SR or srb != SR: continue
        lag, pnr = gcc(ya, yb); out.append(dict(kind=kind, year=a.year, ch_a=a.hydrophone, ch_b=b.hydrophone, start=a.start_time, dur=min(a.end_time - a.start_time, b.end_time - b.start_time), lag_ms=lag * 1000, pnr=pnr,
                                                 fa=a.file, ra=int(a.row), fb=b.file, rb=int(b.row)))
    R = pd.DataFrame(out); R.to_parquet('structure/triang/gcc.parquet')
    thr = R[R.kind == 'control'].pnr.quantile(.99)
    print(f'control (cannot be simultaneous): n={(R.kind == "control").sum()}, peak-to-noise median {R[R.kind == "control"].pnr.median():.1f}, 99th pct {thr:.1f}, max {R[R.kind == "control"].pnr.max():.1f}')
    S = R[R.kind == 'same window']; hit = S[S.pnr > max(thr, 1.5 * R[R.kind == "control"].pnr.max())]
    print(f'identical-window pairs: n={len(S)}, peak-to-noise median {S.pnr.median():.1f}; clearly simultaneous (above every control): {len(hit)}')
    if len(hit):
        print(hit.groupby(['year', 'ch_a', 'ch_b']).agg(n=('pnr', 'size'), lag_ms_median=('lag_ms', 'median'), lag_ms_min=('lag_ms', 'min'), lag_ms_max=('lag_ms', 'max'), pnr_median=('pnr', 'median')).round(2).to_string())
