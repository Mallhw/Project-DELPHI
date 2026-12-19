# Round 4: how many separate occasions, and how often is the form complete?

19 December 2026. Scripts, sheets, ratings and tables: `round4_occasions/`. The plan (`PRESTATED.md`) was written before any new result.

**The reader was an AI model looking at spectrograms, not a bioacoustician.** I did not build the round 3 finder.

## Answer to the objection

> **The full call occurs on at least 29 separate dates and in 36 recordings in the labelled set (Nov 2019 to Mar 2020), and it also occurs in 2021 and 2023, so it is not a few occasions. How many dolphins make it is still unknown.**

- **Share with the full form:** 64 of 128 testable NSW_1 whistles (50%, 95% CI 38-61%). Both bursts are visible in 100 of 128 (78%, CI 68-86%).
- **That share covers only the testable 23% of NSW_1 whistles.** The other 77% were cut too short to check, and the testable ones are probably not typical.
- **Other whistle types:** 1 of 117 (1%) under the same rules.
- **229 is a count of calls, not of occasions.** As a count of calls it looks too low.

![Dates](round4_occasions/dates.png)

## 1. Labelled set, by occasion

**Rule.** Clips were stitched by label time. The start of the falling part was located by template. A whistle is testable if at least 0.60 s of unbroken audio comes before that point. Labels on the same fall count once.

| Step | Count |
|---|---|
| NSW_1 labels | 658 (56 dates, 115 recordings) |
| Falling part located | 604 |
| Separate whistles | 547 |
| **Testable** | **128 (41 dates, 62 recordings)** |

**Blind picture reading**, with 120 other-type whistles mixed in:

| Reading | NSW_1 (128) | 95% CI, resampling dates | Leaving out any one date | Other types (117) |
|---|---|---|---|---|
| **Full: two bursts, dip, fall** | **64 (50%)** | 38-61% | 47-52% | 1 (1%) |
| Both bursts, dip not visible | 36 (28%) | | | 2 |
| *Both bursts, total* | *100 (78%)* | *68-86%* | *76-80%* | *3 (3%)* |
| One burst | 10 (8%) | 3-14% | 6-9% | 8 |
| No burst | 6 (5%) | 1-9% | 4-5% | 102 (87%) |
| Unclear | 12 (9%) | 5-15% | 8-10% | 4 |

- Leaving out the unclear ones, 55% are full (CI 43-66%). Weighting every date equally gives 48%.
- **Spread:** full calls fall on 29 dates over 116 days, in 14 calendar weeks. The busiest date has 9 of the 64; 23 of the 36 recordings have just one.
- Both bursts appear on 37 of 41 dates, in 50 of 62 recordings.
- Three controls were dropped because their label sat on an NSW_1 whistle. Two of those three showed the full call.
- **Check against round 3:** its finder had full calls on 16 labelled dates. My reading also finds one on 14 of those 16.

Counts for every date and recording are in `by_date.csv` and `by_recording.csv`.

**Correction to note 15.** It reported that 51 of 134 NSW_1 clips had no detected burst. Most of that looks like missed detection. The automatic reading found no burst in 63 of my 128, but the pictures show both bursts in 48 of those 63. NSW_1 without any burst is uncommon among testable whistles: 6 of 128.

### How the lead-in rule selects whistles

- **Testable labels are longer:** median 1.26 s against 0.76 s. Loudness is the same (13.7 against 14.2 dB). Five dates supply 30% of them.
- **This probably raises the share.** An annotator who saw bursts may have started the label earlier.

| Where the lead-in came from | Full | Both bursts |
|---|---|---|
| The whistle's own label (111) | 54% | 83% |
| Only a neighbouring label (17) | 24% (CI 6-44%) | 47% (CI 25-71%) |
| Fisher test | p = 0.035 | p = 0.002 |

- The neighbour group is small, and overlapping whistles hide parts of the call, so neither row is a clean estimate.
- **One check points the other way** (not pre-stated). The automatic finder sees burst 2 equally often in whistles with 0.25-0.60 s of lead-in (38%, 67 of 177) and in testable ones (40%, 51 of 128).
- **Worst case:** if no untestable whistle had the full form, the share would be 64 of 547 (12%).

## 2. Harder blind picture test

160 shuffled pictures of unlabelled audio. Tier A calls were drawn at random, one per clip.

| Group | n | Clear call | Clear or probable |
|---|---|---|---|
| **Tier A full calls** | 60 | **54 (90%, CI 80-95%)** | 59 (98%, CI 91-100%) |
| Burst pairs 290-370 ms apart, not called full | 60 | **22 (37%, CI 26-49%)** | 33 (55%, CI 42-67%) |
| Falls with one burst | 20 | 3 (15%) | 6 (30%) |
| Falls with no burst | 20 | 1 (5%) | 1 (5%) |

- **Tier A holds up.** One of 60 was rated "no".
- **The comparison groups are not clean decoys.** The finder misses real calls. Of 28 pairs it had marked "bursts and fall, no dip", 19 were clear calls and 8 probable. Of 25 marked "bursts only", 1 was clear and 2 probable.
- So 229 is an undercount. I did not estimate the true total.
- **Consistency:** 54 of 54 repeats got the same rating (kappa 1.0). This overstates reliability: both passes were in one session, and the pictures were the same apart from a small time shift.

## 3. Does it repeat within 1-10 s?

Share with another start 1-10 s before or after. Overlapping same-type labels were merged first, which leaves 61 full calls.

| Whistle | Share (95% CI) | Types shuffled within recording |
|---|---|---|
| **Full call, to any NSW_1** | **49/61 = 80% (70-89)** | not run |
| Full call, to another confirmed full call | 13/61 = 21% (6-34) | not run |
| NSW_1 with one or no burst, to any NSW_1 | 8/16 = 50% (28-75) | not run |
| All NSW_1 | 66% (60-73) | 32% |
| Neo | 79% (75-82) | 60% |
| Luna | 75% (71-78) | 63% |
| Nikita | 52% (46-57) | 37% |
| Nana | 51% (39-61) | 30% |
| Dana | 31% (23-39) | 17% |
| Yosefa | 28% (22-35) | 23% |
| Shy | 18% (4-32) | 5% |

- **The 21% is a floor.** Most neighbours could not be checked for bursts. Of the 34 neighbour pairings that could be, 26 were full and 6 had both bursts.
- **Calls with bursts against NSW_1 without them:** 80% against 50%, but with only 16 whistles the intervals overlap. No clear difference.
- **Measuring from the end of one to the start of the next** lowers the first row to 59% (44-71) and all NSW_1 to 51%. Neo stays at 75%, Luna at 70%.

**The usual criterion** (at least four in a recording, at least 75% of them within 1-10 s of another; quoted from memory, not looked up):

| | Start to start | End to start |
|---|---|---|
| All NSW_1 | met in 31 of 55 recordings | 16 of 55 |
| Luna | 67 of 134 | 55 of 134 |
| Neo | 82 of 123 | 74 of 123 |
| Full calls, counting any NSW_1 as a repeat | 3 of 3 | 1 of 3 |
| Full calls, counting only confirmed full calls | **0 of 3** | 0 of 3 |

**Reading:** NSW_1 as a class meets the criterion in about half of recordings or fewer, depending on how gaps are measured. The full call by itself is not shown to meet it; only three recordings have enough confirmed calls to ask. The criterion was designed for recordings of isolated or free-swimming animals, not a resident group at one site, so meeting it would not make this a signature whistle.

## 4. Minimum number of occasions

| Source | What it supports |
|---|---|
| Labelled set, 2019-20 | **29 dates, 36 recordings** with a full call |
| Unlabelled, 2021 | at least 4 recordings |
| Unlabelled, 2023 | at least 2 recordings |
| Unlabelled, 2019 and 2020 | at least 2 recordings each; may be the same ones as the labelled set, so not added |

- **Total: at least 31 dates** (29, plus one each in 2021 and 2023) and **at least 42 recordings**.
- **How the unlabelled minimum works.** Clips covering the same time-in-recording, on the same hydrophone and in the same year, but holding different sound, must come from different recordings. This assumes one recorder per hydrophone label. It ignores calls at other times, so the true number could be much higher.
- **The "32 time blocks" in note 15 is not a count of occasions.** It is neither an upper nor a lower limit.

**One sentence:** the full call was recorded on at least 31 separate dates across four calendar years (2019, 2020, 2021 and 2023), by AI reading of the pictures, but these data cannot say how many dolphins made it, whether it was the same one each time, or what share of untestable NSW_1 whistles carry the full form.

## Limits

- One AI reader. The line between "full" and "dip not visible" is soft; "both bursts" is the firmer figure.
- I knew what the call looks like and the group sizes, but not which picture was which.
- Separate dates are not independent animals. All recordings come from one small group at one site.
- **Two deviations from the plan.** The 2023 minimum rose from 1 to 2 recordings after I repeated the same-sound check in the 3-11 kHz band; steady hum had made two different recordings look alike. The burst 2 check in section 1 was also added later.
- **Tests run:** 2 Fisher tests, 20 comparisons with shuffled types, and roughly 110 intervals across subsets. None corrected. The conclusions rest on counts and proportions.

## Next steps
1. Have a dolphin acoustician rate `round4_occasions/blind/` (the 28 `L` sheets matter most).
2. Ask the authors for the original recordings around the 419 untestable NSW_1 whistles. That would settle the true share.
3. Ask for video or caller identity on the 29 dates. That is the only route to the one-dolphin question.

## Files in `round4_occasions/`
`PRESTATED.md`; `labelled_events.csv` (128 whistles with readings); `by_date.csv`, `by_recording.csv`; `blind/` sheets; `ratings_*.csv` with hashes taken before unblinding; `blind_H_unblinded.csv`; `out_s5.txt` to `out_s7.txt`; scripts `s1` to `s8`. Keys are in `work/`: do not open them before re-rating. Run `s1_stitch.py` again to rebuild the stitched audio.
