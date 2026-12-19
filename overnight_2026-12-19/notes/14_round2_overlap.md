# Same-type overlaps: two whistles at once, or one labelled twice?

2026-12-19. Scripts, ratings, keys and tables: `round2_overlap/`. No web sources used.

## Verdict

**They are almost all one animal's sound labelled twice, not two whistles at once.** Note 06's reading is right; note 13's test 4 is not supported.

Same-type label overlaps longer than 300 ms (460 pairs):

| What the overlap span holds | Share | Basis |
|---|---|---|
| One whistle with two labels | about half (48/100) | blind rating |
| Successive loops or whistles, with label windows running across them | about half (52/100) | blind rating |
| Two separate tracks at once | 0/100 blind sample (95% CI 0-3.7%); 9 found in all 460, about 2% | blind rating, then detector plus rating |
| Two tracks that could both be the labelled whistle | 1 candidate in 460 | viewed after unblinding |

- The line between the first two rows is soft. The line between them and "two at once" is not.
- In the 9 real cases the second track is usually a *different* whistle that happens to be there, so even these are not matching.
- **The 1.75x same-type excess is a labelling effect.** Two windows on one sound always share a type. Among confirmed two-track pairs, same-type is 9 against 7.1 expected (p = 0.24).
- **This does not show that dolphins never match.** It shows these label overlaps are not evidence that they do. Annotators also leave real overlaps unlabelled: 4 of 40 "single" whistles had a second one sounding.

![Examples](round2_overlap/overlap_examples.png)

*Bars are the two label windows. A-E: same-type overlaps with one sound at a time. F: the only candidate for two similar whistles. G: same label, but the second track is a different whistle. H: a real overlap of different types. I: synthetic mix of two Luna whistles, showing what matching would look like.*

## 1. Pairs and timing

| Overlap | Same type | Different type |
|---|---|---|
| Over 100 ms | 683 | 179 |
| Over 300 ms | 460 | 109 |

Counts use every overlapping pair; note 13 used neighbours only (667 and 459).

- **The clips hold the same audio.** After allowing a sub-sample shift, 99% of the 862 pairs correlate above 0.99 over the shared span (median 0.999, minimum 0.91).
- Label times are right to within about 1 ms, with equal gain. Each pair was stitched into one continuous stretch.

## 2. Automatic two-track detector

It traces pitch ridges from 4.5 to 21 kHz. It confirms a pair when two ridges coexist for at least 80 ms inside the overlap, after removing:
- harmonics (2:1, 3:1, and 3:2 when the fundamental is visible);
- echoes (the same contour within 150 ms, weaker);
- reverberant tails.

Settings were tuned on one synthetic set and frozen, then scored on a second random draw. Both draws come from the same pool of whistles, so this is not fully independent.

**Sensitivity:** mixtures of two real whistles from the same recording, truly overlapping for at least 80 ms.

| Second whistle's level | Same type (n = 162) | Different type (n = 163) |
|---|---|---|
| Equal | 77% | 77% |
| -5 dB | 75% | 70% |
| -10 dB | 55% | 56% |
| -15 dB | 39% | 44% |
| -20 dB | 28% | 29% |

**False alarms:**

| Test | Rate |
|---|---|
| Single whistles | 6.0% (24/400; 4.1-8.8%), including some real unlabelled second whistles |
| Added echoes, -13 / -8 / -3 dB | 4.5 / 5.5 / 9% (n = 200 each) |
| Two successive whistles plus echoes, -13 / -8 / -3 dB | 7 / 7 / 14% (n = 197 each) |

So the detector alone cannot measure a rate near 2%. Its raw rate on same-type pairs over 300 ms (41/460, 8.9%) is close to its false-alarm rate.

## 3. Blind rating

The first pass had 230 shuffled spectrograms with no labels, types or counts. The rater was an AI model reading images, not a bioacoustician.

| Group | n | One track | Loops or successive | Two tracks | Unclear |
|---|---|---|---|---|---|
| Same type, over 300 ms | 100 | 48 | 52 | **0** | 0 |
| Same type, 100-300 ms | 30 | 8 | 21 | **0** | 1 |
| Different type, over 300 ms | 38 | 20 | 13 | **5** | 0 |
| Different type, 100-300 ms | 22 | 8 | 12 | **1** | 1 |
| Single-whistle controls | 40 | 34 | 0 | **4** | 2 |

- Same against different type, over 300 ms: 0/100 against 5/38, p = 0.001 (Fisher).
- **Most different-type overlaps are not simultaneous either.**
- **Consistency:** a re-shuffled 60 gave kappa 0.96 (59/60 agreed). That overstates it: both passes were in one session, and the 60 happened to include no two-track case. In the third set, 10 pairs were seen again and all 10 got the same two-track answer, 4 of them "two".
- **Can the rater see matching?** A third shuffled set of 150 held every detector hit, 24 detector misses and 60 synthetic same-type mixtures. The rater found 49/60 mixtures (82%): 43/48 down to -15 dB, 6/12 at -20 dB. Some mixtures showed a step in background noise, so they were not fully disguised.

Same-type pairs over 300 ms, all ratings combined:

| Detector | Pairs | Rated | Two tracks |
|---|---|---|---|
| Hit | 41 | 41 | 9 |
| No hit | 419 | 121 | 0 (95% CI 0-3.1%) |

That gives 9/460 = 2.0% (CI 1.0-3.7%). Allowing for pairs not rated and for missed quiet whistles, the true figure could be a little higher but is unlikely to exceed about 5%.

## 4. Does same-type overlap still exceed chance?

Null: each pair's partner type is drawn from that recording's own type mix. Synthetic detection rates were nearly equal for same and different types, so no reweighting was needed.

| Overlaps over 300 ms | Same type | Expected (95% range) | Ratio (95% CI) | p |
|---|---|---|---|---|
| All label pairs | 460 of 569 | 251 (231-271) | 1.83 (1.68-2.02) | 0.0001 |
| Detector only (pre-stated test) | 41 of 60 | 25 (19-32) | 1.62 (1.34-1.95) | 0.0002 |
| **Detector and rating** | **9 of 20** | **7.1 (3-11)** | **1.27 (0.62-2.25)** | **0.24** |

- **The pre-stated detector-only test still shows an excess, and that is misleading.** 32 of its 41 same-type hits showed no second whistle when rated blind. Single sounds labelled twice are nearly all same-type, so false alarms pile up there. Adding the rating step was decided after seeing this.
- With 20 pairs the test is weak: it cannot rule out a twofold excess.
- Over 100 ms the result is the same: 10 of 23 against 7.7 expected, p = 0.19.

**Timing null.** Runs of whistles were shifted at random within the recording, their audio mixed, and the same detector applied.

| Shift | Same-type confirmed, expected | Observed: detector / after rating |
|---|---|---|
| Up to 10 s | 84 | 41 / 9 |
| Up to 30 s | 67 | 41 / 9 |
| Whole recording | 10 | 41 / 9 |

Real same-type overlap is at or below chance, never above it. **Do not read the shortfall as avoidance:** annotators skip some real overlaps, and one animal rarely whistles over itself.

## 5. The real two-track same-type cases

Ten exist: nine over 300 ms and one shorter. All were viewed unblinded with their tracks.

- **Nine of the ten:** the second track has a different contour from the labelled whistle, such as a rising whistle crossing a fall. Both labels sit on one sound, or the second sound is unlabelled or mislabelled.
- **One candidate** (`Exp_15_Feb_2020_0945am`, Dana/Dana, labels 0.40 s apart; panel F). Two falling whistles run together for about 0.4 s. The contours match to about 170 Hz (median) at a 0.51 s lag, but they bend differently at the end.
- A 0.5 s lag is too long for a typical nearby reflection. One smooth fall also resembles many others, so this is weak evidence of matching.
- One case cannot support a lag or similarity distribution.
- **Close copies under 150 ms apart** would be classed as echoes. The detector cannot tell a fast copy from a multipath reflection.

## Limits

- Labels name whistle shapes, not callers. Nothing here says who called.
- No two labels start less than 0.4 s apart, so close matching could not appear in these data.
- Second whistles more than about 15 dB quieter are often missed.
- Pairs come from shared recordings, so the intervals on proportions are slightly too narrow. The ratio intervals resample whole recordings.
- **Tests run:** 8 type-mix tests, 1 Fisher test and 12 timing-null comparisons (21 in all). No correction was applied. The conclusion rests on proportions rather than p-values.

## What to change

1. Withdraw headline 2 and test 4 of note 13 (whistles matched "far more than chance").
2. Merge overlapping same-type labels before any sequence, repetition or timing analysis. Repeat counts built on raw labels are probably inflated (not measured here).
3. To test matching, search the audio for two tracks at once and then type both, rather than starting from label overlaps.
