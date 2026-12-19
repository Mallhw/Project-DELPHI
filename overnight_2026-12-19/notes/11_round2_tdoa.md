# Round 2: can two hydrophones tell that successive whistles came from different places?

19 Dec 2026. Computation on local OpenWhistle clips only. Code and plots: `round2_tdoa/`.

## Verdict

**The measurement works. The hoped-for result does not appear.** 2023-24 contains 894 truly simultaneous clip pairs (3.8 h), and the delay of a good whistle is repeatable to about half a millisecond. But only 2 of 397 successive whistle pairs (0.5%, 95% CI 0-1.3%) had a delay jump too big for one swimming animal. One of those two is noise on inspection. The false-alarm rate within single whistles was 0 of 393 (upper limit about 0.9%), so **the primary test does not show a rate of different-place successions above false alarm.**

A few individual cases are convincing, so two places can be told apart when it happens. In this filtered sample, whistles that follow each other mostly come from about the same direction. That fits one animal repeating, but also a group swimming close together. There are too few different-place cases to test exchanges or matching.

![Figure](round2_tdoa/figure_tdoa.png)

*Panels b and c use the medium quality gate described in step 4. Panel c: filled diamonds are real whistles, open ones are noise or unclear. Panel d: one recording with whistles from two directions; the delay sign gives a side, not a position or an identity.*

## Primary measure

Written down before any delay was computed (`round2_tdoa/PRESTATED.md`): the share of successive whistles whose delay differs by more than `2 x 10 m/s x time / 1500 m/s + error margin`. That is 13.3 ms per second, the worst case for any hydrophone layout (an animal sprinting along the line joining them). The margin is the 99th percentile of the disagreement between two halves of one whistle.

## 1. Simultaneous pairs

- I compared all 356,944 cross-channel clip pairs overlapping by at least 1.2 s. The score combines similarity of the whole spectrogram with the share of cross-correlation peaks inside +/-22 ms, when +/-100 ms was searched.
- The cut-off was set from pairs deliberately shifted by 39 s. It accepts **894 pairs, 3.8 h**. The shifted set gives 17 (1.9% false). A second shift (33 s), not used to set the cut-off, gives 26 (**2.9% false**).
- 886 pairs are channel 0/1 (838 in 2023, 48 in 2024). Only 8 involve channel 2, too few for a three-hydrophone check.
- Only 129 pairs have identical start and end times. The earlier estimates (about 150 exact pairs, about 2.8 h) were roughly right on hours; most pairs overlap only partly.
- After removing impossible double matches, 875 channel 0/1 pairs (3.7 h) remain, in about 397 groups of neighbouring clips. Intervals resample these groups, my stand-in for the missing recording IDs.

## 2. Delay per whistle

Each whistle contour was traced, isolated in time and frequency, and matched to the other channel.

| Quality gate | Whistles | Halves tested | Median / 90% / 99% disagreement (ms) | Accepted in shifted pairs |
|---|---|---|---|---|
| Strict (used for the primary test) | 1,536 | 391 | 0.57 / 1.9 / 4.1 | 0.2-0.3% |
| Medium | 2,522 | 701 | 0.66 / 2.4 / 5.0 | 0.3-0.5% |
| Loose | 4,357 | 2,006 | 0.82 / 3.3 / 10.4 | 1.6-1.9% |

- Lower- versus upper-frequency parts of the same whistle agree equally well (strict: 0.51 / 1.8 / 4.6 ms, n = 377).
- **Reflections, not noise, limit precision.** Most whistles show several arrival peaks 1-4 ms apart. If two halves may match on any strong shared peak, the strict 99% error falls from 4.1 to 1.4 ms. I ran every test both ways.
- **Clock drift:** none seen. In a 30-minute pair, a steady background source moved 0.07 ms per 1,000 s.
- **Crosstalk:** about 95 pairs have many windows at exactly 0.00 ms, so some electrical leakage or shared interference exists. Only 16 of about 8,700 traced whistles sit there; they were removed.
- Delays end near +/-18 ms. The hydrophones are therefore at least roughly 25-27 m apart along the sound path. This agrees with the earlier ~30 m lead, not 5 m. No coordinates can be inferred.

## 3. Stability within one whistle

Delays are steady. Between halves about 0.25 s apart, 94% (strict) changed less than 10 m/s allows even with no error margin; with the margin, none exceeded the limit (margins set on other groups of clips). What remains looks like switching between reflections, not movement.

## 4. Successive whistles

| Test (10 m/s limit) | Successions | Jumps | Share (95% CI) | Within-whistle false alarms |
|---|---|---|---|---|
| **Primary: next detected whistle, strict gate** | 397 | 2 | 0.5% (0-1.3%) | 0 / 393 |
| Same, noise traces filtered | 427 | 2 | 0.5% (0-1.3%) | 0 / 391 |
| Medium gate, next accepted whistle | 1,763 | 7 | 0.4% (0.1-0.8%) | 1 / 701 |
| Loose gate, next accepted whistle | 3,212 | 8 | 0.2% (0.1-0.5%) | 18 / 2,006 |

- **The limit is strict, so a low count alone proves little.** If each succession were two whistles from unrelated recordings, it would catch only 32%. Correcting for that, about 1.5% (0-4%) of successions come from unrelated places.
- A simpler comparison agrees. Within 2.5 s, 1.0% of successions (strict, n = 392) differ by more than 8 ms, against 62% for unrelated recordings. That implies 1.6% (0.4-3.6%); the medium gate gives 2.4% (0.9-4.0%).
- Lower assumed speeds (5 and 3 m/s) raise the shares only to about 0.4-1.3%.
- **By eye,** I checked 32 random successions and 21 medium-gate candidates (medium gate, any of the speed limits). About 12 of the 21, from 8 clip pairs, look like real whistles from two directions; 3 are low-frequency noise; 6 are unclear. This was one unblinded reader. The clearest are clip pairs 11290/9944 (figure), 1510/8578 (two parallel whistles at -12.5 and -1.8 ms), 4969/3457 and 8796/9369.

**What this does not show.** "Same direction" is not "same animal":
- Dolphins within a few metres of each other, or anywhere along the same delay curve, look identical.
- Many successions are pieces or loops of one whistle: 20% of medium-gate successions have a silent gap under 0.25 s.
- Both whistles must be clear on both hydrophones. A quiet reply from a distant animal is dropped, so the true exchange rate could be higher.

## 5. Timing and matching

**Not tested.** About 12 usable different-place cases from 8 clip pairs cannot support a timing or matching comparison, so I stopped here and did no shuffle or calibration. Any later claim about exchanges from these clips needs more data first.

## 6. Overlapping whistles

Possible but unreliable.
- *Real overlaps:* 0 of 34 (strict) and 3 of 73 (medium; 4%, CI 0-10%) resolve to two places, and those three differ by only 6-8 ms.
- *Artificial mixtures:* I mixed 200 pairs of real whistles known to differ by at least 6 ms. Both delays came back in 16%, one in 68%, none in 17%. At least one wrong delay appeared in 13%.
- The tracer merges near-parallel whistles, so real two-animal overlaps are undercounted.

## Tests counted and changes made after looking

- One primary test. Step 4 has 36 overlapping variants (3 gates, 2 definitions of "next", 2 distance measures, 3 speeds), plus the overlap test at 2 gates. None changes the verdict.
- The first look at plots showed that 3 of 4 initial large jumps were boat or background noise, not whistles. I then added a filter (above 5.5 kHz, smooth contour). The primary result is reported before and after it. Some noise still gets through.
- The quality gates were chosen from within-whistle halves, not from successions.

## What would change the answer

1. **Hydrophone positions and recording IDs from the authors**, above all for the unreleased two-channel hours. 3.8 h is the bottleneck, not the method.
2. A tracer that follows crossing whistles and joins loops into whole whistles.
3. Meanwhile, the paired clips are useful for checking same-direction runs, and for measuring how much the hydrophone alone changes a whistle's features.

## Files

In `round2_tdoa/`: `extract.py`, `score.py`, `sg.py`, `pairs.py` (pairs); `wh.py`, `table.py`, `gate.py` (delays); `main1.py` (primary test), `main3.py`, `main4.py` (variants, power, mixtures); `nullw.py`, `cand.py`, `cases.py`, `fig.py`. Tables are in `cache/` (`confirmed.parquet`, `final01.parquet`, `clean.pkl`); checked plots in `plots/`. I deleted the 13 GB of temporary audio; `extract.py` rebuilds it.
