# Step 1: full-resolution pitch contours (hop 128 samples = 2.9 ms) for all labelled whistles and the 2021 bout loops.
import sys, io, glob, json, re, pickle, numpy as np, pyarrow.parquet as pq, soundfile as sf
from concurrent.futures import ProcessPoolExecutor
from scipy.signal import stft, medfilt
sys.path.insert(0, '/Users/matt/.claude/jobs/8f945097/tmp/contour'); from track import runs   # same run-splitting rule as before
def track_hr(y, sr, fmin=3000, fmax=16000):
    f, t, Z = stft(y, sr, nperseg=512, noverlap=384)          # same as track.py: hop 128 -> 2.9 ms at 44.1 kHz
    P = np.abs(Z); b = (f >= fmin) & (f <= fmax); Pb = P[b]; fb = f[b]
    k = Pb.argmax(0); pk = Pb.max(0); snr = 20 * np.log10(pk / (np.median(Pb, 0) + 1e-12))
    kk = np.clip(k, 1, len(fb) - 2); a, c, d = Pb[kk - 1, range(len(kk))], Pb[kk, range(len(kk))], Pb[kk + 1, range(len(kk))]
    fr = fb[kk] + 0.5 * (a - d) / (a - 2 * c + d + 1e-12) * (fb[1] - fb[0]); return t, fr, snr
def lab(f):
    out = []
    for r in pq.read_table(f, columns=['whistle_name', 'audio']).to_pylist():
        y, sr = sf.read(io.BytesIO(r['audio']['bytes']), dtype='float32'); y = y if y.ndim == 1 else y.mean(1)
        R = runs(*track_hr(y, sr))
        if R: tt, ff = max(R, key=lambda z: z[0][-1] - z[0][0]); out.append((r['whistle_name'], tt.astype(np.float32), ff.astype(np.float32)))
    return out
def bout(w):
    y, sr = sf.read(w, dtype='float32'); n = w.split('/')[-1][:-4]
    return [(f'{n}#{k}', tt.astype(np.float32), ff.astype(np.float32)) for k, (tt, ff) in enumerate(runs(*track_hr(y, sr))) if .3 <= tt[-1] - tt[0] <= 1.2]
if __name__ == '__main__':
    files = sorted(glob.glob('/Users/matt/Worker/data/openwhistle/classification/unbalanced/*.parquet'))
    html = open('/Users/matt/Worker/data/delphi-models/maps/bouts/index.html').read()
    meta = {m['name']: m for m in (json.loads(s) for s in re.findall(r'\{"n": *\d+,[^}]*\}', html))}
    wavs = [f'/Users/matt/Worker/data/delphi-models/maps/bouts/{n}.wav' for n, m in sorted(meta.items()) if m['year'] == 2021]
    with ProcessPoolExecutor(10) as ex:
        L = [r for o in ex.map(lab, files) for r in o]; B = [r for o in ex.map(bout, wavs) for r in o]
    pickle.dump(dict(lab=L, bout=B), open('contours_hr.pkl', 'wb'))
    print('labelled contours', len(L), '| 2021 bout loops', len(B), 'from', len(wavs), 'events')
