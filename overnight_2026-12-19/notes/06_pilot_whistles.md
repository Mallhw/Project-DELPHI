# Pilots: whistle structure and interaction in the labelled OpenWhistle data

2026-12-19. Scripts, logs and tables: `pilots_whistles/`. No audio model or web source was used.

## Bottom line

| Pilot | Verdict | Main number |
|---|---|---|
| 3. Turn-taking | **Best lead.** Different whistle types follow each other at 0.5-1 s more than chance. | 250 pairs against 157 expected (x1.59); discovery x1.46, held-out x1.72 |
| 3. Overlap avoidance | **Cannot be tested here.** No avoidance in the raw labels; an apparent one came from our own filter. | 200 overlaps against 177 expected, p = 0.07 |
| 2. Same-type neighbours | **Real but modest, and not evidence of matching.** One animal repeating itself explains it equally well. | Contours 15% closer at 0.25-1 s, 8% closer at 1-10 s |
| 2. Different types shifting towards each other | **Negative.** One hint was traced to the cut between whistles. | Follower shift towards the previous whistle at 0-1 s: 0.00 semitones, n = 232 |
| 1. Context-dependent variation | **Negative.** | 0 of 160 tests replicated |
| 4. Rhythm | **Negative.** No small-integer ratios and no sign of a clock. | 0 of 32 ratio tests replicated |
| 5. Drift over 4 months | **Negative.** | 0 of 105 tests replicated |

**Pursue:** the 0.5-1 s follow-on, but only with caller identity (hydrophone array, tags or video). These data cannot say whether two animals are exchanging whistles or one animal is switching type.

## Data and method

- 8,354 labels became **7,048 whistles** after joining same-type pieces less than 0.25 s apart. 841 of them have more than one piece.
- Pitch tests use 5,772 "clean" whistles: one piece, usable trace, no overlap with another whistle. Pitch is in semitones.
- Seven types are tested. NSW_2 (27), NSW_3 (45) and Shy (75) are too rare.
- **Split:** 131 discovery and 130 held-out recordings, matched on size. The same dates occur in both halves, so they are not fully independent.
- **Pass rule:** Benjamini-Hochberg q < 0.1 within a pilot family in discovery, then Bonferroni p < 0.05 and the same sign in held-out.
- **413 formal tests** in 14 families. Correcting all 413 together gives 23 discovery hits, of which 14 pass held-out Bonferroni: eight timing bins (across two jitter widths), three directed type pairs (Nana to Yosefa twice, Luna to Nikita once), two sub-type repetition tests, and one labelling artefact. Many are overlapping views of one effect, not 14 findings.
- Follow-up checks came after seeing results. They are exploratory and outside the 413.

### Two labelling artefacts found first
1. **No two labelled onsets are closer than 0.4 s** (minimum 0.400 s, then a flat count from there up). This looks like a labelling or detector floor. Faster replies cannot appear in these data, so all timing tests count only pairs at least 0.4 s apart, in real and shuffled data alike.
2. **819 of 1,037 overlapping neighbours have the same type.** In the 16 plotted examples many are label windows sliding along one loop series or cutting across neighbours (`overlap_examples.png`). Label ends are therefore unreliable, and same-type overlap must not be read as matching or chorusing.

## Pilot 1. Context-dependent variation: negative

Compared whistles of the same sub-type in the same recording, adjusting for SNR and trace contrast. Outcomes: mean pitch, start, end, end slope, range, duration, loop count. Predictors: previous type same or different, log gap, position in bout (bouts split at 10 s). p-values flip the sign of whole recordings.

- **142 tests:** 8 nominal hits in discovery (7 expected), 13 in held-out, none after correction. Effects do not agree between halves (r = -0.06).
- **Previous type's identity, 18 tests:** one discovery hit (Neo duration, R2 0.22), gone in held-out (R2 0.05, p = 0.83).
- The null is fairly tight. Effect of following a different type (n = 2,201, 497 of them after a different type):

| Outcome | Effect | 95% CI |
|---|---|---|
| Mean pitch | -0.05 semitones | -0.38 to +0.26 |
| Duration | +3% | -1% to +7% |
| End pitch | -0.47 semitones | -1.08 to +0.15 |

- End shape is the least well constrained; an effect under about 1 semitone could be missed.
- Loop count is crude: it counts label pieces, not true loops.
- **Near miss:** Neo whistles are longer after a longer pause within a bout (r = 0.19, n = 735; discovery p = 0.073, held-out p = 0.001). It holds above 1 s gaps (r = 0.22, n = 547), but not for Luna and not for 10-300 s gaps (r = -0.04, n = 286). It failed the pre-set rule.

## Pilot 2. Matching or accommodation

**Same type and sub-type, same recording.** Contour distance is adjusted for SNR and contrast and compared with contours shuffled within recording and sub-type. Negative means more alike. Both the shuffle and a recording-level test had to agree.

| Gap | n pairs | Contour | Duration | p (contour): discovery / held-out |
|---|---|---|---|---|
| 0.25-1 s | 299 | **-15%** | -20% | 0.004 / 0.011 |
| 1-10 s | 438 | **-8%** | -12% | 0.011 / 0.084 |
| 10-60 s (any pair) | 2,842 | -3% | -3% | 0.069 / 0.10 |
| 60-600 s (any pair) | 6,623 | +1% | +1% | 0.82 / 0.13 |

- 11 of 24 tests passed discovery. Only 2, both on duration (0.25-1 s, and 1-10 s against 60-600 s), passed the strict held-out rule. The contour effect has the same size in both halves (-14.8% and -15.0%) but misses the strict threshold.
- **Dependence on gap:** 0-1 s is not reliably closer than 1-10 s (difference -7%, p = 0.09). Finer bins fade smoothly, with no special matching window.
- **Sub-type repeats more than chance, and this replicated:** 44% at 0.25-1 s (11 points above shuffled, n = 1,106) and 38% at 1-10 s (6 points above, n = 1,639). p at most 0.0006 in both halves.
- **Reading:** this is persistence over seconds. Repetition by one animal, leftover loop pieces and true matching all predict it. Luna supplies 187 of the 299 fastest pairs.

**Different types.** 36 tests, 0 passed discovery.

- The later whistle does not move towards the earlier one: 0.00 semitones at 0-1 s (n = 232), -0.14 at 1-10 s (n = 500, p = 0.25).
- The *earlier* whistle seemed to move towards the *next* one (+0.78 semitones in mid-whistle pitch, n = 232, p = 0.003). It sits mostly at gaps below 0.25 s (+1.42, n = 56). At 0.25-1 s it is +0.34 (n = 178, p = 0.10), and with contour-confirmed labels -0.12 (n = 76, p = 0.49). Likely contamination at the cut or mislabelling, not anticipation.

## Pilot 3. Turn-taking

Counts pairs of different types by the gap from the end of one to the start of the next. In the null, each same-type run moves as a block by up to 5 s, which keeps each type's own rhythm and the local activity level.

| Gap | Observed | Expected | Ratio | Discovery / held-out |
|---|---|---|---|---|
| Overlap | 200 | 177 | 1.13 | 1.17 / 1.09, not significant |
| 0-0.25 s | 110 | 77 | 1.42 | 1.31 / 1.54, passed |
| 0.25-0.5 s | 107 | 78 | 1.36 | 1.47 / 1.26, failed held-out |
| **0.5-1 s** | **250** | **157** | **1.59** | **1.46 / 1.72, passed** |
| 1-2 s | 402 | 308 | 1.30 | 1.29 / 1.32, passed |
| 2-5 s | 858 | 868 | 0.99 | no effect |
| 5-10 s | 1,121 | 1,217 | 0.92 | failed held-out |

With 20 s jitter every bin up to 5 s is raised, including overlap (x1.54). That mostly shows that different types share the same active periods.

**Attempts to break the 0.5-1 s peak**

| Check | Ratio at 0.5-1 s |
|---|---|
| Drop easily confused pairs (Nana-Yosefa, Luna-Nikita) | 1.68 (n = 196) |
| Keep only whistles whose contour confirms the label* | 1.90 (n = 93) |
| Drop confused pairs and whistles sandwiched inside another type's run (A-B-A) | 1.61 (n = 99) |
| Same, with jitter of only 1.5 s | 1.48 |
| Also drop Neo-Dana | 1.53 (n = 86) |
| Also drop NSW_1 | 1.55 (n = 63) |

*Nearest-neighbour classifier on contours, trained on other recordings, 79% accurate.

The 1-2 s excess is weaker: x1.17 after dropping confused and sandwiched whistles, and x1.03 with 1.5 s jitter. The peak is therefore at 0.5-1 s. The 248 confirmed pairs at 0.5-2 s span 104 recordings and 52 dates, with at most 3.6% from one recording. Neo-Dana makes up 38% of them.

**Overlap avoidance: withdrawn.** With contour-confirmed labels, overlaps fall to x0.46-0.58 of chance, which looks like strong avoidance. But both contours confirm the label in only 16% of overlapping pairs, against 32-39% of pairs 0.5-10 s apart. The filter alone produces a deficit of about that size. Without the filter, overlap is at chance. Missed overlapping whistles would bias this further, so no claim is possible in either direction.

**Directed pairs.** Only Nana to Yosefa passed at 5 s jitter (36 against 15 at 0-1 s). This was already known and the two types are hard to tell apart (29% of Nana contours look like Yosefa). At 20 s jitter, Luna to Nikita and Dana to Neo also passed within their family, but Luna-Nikita is a confusable pair and Dana to Neo is not a hit once all 413 tests are corrected together.

## Pilot 4. Rhythm: negative

- **Integer ratios (1:1, 1:2, 2:1):** 32 tests including an evenness score, 0 passed discovery. n = 1,767 interval pairs for repeats and 458 for loop pieces.
- Repeats are irregular: median variation (CV) 0.57 across 339 runs. Their intervals are very slightly more even than intervals shuffled across recordings (mean distance from 1:1 of 0.158 against 0.170). Shuffling within recording removes about half of that.
- Loop pieces are steadier (CV 0.27 across 81 runs; Neo 0.13, n = 31), but no more even than intervals shuffled within the same recording and type. The steadiness is a typical tempo, not a pattern of ratios.
- **No clock signature:** gaps do not compensate for whistle length in repeats (r = -0.01, n = 2,818). Loop pieces show r = -0.66 in both halves, but that is expected when a misplaced label end lengthens one and shortens the other. Treat it as an artefact.

## Pilot 5. Drift, Nov 2019 to Mar 2020: negative

Daily means over 120 days (up to 69 dates per type), adjusted for sub-type, SNR and contrast. Nulls permute days and whole weeks, and the larger p is kept.

- 42 plain tests, 42 after subtracting the other types on the same date, 21 on sub-type shares: **none passed**. Effects do not agree between halves (r = -0.04 and -0.09).
- Largest plain change: Dana duration, +0.39 SD per 100 days (p = 0.17). Four winter months is a short window, so slow drift is not excluded.

## Limits

- **Types are not callers.** Every interaction result could come from one animal.
- Labels partly come from contour clustering, so contour similarity within a type is partly built in.
- The 0.4 s floor, unreliable label ends and missed overlaps limit all fast-timing work.
- The jitter null fixes local activity only down to its width. A general tendency to whistle in very short bursts could still contribute to the 0.5-1 s peak.
- Permutation p-values bottom out at about 0.0005 (timing, contour) or 0.0002 (sub-type).
- The 2019-2024 detections were not used for replication. They keep only one whistle when two overlap, and type predictions are unreliable across years and hydrophones.

## What to do next

1. Ask the authors how onsets were proposed (the 0.4 s floor) and whether any session has caller localisation or video.
2. With callers known, test whether the 0.5-1 s follow-on crosses animals. This is the one result worth that effort.
3. Re-annotate about 200 cross-type pairs at 0-1 s blind to type order, including every overlap, to settle overlap avoidance.
4. Drop small-integer rhythm, drift within this season, and previous-whistle effects on pitch. Revisit Neo duration against pause only with new data.

## Files

`prep.py` (joining and split), `p1_context.py` to `p5_drift.py` (formal tests), `followup.py`, `followup2.py`, `followup3.py` (exploratory), `all_tests.csv` (all 413 results), `*.log` (full output).
