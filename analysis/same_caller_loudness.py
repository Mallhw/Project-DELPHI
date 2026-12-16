"""Loudness as a rough caller test: neighbours from one dolphin should be about equally loud (expert labels, unmistakable whistles)."""
import sys
from common import *
rng = np.random.default_rng(0); D = Path(sys.argv[1]); w = whistles(); P = pd.read_parquet(D / "derived/label_predictions.parquet").set_index("whistle_id").loc[w.whistle_id]
cl = TYPES[:8] + ["other"]; p = P[cl].to_numpy(); w["sure"] = (np.array(cl)[p.argmax(1)] == w.type) & (p.max(1) >= .8)
w["pt"], w["ps"], w["pok"] = w.type.shift(), w.snr_db.shift(), w.sure.shift(fill_value=False)
q = w[w.sure & w.pok & w.gap.between(.25, 4)].copy(); q["d"] = (q.snr_db - q.ps).abs(); q["pair"] = [" + ".join(sorted((a, b))) for a, b in zip(q.pt, q.type)]
pool = {k: g.snr_db.to_numpy() for k, g in w[w.sure].groupby(["recording", "type"])}


def null(g):   # same two types from the same recording, but not neighbours
    return np.median([abs(rng.choice(pool[r, a]) - rng.choice(pool[r, b])) for r, a, b in zip(g.recording, g.pt, g.type)])


for k, g in q.groupby("pair"):
    if len(g) >= 15: n = [null(g) for _ in range(500)]; print(f"{k:24s} n={len(g):4d} rec={g.recording.nunique():3d} loudness difference {g.d.median():.1f} dB | same recording, not neighbours {np.mean(n):.1f} | p(closer)={p_value(-g.d.median(), -np.array(n)):.4f} | gap {g.gap.median():.2f}s")
same, diff = q[q.type == q.pt], q[(q.type != q.pt) & ~q.pair.eq("SW_Dana + SW_Neo")]; dn = q[q.pair == "SW_Dana + SW_Neo"]
print("same type", same.d.median().round(2), "| Dana+Neo", dn.d.median().round(2), "| all other mixed", diff.d.median().round(2), len(diff))
from scipy.stats import mannwhitneyu
print("Dana+Neo vs other mixed p", mannwhitneyu(dn.d, diff.d).pvalue.round(4), "| vs Neo+Neo p", mannwhitneyu(dn.d, q[q.pair == "SW_Neo + SW_Neo"].d).pvalue.round(4))
