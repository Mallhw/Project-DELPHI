# Round 3: independent test of the four-part call

19 December 2026. Scripts, figure, CSV and clips: `round3_call/`. My results were frozen in `round3_call/frozen_results.md` before I opened note 09.

![Figure](round3_call/figure_round3_call.png)

## Verdict

**The call is real and stereotyped in 2019, 2020, 2021 and 2023. It does not turn up in 2024 (5.4 h, none found).** A finder that searched burst intervals from 180 to 500 ms found 229 separate full calls in 103 clips. About 10 would be expected by chance. Another 31 turned up in the labelled set, which is separate audio; 30 of those are in clips labelled NSW_1.

Three corrections to the claim:

1. **The pre-stated burst-only test did not pick out 330 ms.** Over all bursts, the strongest peak is at 120-160 ms, from trains of short pulses. The 330 ms peak only passes once bursts shorter than 80 ms are dropped. I chose that cut after seeing the first histogram.
2. **"Four parts" is probably one whistle with two bursts on top.** The whistle rises just before burst 1, dips between the bursts, and can be followed through burst 2 into NSW_1.
3. **The timing is regular, but no tighter than a signature whistle's loops.**

Who makes the call, and why, cannot be told from these data.

## 1. Burst intervals (primary test)

Bursts were found from energy across 1.5-21 kHz using band medians, which ignore whistles. That gave 18,618 bursts after removing duplicate clips.

| Bursts used | Peak in discovery half | Same window, held-out half | Highest score in synthetic data with no fixed interval |
|---|---|---|---|
| All, at least 40 ms (pre-stated) | **120-160 ms**, z = 17.2 | z = 10.8 (516 pairs, 351 expected) | 4.6 (99% point) |
| All, near 330 ms | z = 3.7 at best (280-320 ms) | not tested | 4.6: **does not pass** |
| At least 80 ms (chosen later), intervals of 150 ms and up | **320-360 ms**, z = 6.9 | z = 5.3 (159 pairs, 108 expected) | 4.3 (largest of 100 sets) |

- **The null needed repair.** The jitter null gave 27% false alarms at p < 0.05 on synthetic data, so I used the synthetic score limits above, not its p values.
- **It is a weak detector.** A planted 330 ms interval had to be in about 10% of clips to be found 80% of the time.
- **With the 80 ms cut and the full range from 50 ms,** 330 ms also misses the limit (z = 7.2 against 8.3). Very short intervals distort that version.
- **Width.** In full calls the interval is 327 ms (middle half 310-348, SD 31).

Pairs at 290-370 ms compared with the intervals on either side (bursts of at least 80 ms):

| Year | Ratio (95% CI) |
|---|---|
| 2019 | 1.45 (1.04-1.95) |
| 2020 | 2.53 (1.80-3.49) |
| 2021 | 2.19 (1.76-2.70) |
| 2023 | 1.90 (1.40-2.56) |
| 2024 | 1.06 (0.60-1.83), 9 pairs |

## 2. What fills the slots, and in what order

| Burst pairs (burst 1 80-250 ms, burst 2 at least 80 ms) | V between | Falling whistle after | Both |
|---|---|---|---|
| 290-370 ms apart, n = 531 | 38% (34-42) | 54% (50-59) | **34% (30-38)** |
| Other intervals, 180-1000 ms, n = 1,853 | 11% (10-13) | 12% (11-14) | **3.5% (3-4)** |

About nine in ten pairs with both whistles lie between 260 and 430 ms, although the search ran to 1,000 ms.

**Forms found** (1 = burst 1, V, 2 = burst 2, F = falling whistle; duplicates counted once):

| Form | Found | Expected by chance | Reading |
|---|---|---|---|
| 1 V 2 F | **229** | 10 | Real |
| – V 2 F | 55 | 9 | Excess, but burst 1 is mostly there and faint: its slot is raised by at least 3 dB in 35 of 55 |
| 1 – 2 F | 164 | 128 | Small excess. In pictures, 12 of 15 were real or probable calls with a faint or hidden V |
| – – 2 F | 559 | 478 | Small excess |
| – V – F | 174 | 157 | About chance |
| 1 V 2 – | 51 | 43 | Chance |
| 1 V – F, 1 V – –, – V 2 – | 7, 26, 41 | 5, 39, 49 | Chance |
| 1 – 2 – | 525 | 788 | Ordinary burst pairs |

- **V or falling whistle alone cannot be counted here.** The finder gives 11,575 and 44,091, both at chance level, because signature whistles contain similar shapes.
- **Order is fixed.** I found no excess of falling whistle straight after burst 1, V after burst 2, or falling whistle before burst 1. A third burst at the same spacing followed in 2 of 229.
- **Detection.** Of 600 planted calls, 92% were recovered whole at 8-20 dB, 29% at 4-8 dB and none below 4 dB. Above 20 dB the finder often broke them up, because the bursts merged. So 229 is an undercount, and a few weak "incomplete" forms are expected. The plants came from only 12 source calls, none from 2019.
- **NSW_1 does seem to occur without bursts in the labels.** Of 134 labelled clips with at least 0.5 s before the falling part, 51 had no burst detected. Faint bursts could explain some.

## 3. Shape and timing (198 cleanly measured calls)

| Part | Median (middle half) | Coefficient of variation (95% CI) |
|---|---|---|
| Burst 1 duration | 129 ms (107-145) | 0.25 (0.21-0.27) |
| Gap | 197 ms (180-221) | 0.17 (0.15-0.18) |
| **Burst 1 onset to burst 2 onset** | **327 ms (310-348)** | **0.095 (0.084-0.105)** |
| V low point after burst 1 onset | 169 ms (155-182) | 0.14 (0.13-0.16) |
| Burst 2 duration | 193 ms (171-247) | 0.29 (0.26-0.31) |
| Falling whistle, visible part | 422 ms (287-527) | 0.38 (0.34-0.43) |
| Falling whistle pitch at 50, 100, 200 ms | 11.1, 10.7, 10.3 kHz | 0.055 at 50 ms |

- **Against signature whistles.** Loop period varies by 0.08 (Neo) and 0.11 (Luna) after dropping outliers. The call's 0.095 is similar. Whole labelled whistles vary by 0.29-0.48, partly because labels cut them up.
- **Against other burst pairs.** Their durations vary more: 0.32 and 0.52.
- **It does not stretch as a unit.** A longer burst 1 goes with a shorter gap (rho -0.47), so the onset interval varies less than it would if the two were independent (SD 31 against 46 ms). Time before the V low point and time after it are unrelated (rho -0.16, 68 loud calls). Part of the negative link could be edge-measurement error, but it holds in loud calls (27 against 38 ms).
- **One continuous whistle.** Its fundamental is about 13.8 kHz just before burst 2 and 11.6 kHz just after. A ridge is traceable inside burst 2 in 217 of 222 calls (1.4 dB above shuffled, CI 1.2-1.5). Where it is clear (89 calls) it ends within 0.4 kHz of the falling whistle's start; mismatched calls differ by 1.9 kHz. The V's bright trace is the second harmonic.
- **A lead-in.** A short rising whistle comes in the 50 ms before burst 1 (1.4 dB above the previous 50 ms, CI 1.0-1.8; clear in 98 of 222).

## 4. How often, and next to what

| Year | Full calls | Clips | Per hour of released audio (95% CI) |
|---|---|---|---|
| 2019 | 9 | 9 | 3.1 (1.4-5.1) |
| 2020 | 51 | 26 | 11.9 (7.3-17.1) |
| 2021 | 145 | 55 | 2.2 (1.5-2.9) |
| 2023 | 24 | 13 | 0.7 (0.3-1.1) |
| 2024 | 0 | 0 | 0 in 5.4 h |

- **It repeats in runs, about every 1.4 s.** Of 126 same-clip gaps, 82 fall in 0.9-2 s (median 1.41 s, middle half 1.36-1.49). Fifty-six clips hold two or more calls; about 2.4 would be expected. The longest run was 7.
- **Not driven by a few clips.** The top five hold 16% of calls. The calls fall in about 32 separate time blocks, but there are no recording IDs, so true independence is unknown.
- **Labelled set:** 31 calls in 19 recordings on 16 dates. I found no sign that these recordings are in the unlabelled set.
- **Neighbours in the labelled set, within 5 s.** NSW_1 follows NSW_1 204 times (67 expected, p = 0.002). Among other types, Luna comes just before it more than expected (57 against 41, p = 0.0005); Nana (1 against 8) and Neo (8 against 17) less. After it there is no clear pattern. Forty comparisons, uncorrected; the Luna and Nana results would survive correction.
- **Hydrophones.** Thirty-eight duplicates were removed, five of them full calls.

## 5. Attempts to explain it away

| Explanation | Finding | Verdict |
|---|---|---|
| Burst 2 is an echo of burst 1 | Waveform match 0.10, against 0.71 for a simulated echo. Burst 2 is louder in 105 of 123 calls and differs in length by over 30 ms in 104. | Ruled out |
| Replayed recording | Highest burst 1 match between any two of 123 calls is 0.21. Contours and timings vary. | Exact replay ruled out |
| Clipping or editing | One of 123 loud calls touches full scale. The same pattern appears across years, hydrophones and the separate labelled set. | Unlikely |
| Equipment or boat | Contour, harmonics and repeats look biological, but I had no logs to check. | Unlikely |
| Bursts from a second animal | In the seven calls that could be read on two hydrophones, arrival-time differences of bursts and whistle agree within the echo spread (up to about 5 ms). The differences themselves ran from -12 to +17 ms. An eighth was too faint to read. Several of the seven come from the same runs. | Same direction. One animal, or two close together |

The two bursts of a call have more similar spectra than bursts from different calls (0.17 against 0.04), which fits a shared source or path.

## 6. Blind pictures

I rated 120 shuffled pictures: 2 = call, 1 = probable, 0 = no.

| Group | 2 | 1 | 0 |
|---|---|---|---|
| Full calls (45) | 44 | 1 | 0 |
| 1 – 2 F (15) | 5 | 7 | 3 |
| Decoy: burst pairs at other spacings (30) | 2 | 0 | 28 |
| Decoy: falling whistles without bursts (30) | 1 | 0 | 29 |

The three decoys I rated as calls look like real calls that slipped into the decoy pool; one is the same event as a candidate. I also built the finder, so I was blind to group but not to what the call looks like.

## 7. Compared with round 2 (note 09), read afterwards

- **Agree:** burst spacing (round 2: 318-340 ms by year; here 317-336 ms), burst durations, the same four years, 2024 empty, and a fall in rate after 2020.
- **Different calls found:** 83 events are shared. Round 2 had 223 linked whistles; I have 229 full calls, 146 of them not in its linked list. Both methods miss many.
- **New here:** the interval test and its failure over all bursts, the continuous whistle, the lead-in, the 1.4 s repeats, the forms table, and the arrival-time check.

## Limits

- The whistle templates came partly from the discovery half. The burst-pair result holds in the other half: V and F together in 28% of 265 held-out pairs, 40% of 266 discovery pairs.
- Half the files are held out, not half the recordings. Clips from one recording can fall in both halves.
- **Tests:** one primary, then roughly 115 secondary comparisons, uncorrected unless stated.
- **Memory rule:** for short spells a third light process ran next to the two workers, and total use was near 3 GB.
- Rates per hour depend on which audio was released.
- This is one group at one site. I did not search the literature for this call.

## Files in `round3_call/`
- `figure_round3_call.png` and `.pdf`
- `candidate_calls.csv`: 1,831 rows. **Use tier A (229 full calls).** Tier B has 277 three-part forms, many of them chance. Tier C is mostly chance.
- `examples/`: ten WAV clips, 96 kHz (two from 2019, three from 2020, three from 2021, two from 2023). Levels are normalised.
- `blind/`, `blind_key.csv`, `blind_ratings.csv`; `PRESTATED.md`; scripts `s1` to `s20`.
- `work/` (3.7 GB) holds intermediate files and can be rebuilt.

## Next steps
1. Have a second person rate the pictures.
2. Ask the authors for video and recording IDs around the tier A calls.
3. Use the two-hydrophone calls to test whether the bursts and whistle come from one animal.
