# Round 2: does a different whistle type follow at 0.5-1 s?

**Verdict: weakened.** The excess is real in the labels. It is not a labelling-floor artefact and does not rest on a few recordings. But it is not a clean 0.5-1 s effect across types. Pairs involving the Dana type carry much of it, look-alike labels are more common at short gaps, and same-type whistles show a larger peak. It is not evidence of animals answering each other.

## Pre-stated primary test: passed
Plan, written before any cross-type count: `round2_timing/00_prestated_plan.md`. Same-type pieces < 0.25 s apart are joined. The statistic is consecutive whistles of different type with an end-to-start gap of 0.5-1 s. In the null, each run of one type moves rigidly within +/-5 s, no two labelled onsets may be closer than 0.400 s, and joining is re-applied. Intervals are 95% bootstraps over the 72 dates.

| | Observed | Expected | Ratio (95% CI) | p |
|---|---|---|---|---|
| **0.5-1 s (primary)** | **240** | **148.3** | **1.62 (1.42-1.82)** | 0.001 |
| Overlap | 215 | 179.6 | 1.20 (1.04-1.39) | 0.005 |
| 0-0.25 s | 118 | 87.0 | 1.36 (1.10-1.63) | 0.001 |
| 0.25-0.5 s | 106 | 82.5 | 1.28 (1.04-1.56) | 0.016 |
| 1-1.5 s | 163 | 126.6 | 1.29 (1.13-1.46) | 0.002 |
| 1.5-2 s | 100 | 113.3 | 0.88 (0.71-1.05) | 0.22 |
| 2-3 s | 168 | 184.0 | 0.91 (0.76-1.07) | 0.20 |

The raised region is broad (overlap to about 1.5 s) and highest at 0.5-1 s. "Contrast" below is the 0.5-1 s ratio divided by the mean ratio at 0-0.5 and 1-2 s. A value of 1 means no special window. Here it is **1.34 (1.13-1.57)**.

## 1. Floor and biased nulls: not the explanation, but the jitter p-values are too optimistic

| Null, real labels, 0.5-1 s | Ratio (CI) | Contrast (CI) |
|---|---|---|
| Single-whistle jitter 5 s, no floor | 1.95 (1.71-2.19) | 1.34 (1.14-1.56) |
| Same, with floor | 1.62 (1.42-1.81) | 1.34 (1.14-1.55) |
| Type shift 2.5 s, with floor | 1.40 (1.23-1.56) | 1.32 (1.13-1.54) |
| Type shift 1.5 s, with floor | 1.29 (1.15-1.44) | 1.30 (1.12-1.51) |
| Type shift 10 s / 30 s | 2.00 / 3.01 | 1.35 / 1.38 |
| Whole-type rotation | 6.95 (5.73-8.39) | 1.38 (1.18-1.61) |
| Interval permutation, whole recording | 2.57 (2.19-3.01) | 1.22 (1.01-1.47) |
| Interval permutation, within bouts split at 30 s | 1.21 (1.11-1.31) | 1.10 (1.01-1.20) |
| Interval permutation, bouts split at 10 s | 1.07 (1.00-1.13) | 1.03 (0.96-1.11) |
| Interval permutation, bouts split at 3 s | 1.01 (0.98-1.05) | 1.01 (0.97-1.05) |

A naive jitter without the floor inflates the ratio (1.95 against 1.62). Enforcing the floor does not remove the effect.

**False-positive rates.** There were 10 synthetic no-interaction models with 100 datasets each, passed through the floor and joining steps. Models: independent type trains (rotated); each type's own intervals permuted; types sharing an activity level that varies over 30, 10, 5, 3, 2 or 1 s; and the 5 s and 2 s versions with overlapping labels deleted. The table gives the share of datasets with p < 0.05 in the direction of excess; it should be about 0.025.

| Null | Independent (rotated) | Intervals permuted | Shared activity, 30 to 2 s | 1 s | Overlaps deleted |
|---|---|---|---|---|---|
| **Primary: type shift 5 s** | 0.05 | 0.69 | 0.14-0.31 | 0.68 | 0.84-0.98 |
| Type shift 2.5 s | 0.03 | 0.11 | 0.04-0.10 | 0.21 | 0.86-0.96 |
| Type shift 1.5 s | 0.03 | 0.03 | 0.02-0.04 | 0.05 | 0.77-0.92 |
| Jitter 5 s, no floor | 0.18 | 0.98 | 0.27-0.88 | 1.00 | 0.96-1.00 |
| Jitter 5 s, floor | 0.02 | 0.48 | 0.01-0.19 | 0.66 | 0.69-0.97 |
| Rotation | 0.03 | 1.00 | 0.99-1.00 | 1.00 | 1.00 |
| Interval permutation, recording | 0.22 | 0.14 | 0.95-1.00 | 1.00 | 1.00 |
| Interval permutation, 30 s bouts | 0.06 | 0.04 | 0.08-0.16 | 0.44 | 0.48-0.67 |
| Interval permutation, 10 s bouts | 0.04 | 0.04 | 0.02-0.06 | 0.08 | 0.24-0.43 |
| Interval permutation, 3 s bouts | 0.02 | 0.03 | 0.02-0.04 | 0.09 | 0.12-0.28 |

- So jitter is biased here, as Cordivari reports for whales. But interval permutation is unbiased only within short bouts. Over a whole recording it is among the worst, because types share active periods.
- My primary p-value should therefore not be read at face value. Its full pass rule (p < 0.01 and CI above 1) fired falsely in 2-10% of most models with overlaps kept, 23% with permuted intervals and 46% with 1 s shared activity.
- **Size still matters.** With overlaps kept, no synthetic dataset out of 800 reached the observed 1.62 (model means 1.09-1.26). With overlaps deleted, 0 of 100 (5 s) and 4 of 100 (2 s) did. Overlap deletion is an extreme case: the real data hold 215 cross-type overlaps, slightly above expectation.
- **The contrast is better calibrated:** its CI falsely excluded 1 in 2-9% of datasets for the primary null. The observed 1.33 was matched in 0-6% of datasets, depending on the model.
- **Power.** The 3 s and 10 s interval nulls are weak, because most cross-type pairs involve whistles they cannot move. With 60 injected true responders, power was 8% and 12%, against 84% (30 s bouts) and 100% (primary). Their null results above are uninformative. The 30 s version is informative and gives 1.21, but is mildly biased upward.
- The 0.4 s detector window and 6 s sequence split you passed on would fit the 0.400 s floor. I did not verify them in a source.

## 2. Burstiness: same-type whistles peak more strongly
- Floor-respecting single-whistle jitter, 0.5-1 s: **same type 645 against 267, x2.41 (2.23-2.59)**; any type 885 against 416, x2.13; different type x1.62. At 0.25-0.5 s, same type is x3.20.
- Shuffling only type labels, onsets fixed: cross-type pairs at 0.5-1 s are **fewer** than expected within recordings (240 against 549, x0.44) and within bouts (240 against 292, x0.82). Shuffling whole same-type runs within bouts gives 240 against 222.5, x1.08 (p = 0.026), less than the x1.30 at 1-1.5 s.
- The next whistle differs in type in 27% of pairs at 0.5-1 s, 40% at 1-1.5 s and 33-36% at 1.5-3 s. Given that something follows at 0.5-1 s, it is *less* likely to be a different type.
- This does not cancel the cross-type excess, since same-type pairs are mostly one whistle's loops or repeats. It does mean there is no special preference for switching type at this delay.

## 3. One whistle with two names: a partial explanation
I rated 120 blinded pairs: 50 cross-type at 0.5-1 s, 50 cross-type at 2-4 s and 20 same-type at 0.5-1 s.

| | Clearly two different whistles | Look-alike contours | Unclear |
|---|---|---|---|
| Cross-type 0.5-1 s | 21/50, 42% (29-56%) | 19/50, 38% | 10/50 |
| Cross-type 2-4 s | 27/50, 54% (40-67%) | 10/50, 20% | 13/50 |
| Same type 0.5-1 s | 0/20 | 19/20 | 1/20 |

Near against control: clearly different p = 0.32, look-alike p = 0.077. Suggestive, not established. "Look-alike" means possibly one type given two names. It does not prove one whistle.

A classifier tested on held-out dates (77% accurate) points the same way. It calls both members the *same* type in 24% of pairs at 0.5-1 s, against 15-17% beyond 1 s.

| Labels used | Observed / expected | Ratio (CI) | Contrast (CI) |
|---|---|---|---|
| Human label confirmed by classifier | 99 / 68.8 | 1.44 (1.19-1.67) | 1.18 (0.94-1.44) |
| Classifier's own labels | 331 / 213.9 | 1.55 (1.40-1.68) | 1.33 (1.15-1.51) |
| Confirmed, no Dana type (post hoc) | 52 / 48.3 | **1.08 (0.82-1.34)** | 0.85 (0.63-1.13) |

Caution: both labels are confirmed in 39% of pairs at 0.5-1 s but 46-49% beyond 1 s, so this filter itself pulls the ratio down by roughly a fifth. The last row cannot prove absence. In simulations, random label errors would need a rate of about 10% to create the whole excess, and would also raise overlap and 0-0.5 s by more than is seen.

## 4. Few recordings: no. One type: largely yes
- Leave one recording out: 1.57-1.65. Leave one date out: 1.57-1.66. Recording bootstrap: 1.41-1.84. Pairs span 121 recordings and 57 dates. Without the 10 most favourable recordings: 1.42.
- Halves sharing no dates: early 1.45 (1.22-1.69), late 1.86 (1.58-2.14); odd dates 1.66, even 1.56. In 2,000 random date splits both halves always exceeded 1.2. The contrast is less steady: early 1.21 (0.97-1.50), even 1.25 (0.97-1.64), late 1.52, odd 1.43.
- **Dana type:** only 4% of labels but 79 of 240 pairs, against about 32 expected (Neo-Dana alone 41 against 18). Removing it gives **1.38 (1.20-1.57)** and contrast **1.13 (0.94-1.37)**. With 1.5 s shifts, 1.11 (0.97-1.26), p = 0.12. Randomly thinning to a similar pair count keeps 1.51-1.69, so this is more than lost sample size. Removing any other type leaves 1.56-1.80.
- Removing only Neo-Dana pairs leaves 1.53. Merging Nana with Yosefa leaves 1.63. Dropping Yosefa and Nikita, the main confusable types, gives 1.81, which argues against confusion explaining everything.

## 5. Definitions: robust
- Joining threshold 0 to 1 s, or no joining: 1.61-1.63. All later whistles instead of only the next: 263 against 166, 1.58.
- Bins: 0.25-0.75 s 1.48; 0.5-0.75 s 1.69; 0.75-1 s 1.54; 0.75-1.25 s 1.50; 1-1.25 s 1.45; 1.25-1.75 s 1.08 (n.s.).
- Start-to-start: 1.16 at 0.5-1 s, 1.55 at 1-1.5 s, 1.51 at 1.5-2 s, 1.28 at 2-2.5 s, 1.07 at 2.5-3 s. Also broad.
- Forcing more or less overlap in the null: 1.42-2.01.

## Comparison with the original pilot (read only after the above, apart from the last reconciliation runs)
- The basic count reproduces: 250/157 = 1.59 there, 240/148 = 1.62 here. The pilot counts all later whistles; I count the next one. Its null already moved same-type runs together and excluded pairs under 0.4 s, so it was not naive.
- **Disagreement:** with confirmed labels it reports 1.90 (n = 93); I get 1.44 (n = 99). It used a different classifier plus a confidence cut-off. Results that swing this much with the filter should not carry the claim.
- It removed Neo-Dana pairs but did not report removing the whole Dana type, the test that hurts most. Its statement that the peak is specifically at 0.5-1 s is stronger than my data support.

## Already reported?
`00_context.md` does not list a 0.5-1 s cross-type excess as reported or known. It does list Dana next to Neo (148 against 28) and fast Nana to Yosefa, which overlap with this effect. `01_dolphin_prior_work.md` says the team already uses "turn-taking" for a change of whistle category, so that word should be avoided.

## What it would and would not mean
- **Would:** within an active spell, labelled whistles of different types tend to fall within about 1.5 s of each other, especially when one is Dana-type.
- **Would not:** that two dolphins exchange whistles, that one answers another, or that there is a fixed reply time. Types are shapes, not callers; one animal switching type fits equally well.
- **Next:** treat it as a question about the Dana type. Have a person re-label the 79 Dana pairs blind with the full recording, and get caller identity before any exchange claim.

## Limits
- The spectrogram reader was me (an AI), one pass, with no second rater. One transcription slip for #105 and #106 was corrected against my pre-unblinding notes after first unblinding; it changed two ratings.
- Only labelled clips are released, so I could not see audio between the two whistles. Sliding windows cannot be ruled out directly.
- Dana removal was a planned type check. Combining it with confirmed labels was post hoc. No correction was applied across secondary tests.
- The `p<.01` column in `d_labels_sims.txt` is unusable (too few replicates); `e_calib` replaces it.

Scripts, full outputs, rating key and grids: `round2_timing/`.
