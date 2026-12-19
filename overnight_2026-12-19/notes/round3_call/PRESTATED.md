# Written before any interval was computed
Primary test: onset-to-onset intervals of all burst pairs within a clip, 50-1500 ms, pooled over years, found from broadband energy only.
- Discovery = files with even index in sorted list, held-out = odd index.
- Null A: bursts re-placed uniformly in their clip, no overlap. Null B (the one that decides "sharp peak"): onsets jittered by +-150 ms, which keeps clustering but destroys fixed spacing.
- Statistic: max over 40 ms windows (10 ms steps) of (obs-null mean)/sd; p from the same maximum in null sets.
- Pass = p<0.01 in discovery AND the window found there gives p<0.01 in held-out.
- The 330 ms value is not used anywhere in the finder.
