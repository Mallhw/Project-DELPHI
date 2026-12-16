def lead(e, q, rng=None):
    """Share of whistles with a burst ending from 0.35 s before to 0.1 s after their start; rng = random moments instead."""
    import numpy as np
    by = {k: g.z.to_numpy() for k, g in e[e.kind == "burst"].groupby(["file", "seg"])}; hit = np.zeros(len(q), bool)
    for n, (f, s, a, L) in enumerate(zip(q.file, q.seg, q.a, q.seg_s)):
        if (f, s) in by:
            if rng is not None: a = (a + rng.uniform(1, max(L - 1, 1.01))) % L
            z = by[f, s]; hit[n] = ((z >= a - .35) & (z <= a + .1)).any()
    return hit
