# Step 2: cut contours into elements.  RULE (stated once, used everywhere):
#  1. resample the contour onto a uniform 2.9 ms grid, work in octaves: x = log2(f / 1 kHz)
#  0. quality: drop contours whose median pitch < 4.2 kHz or with > 30% of frames < 4 kHz (tracker stuck at the 3 kHz band edge)
#  2. smooth with a Savitzky-Golay filter (25 frames = 72 ms, order 2) and take its derivative = slope in octaves/s
#  3. hysteresis labelling: a RISE starts when slope > +theta and continues while slope > +theta/2 (FALL mirror); other frames FLAT
#     (theta = 1.0 oct/s main; 0.6 and 1.6 as robustness checks)
#  4. contiguous frames of one class form a piece; repeatedly merge the shortest piece < 40 ms into its longer neighbour
#  5. element features: start pitch, end pitch (octaves), log2 duration, curvature = mid-point minus straight line (octaves)
import pickle, numpy as np, pandas as pd
from scipy.signal import savgol_filter
def segment(tt, ff, theta=1.0, minlen=0.040):
    dt = 128 / 44100; g = np.arange(tt[0], tt[-1], dt)
    if len(g) < 30: return []
    fi = np.interp(g, tt, ff)
    if np.median(fi) < 4200 or np.mean(fi < 4000) > .3: return []
    x = np.log2(fi / 1000); xs = savgol_filter(x, 25, 2); sl = savgol_filter(x, 25, 2, deriv=1) / dt
    cls = np.zeros(len(sl), int); st = 0
    for i, v in enumerate(sl):
        if st == 1 and v <= theta / 2: st = 0
        if st == -1 and v >= -theta / 2: st = 0
        if st == 0: st = 1 if v > theta else -1 if v < -theta else 0
        cls[i] = st
    seg = [[cls[0], 0, 1]]
    for c in cls[1:]:
        if c == seg[-1][0]: seg[-1][2] += 1
        else: seg.append([c, seg[-1][1] + seg[-1][2], 1])
    m = int(round(minlen / dt))
    while len(seg) > 1 and min(s[2] for s in seg) < m:
        i = min(range(len(seg)), key=lambda k: seg[k][2])
        j = i - 1 if i == len(seg) - 1 else i + 1 if i == 0 else (i - 1 if seg[i - 1][2] >= seg[i + 1][2] else i + 1)
        a, b = min(i, j), max(i, j); seg[a] = [seg[j][0], seg[a][1], seg[a][2] + seg[b][2]]; del seg[b]
        k = 0                                                     # re-join neighbours that now share a class
        while k < len(seg) - 1:
            if seg[k][0] == seg[k + 1][0]: seg[k][2] += seg[k + 1][2]; del seg[k + 1]
            else: k += 1
    out = []
    for pos, (c, s, n) in enumerate(seg):
        e = s + n - 1; mid = s + n // 2
        out.append(dict(cls=int(c), pos=pos, n_el=len(seg), f0=xs[s], f1=xs[e], ldur=np.log2(n * dt), curv=xs[mid] - (xs[s] + xs[e]) / 2, t0=g[s] - g[0], t1=g[e] - g[0]))
    return out
def build(theta=1.0, minlen=0.040):
    C = pickle.load(open('contours_hr.pkl', 'rb'))
    W = pd.read_csv('/Users/matt/.claude/jobs/8f945097/tmp/delphi/.claude/worktrees/dates-and-order-breakdown/data/whistles.csv').set_index('whistle_id')
    rows = []
    for wid, tt, ff in C['lab']:
        if wid not in W.index: continue
        w = W.loc[wid]
        if (tt[-1] - tt[0]) < .5 * w.duration_s or (tt[-1] - tt[0]) < .1: continue      # tracker caught under half the whistle: drop
        for e in segment(tt, ff, theta, minlen): rows.append(dict(wid=wid, type=w.type, rec=w.recording, **e))
    for wid, tt, ff in C['bout']:
        for e in segment(tt, ff, theta, minlen): rows.append(dict(wid=wid, type='2021_upsweep', rec=wid.split('#')[0], **e))
    return pd.DataFrame(rows)
if __name__ == '__main__':
    for th in [0.6, 1.0, 1.6]:
        E = build(th); E.to_parquet(f'elements_theta{th}.parquet')
        w = E.groupby(['type', 'wid']).n_el.first().groupby('type').agg(['size', 'median', 'mean'])
        print(f'\ntheta={th}: {len(E)} elements from {E.wid.nunique()} whistles; class share', E.cls.value_counts(normalize=True).round(2).to_dict())
        print(w.round(2).to_string())
