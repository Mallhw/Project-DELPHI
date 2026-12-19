# Plan written before any overlap number was computed by me (19 Dec 2026)
Already known beforehand: pilot ratios (0.82/0.84); note 04 reported an exploratory Oltremare check, any-overlap 61 vs 61.2 expected under within-file rotation. So Part 2 is not fully blind.

## Part 2 primary test (Oltremare labels)
Events: BPS (burst) starts. Whistles: W or MW label intervals. Statistic: count of burst starts inside a whistle / expected.
Timeline: files joined by clock time in the file name; labels at their own times.
- Null A (primary): all burst times in a 5-min file shifted together, by +-60 to 240 s, wrapped in the file. 5,000 draws.
- Null B (primary, must agree): intervals between successive burst starts permuted within file (leading/trailing gaps included).
- Sensitivity: local shift +-5 to 30 s (keeps minute-scale activity); cross-file shift; 10-min blocks for intervals.
Replicated = ratio < 1 with both primary nulls at two-sided p < 0.05. Contradicted = 95% interval excludes 0.83. Otherwise uninformative.
Power is computed by thinning synthetic bursts at 0.83 before reading the result as "no effect".
Annotator check: gap/overlap of labels of all types, simultaneous labels, and detector-found bursts unlabelled inside vs outside whistles.
## Part 2 audio test
Pilot's burst detector (same thresholds, audio resampled to 96 kHz) on every file available; human whistle labels as whistle times. Same nulls.

## Part 1
Main re-test: bursts as in pilot, whistles as ridge-measured edges, counts pooled over both halves, separately by half.
Nulls: rotation (old), gap permutation within clip, swap between clips matched on year, hydrophone, length, whistle fraction (time not scaled; kept only if it fits), position-matched intensity.
Null accepted only if synthetic no-interaction data built with clip-edge structure gives ratio 0.97-1.03 and false positives <= 7%.
Survives = ratio < 1, 95% interval excludes 1, in both halves with the calibrated nulls, AND masking-only ratio interval excludes the observed ratio.
## Added after first Part 1 run, before the test itself was run
Planting showed the burst itself hides the whistle from the ridge (artefact ratio ~0.9), and measured avoidance grows with burst loudness. So the deciding Part 1 test is
"was a whistle in progress 60 ms BEFORE the burst onset" (21 ms ridge window does not touch the burst), same nulls, same test on planted bursts. Full lag curve -1.5..+1.5 s is descriptive.
