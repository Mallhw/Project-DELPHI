"""Do neighbouring whistles come from the same place? Uses arrival delays between two hydrophones (2023-24 only)."""
import sys
from common import *
rng = np.random.default_rng(0); D = Path(sys.argv[1]); o = pd.read_parquet(D / "derived/two_hydrophones.parquet"); o["ms"] = o.lag * 1000
o["k"] = o.f0 + "_" + o.s0.astype(str) + "|" + o.f1 + "_" + o.s1.astype(str)
o = o[(o.rival > 1.35) & (o.ms.abs() < 24)].sort_values(["k", "T"]).drop_duplicates(["k", "T"])
# a chance match of two different recordings gives random delays; keep segment pairs whose delays hang together
med = o.groupby("k").ms.transform("median"); n = o.groupby("k").ms.transform("size"); near = (o.ms - med).abs() < 6; ok = (n >= 3) & (near.groupby(o.k).transform("mean") >= .6); o = o[ok].copy()
print("located whistles", len(o), "in", o.k.nunique(), "segments;", o.type[o.conf >= .8].value_counts().to_dict())
o["dt"] = o.groupby("k")["T"].diff(); o["d"] = o.groupby("k").ms.diff().abs(); o["pt"] = o.groupby("k").type.shift(); o["pc"] = o.groupby("k").conf.shift()
q = o[(o.dt < 4) & (o.dt > .1)]; s = q[(q.conf >= .7) & (q.pc >= .7)].copy(); s["same"] = s.type == s.pt
print("\nchange in delay between neighbours less than 4 s apart (ms; 1 ms is about 1.5 m of path)")
print(s.groupby("same").d.describe(percentiles=[.25, .5, .75, .9]).round(2).to_string())
for t in (1.5, 3, 5): print(f"moved more than {t} ms:", s.groupby("same").d.agg(lambda v: (v > t).mean()).round(2).to_dict())
obs = s.d[~s.same].median() - s.d[s.same].median(); lab = s.same.to_numpy(); sh = []
for _ in range(5000): z = rng.permutation(lab); sh.append(np.median(s.d[~z]) - np.median(s.d[z]))
print("median difference", round(obs, 2), "p", p_value(obs, sh), "recordings with mixed pairs", s[~s.same].k.nunique())
s["pair"] = [" + ".join(sorted((a, b))) for a, b in zip(s.pt, s.type)]
print("\nby pair"); print(s.groupby("pair").d.describe(percentiles=[.25, .5, .75])[["count", "25%", "50%", "75%"]].round(2).to_string()); o.to_parquet(D / "derived/located.parquet")
