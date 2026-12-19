# Round 2: is NSW_1 part of a fixed burst-plus-whistle call?

19 December 2026. Scripts, tables and pictures: `round2_burst_whistle/`. The plan was written before the main tests: `00_prestated_plan.md`.

## Bottom line

**Within Dolphin Reef, yes. In a second group of dolphins, no.**

NSW_1 sits at the end of a longer call that keeps its timing in recordings from 2019, 2020, 2021 and 2023:

> burst (about 135 ms), then a short steep whistle, then a second burst (about 180 ms), then the NSW_1 downsweep

The two bursts start about 320-340 ms apart in every year. I found no match in the Oltremare dolphins (Italy). What the call means, and who makes it, cannot be told from these data.

| Question | Verdict |
|---|---|
| 1. Is the burst stereotyped? | **Partly.** Duration and timing are. Pulse rate and spectrum are not distinctive. |
| 2. Does it repeat across years? | **Yes in 2019, 2020, 2021 and 2023**, with one pre-set criterion missed (below). 2024 cannot be tested: one match. |
| 3. Is it in a second group? | **No.** One cluster passed the numerical test, but pictures showed it was pool echo. |
| 4. Play-like or aggressive? | **Neither cleanly.** Duration is near the published play value; pulse rate is below both. |
| 5. Do artefacts explain it? | **Not the main result.** 2019 and 2023 rest on few matches, and feeding or trainer sounds cannot be excluded. |

**What may be new:** the four-part structure, its fixed timing, and its repeat over four years. "A burst comes before this whistle" was already reported by the authors (their NSW_9 is probably this type, but I did not check). I did not search the literature for the four-part form.

## Method in brief

- **Matcher.** Follows pitch from the whistle start onwards. It never sees burst loudness. Tuned on training labels only.
- **Held-out labels** (2,506 whistles, 198 of them NSW_1): precision 0.72, recall 0.44, and 1.4% of other whistles wrongly matched. The false matches were Luna 17, Neo 9, Dana 4, NSW_3 2, Nikita 1.
- **Burst finder.** Raised level across 6-18 kHz for at least 60 ms. A second version uses 24-44 kHz, above the pitch band.
- **"Linked"** means the burst ends between 150 ms before and 100 ms after the matched whistle start.
- **The 2019-20 clips are not the labelled recordings.** I searched for all labelled whistles near their stated times and found none. They may still come from the same months.
- 100 clips reserved for another project's blind test were left out.

## 1. Labelled NSW_1 (44.1 kHz)

218 of 658 clips have a linked burst, from 67 recordings. This is below the earlier 55% because the timing rule is tighter and clips are cut at the label edges.

| Measure, median (middle half) | Linked bursts | Other bursts, other whistle types, same recordings |
|---|---|---|
| Duration, uncut and loud | 180 ms (150-205), n = 101 | 150 ms (70-235), n = 213 |
| Pulses per burst, uncut and loud | 33 (26-42) | 27 (14-46) |
| Interval between pulses, uncut and loud | 5.0 ms (4.3-5.5) | 4.6 ms (3.9-5.4) |
| Burst end minus whistle start, all | -20 ms (-45 to +10), n = 219 | not applicable |

| Pre-set test | Result | p |
|---|---|---|
| C1 duration | Linked bursts about 40% longer (95% CI 22-50%) | 0.0015 |
| C2 pulse rate | About 8% slower (CI 2-12%) | 0.0015 |
| C3 spread of pulse rate | 0.74 of other bursts (CI 0.53-1.01) | 0.077, fails |

- Duration varies much less than in other bursts: spread ratio 0.57 (CI 0.37-0.70).
- **The first burst:** of 50 clips with room for one, 34 have it. Starts are 310 ms apart (middle half 295-330).
- **What 44.1 kHz can show:** pulse timing, duration, and spectrum below 22 kHz. It cannot show higher energy or the true peak frequency. Single pulses show an echo at about 1 ms, so pulses closer than 1.6 ms were not counted.

## 2. 2019-2024 audio (31,680 clips, 114 h)

| Year | NSW_1-shaped | Linked (95% CI) | Same clip, shifted | Other shapes | Median burst end minus start (95% CI) |
|---|---|---|---|---|---|
| 2019 | 49 | 35% (21-48) | 9% | 4.3% | -35 ms (-48 to -25) |
| 2020 | 129 | 45% (34-55) | 14% | 3.3% | -15 ms (-30 to 0) |
| 2021 | 313 | 40% (33-47) | 11% | 0.8% | -10 ms (-20 to -5) |
| 2023 | 62 | 36% (23-48) | 12% | 1.6% | +13 ms (0 to 25) |
| 2024 | 1 | 0 | 0 | 0.3% | untestable |

- **Significance.** All four years pass against both comparisons (p = 0.001 each, the smallest possible with 2,000 shuffles). They survive correction over the 15 primary tests.
- **Missed criterion.** I required the linked rate to be at least 5 times the shifted rate. It is 3.2-3.8 times. The likely reason is that each call holds two bursts and calls repeat within a clip. Against other whistle shapes the ratio is 8 to about 50.
- **Same timing: just passes.** Every year is within the pre-set 25 ms of the pooled value (-10 ms), but 2019 is exactly at the limit, and 2019 and 2023 differ by about 48 ms.
- **The spacing of the two bursts is steadier.** Medians are 318, 320, 340 and 335 ms (n = 10, 37, 81, 9).
- **Duration is tight, pulse rate is not.** Spread compared with other bursts is 0.35 (CI 0.30-0.43) for duration and 0.86 (0.73-0.97) for pulse rate. By my pre-set rule the burst is "associated, with fixed duration and timing", not a distinct pulse type.
- **It became rarer.** Matches per hour: 17, 30, 4.7, 1.8, 0.2. Recording conditions could contribute.

### Pictures
I rated the contour first with everything earlier than 20 ms before the whistle hidden, then showed the rest. The second step was not blind, and I was the only rater.

| Group | Clear NSW_1 contour | Real burst just before | Both bursts visible |
|---|---|---|---|
| 40 linked cases | 37 (93%) | 39 (98%) | 35 (88%) |
| 40 matched controls (other shapes) | 1 | 1 | 0 |
| 20 NSW_1 matches called "no burst" | 12 | 13 | 10 |

**The finder misses faint bursts.** Of the 12 "no burst" matches with a clear contour, 11 did show one. The true rate is therefore well above 40%, perhaps near 80% of matches. That is a rough estimate from 20 pictures. See `img/audit_ow_s2_0.png` to `_4.png`.

## 3. Oltremare: no replication

287 five-minute files, about 24 h, 7 dolphins. 2,795 tracked whistles overlapped a human whistle label.

**The human burst labels do not cover the recording fairly.** There are no burst, buzz or click-train labels after about 21:00 on day 1, although 1,600 or so whistle labels continue. Loud bursts are plainly visible in that stretch. The earlier count in note 04 (13 of 3,451 whistles) mixed covered and uncovered hours, so it should not be used.

| Test | Result |
|---|---|
| D1: best cluster from odd files, tested on even files | 12 of 62 linked, 3.0 expected, p = 0.001. **Rejected after pictures.** |
| D2: whistles shaped like NSW_1 | 7 of 86 linked, 2.7 expected, p = 0.056. Fails. |

- **Why D1 is rejected.** The pool smears steep whistles into something that looks like a burst at 6-18 kHz. Only 3-4 of 40 linked pictures showed a real burst, against the 70% I required.
- **Repair, done after seeing this:** require the burst in both bands. The excess disappears: 43 of 2,795 whistles against 36 expected (p = 0.29), no cluster passes on the held-out files, and 1 of 86 NSW_1-shaped whistles is linked.
- **The NSW_1-like whistles there are a different shape.** They curve down from about 17 to 9 kHz and lack the sharp final drop. A few follow a burst, with no fixed gap.
- **Limit.** The stricter finder caught only 18% of human-labelled bursts, so rare or faint combinations could be missed. This is one group over 24 h: absence here does not show that the call is unique to Dolphin Reef.

## 4. Comparison with published bursts

| | Duration | Pulse rate |
|---|---|---|
| NSW_1 burst, labelled | 180 ms | about 200/s; fastest parts about 320/s |
| NSW_1 burst, 2019-2023 | 180 ms (145-215) | about 235/s (189-297); fastest parts about 420/s |
| Published play bursts | 149 ms | 480/s |
| Published aggressive bursts | 433 ms | 297/s |

Duration is close to play. Pulse rate is below play and, on the usual measure, below aggression too. The published rates are *peak* rates and I have only the abstract, so "fastest parts" may be the fairer comparison. Late echoes push my rates up, not down. In simulations a true 480/s read as 383-476/s, so a rate that high would not have been read as 200/s. None of this is evidence of behaviour.

## 5. Controls

| Concern | Finding |
|---|---|
| Burst fools the pitch matcher | Real bursts pasted on other whistles gave linked false matches in 4% (Luna), 5% (Neo), 3% (Dana), 1% (Nikita) and 0% (Nana, Yosefa). Expected false links against observed: 7 vs 17 (2019), 9 vs 58 (2020), 19 vs 126 (2021), **14 vs 22 (2023)**. |
| Is 2023 real, then? | All 10 pictures from 2023 had the right contour and a burst, and 9 showed both bursts. Pasted bursts would not create the first burst. |
| Echoes | The first burst is too early to be an echo: it precedes by 320 ms, with a whistle in between. |
| Band | At 24-44 kHz the link holds in all four years (p = 0.001-0.014 against shifts), but at lower rates: 12%, 10%, 16% and 37%. |
| Two hydrophones | 13 sounds in 2023 were caught twice. Counting each once: 15 of 49 (31%, CI 18-45), against 12% shifted. |
| A few recordings driving it | One match per clip still gives 32-40%. The top five clips hold 11% of links. Matches fall in 137 different start-minute blocks, but there are no recording IDs, so true independence is unknown. |
| Same clips | Where both kinds occur, NSW_1 is linked in 40% and other shapes in 11% (p = 0.001). |
| Machine pulses | Removing the 9 affected clips changes nothing (35-43%). |
| Trainers or feeding | **Cannot be tested.** OpenWhistle has no session notes. |

**Tests:** 15 primary, 11 of which passed after correction. One of those 11 is D1, which I reject. About 130 secondary tests were run and are not corrected for, including 80 cluster tests.

## What this does and does not support

- **Supported:** at Dolphin Reef, NSW_1 is usually the last part of a stereotyped burst-whistle call seen in four separate years.
- **Not supported:** that it is a general dolphin signal, that it means play, or that several dolphins make it. One animal could account for all of it.
- **Ambiguity:** Luna's whistle ends in a similar downsweep, and it supplied about half of the false matches.

## Best next steps
1. Have a second person rate the 100 pictures without seeing my ratings.
2. Build a finder for the whole four-part call, then count it again. Faint bursts are the main loss.
3. Ask the OpenWhistle authors whether NSW_9 is NSW_1, and for video around 30 of these calls. That would settle caller and context.
4. Test DOLPHINFREE or another wild set before saying anything about other groups.

**Data:** Di Nardo, de Marco and Scaradozzi 2025, CC BY 4.0, [doi:10.17882/109081](https://doi.org/10.17882/109081). About 53 GB in `/Users/matt/Worker/data/oltremare/`. The extracted `wav/` folder can be rebuilt from `raw/`. Prior-art sources are in note 04.
