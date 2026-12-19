# Simple spectral-peak pitch tracker, applied identically to labelled clips and to bout events.
import numpy as np
from scipy.signal import stft, medfilt
def track(y, sr=44100, fmin=3000, fmax=16000):
    f, t, Z = stft(y, sr, nperseg=512, noverlap=384); P = np.abs(Z); b = (f >= fmin) & (f <= fmax); Pb = P[b]; fb = f[b]
    k = Pb.argmax(0); pk = Pb.max(0); snr = 20 * np.log10(pk / (np.median(Pb, 0) + 1e-12))
    # parabolic refinement
    kk = np.clip(k, 1, len(fb) - 2); a, c, d = Pb[kk - 1, range(len(kk))], Pb[kk, range(len(kk))], Pb[kk + 1, range(len(kk))]
    off = 0.5 * (a - d) / (a - 2 * c + d + 1e-12); fr = fb[kk] + off * (fb[1] - fb[0])
    return t, fr, snr
def runs(t, fr, snr, thr=14, jump=700, gap=4, mindur=0.2):
    """split into continuous whistles: voiced frames with small frequency jumps, bridging gaps of <= gap frames"""
    v = snr > thr; out = []; cur = []; miss = 0
    for i in range(len(t)):
        if v[i] and (not cur or abs(fr[i] - fr[cur[-1]]) < jump * (1 + miss)):
            cur.append(i); miss = 0
        else:
            miss += 1
            if cur and miss > gap:
                if t[cur[-1]] - t[cur[0]] >= mindur: out.append(cur)
                cur, miss = ([i], 0) if v[i] else ([], 0)
    if cur and t[cur[-1]] - t[cur[0]] >= mindur: out.append(cur)
    return [(t[c], medfilt(fr[c], 5)) for c in out]
def feat(tt, ff, n=30):
    x = np.interp(np.linspace(tt[0], tt[-1], n), tt, ff) / 1000; return x, tt[-1] - tt[0]
