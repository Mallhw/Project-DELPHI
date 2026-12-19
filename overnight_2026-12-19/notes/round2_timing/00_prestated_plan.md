# Pre-stated plan (written before any cross-type gap count was computed)
Seen so far: 00_context.md, marginal onset/gap histograms over all types. Not seen: 06, pilots_whistles.

Events: same-type labels in a recording with start - running end < 0.25 s are joined (end = running max).
Statistic S: consecutive events (sorted by start) of different type with gap = next start - previous end in [0.5,1.0) s.

PRIMARY TEST: S against a type-shift null. Unit = run of one type's events separated by < 10 s; each unit is moved
rigidly by a uniform offset within +/-5 s, sampled by MCMC subject to every pair of raw label onsets in the recording
being >= 0.400 s apart and starts staying inside the recording; joining is re-applied. This keeps each type's own timing
and respects the floor. Report obs/exp, two-sided permutation p, 95% CI from bootstrap over dates (72).
Threshold p < 0.01 and CI above 1.

Verdict rule:
 refuted   - primary fails, or no-interaction simulations give a similar ratio, or most inspected pairs are one whistle
 weakened  - primary passes but the excess is not specific to 0.5-1 s (contrast with the mean ratio at 0-0.5 and 1-2 s has CI
             including 1), or equals the same-type/any-type effect, or rests on a few recordings / one type pair, or bin choice
 survives  - otherwise

Secondary (all reported): event jitter +/-5 (naive; floor-obeying; plus matched cross-type overlap avoidance; +/-2, +/-10);
label shuffles within recording and bout; simulated null data through the same pipeline; same-type and any-type pairs;
leave-one-recording/date/type-pair out; disjoint-date halves; gap definition, bins, join threshold; spectrogram reading blind to class.
