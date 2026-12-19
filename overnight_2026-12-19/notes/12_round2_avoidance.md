# Round 2: do dolphins avoid starting bursts during whistles?

Run 19 Dec 2026. Scripts, tables and the plan are in `round2_avoidance/`.

## Verdict
- **OpenWhistle: survives.** Bursts start with a whistle in progress about 15-18% less often than chance (ratio 0.85 and 0.82 under the two nulls that passed calibration). It holds in both halves. Masking, the 0.4 s grid, clip edges, the 10 ms buzz and a few odd clips do not explain it.
- **It is weaker in one respect.** It is clear for loud and medium bursts (ratios 0.70-0.81) and not shown for the quietest third (0.95, interval 0.84-1.05).
- **Oltremare: not replicated, and not contradicted.** The human labels give 19 overlaps against 16-17 expected. That is far too few: the chance of detecting a true 17% drop was about 8%.

![Figure](round2_avoidance/fig_avoidance.png)

Left: whistle presence around burst onsets. Right: main ratios. OpenWhistle rows use the moment 60 ms before onset; Oltremare rows use the onset itself.

## Part 1: attacks on the OpenWhistle result
Same 1,929 bursts in 1,175 clips as the pilot. The 100 reserved clips stayed excluded and their key was not opened.

### The deciding test
I re-measured whistles from spectrogram ridges in 5 ms steps. Planting real bursts at random times then showed a problem: **the burst itself hides the whistle from the ridge tracker**, giving a false ratio of 0.92 (0.86-0.97) at onset. The raw onset ratio of 0.75 is therefore too strong.

So I asked whether a whistle was in progress **60 ms before** the burst, which the burst cannot hide. I chose this after seeing the first results, but before running it.

| Bursts | Null | Bursts tested | Seen / expected | Ratio (95% interval) |
|---|---|---|---|---|
| All | whistles re-laid in the clip | 1,867 | 509 / 602 | **0.85** (0.79-0.90) |
| All | bursts swapped between clips | 1,718 | 452 / 550 | **0.82** (0.76-0.89) |
| Half 1 | re-laid | 970 | 265 / 306 | 0.87 (0.79-0.94) |
| Half 2 | re-laid | 897 | 244 / 297 | 0.82 (0.75-0.90) |
| Half 1 | swapped | 801 | 217 / 254 | 0.86 (0.76-0.96) |
| Half 2 | swapped | 701 | 189 / 223 | 0.85 (0.74-0.97) |
| **Planted control** | re-laid | 1,827 | 665 / 672 | 0.99 (0.94-1.04) |

The shortage begins about 0.2 s before the burst and lasts roughly 1 s after it.

### Were the nulls fair?
Every clip in the burst set starts and ends with a detected whistle, so the worry about clip edges was justified. I tested four nulls on synthetic data with no interaction (60 runs each).

| Null | Plain world | Edge-heavy world | Use |
|---|---|---|---|
| Rotation (pilot's) | 1.00, 3% false alarms | 0.96, **25%** | not relied on |
| Gap permutation | 0.97, **22%** | 0.99, 7% | not relied on |
| Whistles re-laid, edge whistles fixed | 1.00, 5% | 1.00, 2% | used |
| Swap (matched year-hydrophone, length, whistle share) | 1.01, 0% | 1.01, 5% | used |

- In a simulated continuous recording cut whistle-to-whistle, the two chosen nulls averaged 1.00, with 8% and 0% false alarms. The 8% is slightly over my 7% limit.
- If bursts and whistles share busy periods, all four nulls drift up to 1.04-1.06. That would hide avoidance, not create it.

### Other attacks
- **Masking: ruled out for detectable bursts.** 4,772 matched pairs of equal-loudness planted bursts, inside and outside whistles: found 39.4% against 39.1%, ratio 1.01 (0.98-1.03). Loud whistles gave 1.00 (0.96-1.04). Bursts below the detection threshold cannot be tested.
- **Fixed-rate artefacts:** the 100 Hz buzz clips were already excluded. I found another pile-up at 2.0-2.15 ms (86 bursts, 78 clips), right at the detector's cut-off and possibly echoes. Keeping only 3-8 ms gaps gives 0.79 (0.72-0.87).
- **A few clips:** removing the 40 clips most in favour and the 40 most against gives 0.83. Removing only the 40 most in favour still gives 0.92. Leaving out any one file gives 0.84-0.85.
- **Years:** below 1 in all five. 2020 is not significant under the re-laid null, and 2024 has only 46 bursts.
- **Late onsets:** in 44% of bursts sound was already rising before the detected start (24% at chance times). With clean onsets only: 0.86 (0.78-0.94).
- **Interior of clips only:** 0.82 (0.76-0.88).

### A test that disagreed
With a looser whistle threshold (7 dB instead of 9 dB) the effect vanishes: 0.99 (0.94-1.04). I rated 120 pictures blind, showing only sound before the reference time. Only 17 of 50 of the extra 7-9 dB "whistles" looked real, against 38 of 50 above 9 dB. Many false ones were stripes from bursts already under way, which cancels the effect. The stricter 12 dB threshold gives 0.80. The ratings alone give 0.77 but with a wide interval (0.52-1.24), and the rater was Claude, one pass.

## Part 2: Oltremare (24 h, seven dolphins)
All 287 label files and 287 recordings were used: 516 labelled bursts and 3,457 whistle labels, covering about 2.5% of the time. An earlier note had already reported overlaps near chance, so this was not fully blind.

| Bursts | Null | Seen / expected | Ratio (95% interval) | p |
|---|---|---|---|---|
| **Human labels (primary)** | shift over 1 min | 19 / 16.5 | 1.15 (0.67-1.65) | 0.60 |
| **Human labels (primary)** | gaps permuted | 19 / 17.2 | 1.11 (0.66-1.54) | 0.72 |
| Pilot's detector, 1,565 bursts | shift over 1 min | 50 / 61.8 | 0.81 (0.55-1.10) | 0.24 |
| Pilot's detector | gaps permuted | 50 / 59.9 | 0.84 (0.56-1.11) | 0.28 |
| Pilot's detector | shift 5-30 s | 50 / 53.1 | 0.94 (0.67-1.19) | 0.75 |

- The detector result resembles the claim in size but is not evidence for it. Every interval includes both 0.83 and 1.
- Here masking is real but small: planted bursts were found 5% less often inside whistles (ratio 0.95, 0.92-0.97). That would account for part of any drop.
- **Sample needed:** about 10,000 labelled bursts for 89% power, or roughly 20 such days.

**How annotators handled overlap**
- They did label overlaps: 19 of 516 bursts start inside a whistle label.
- Detected bursts had a human pulse label 13% of the time away from whistles (n=1,508) and 11% when overlapping one (n=57). No clear bias, but 57 is too few to exclude one.
- The labels are far from complete for bursts.
- Ridge "whistles" under pulses were rarely labelled (35% against 82%), but in pictures nearly all 24 unlabelled ones I viewed were burst stripes, not missed whistles.
- For that reason I discount the ridge-based Oltremare ratios of about 2. They are false whistles made by bursts.
- **The categories differ.** In the pictures I checked, Oltremare "bursts" were often slower pulse series, not the roughly 240 clicks/s bursts in OpenWhistle.

## What it means
- **Would mean:** at Dolphin Reef, the sound reaching one hydrophone contains fewer burst starts during whistles than independent timing predicts.
- **Would not mean:** that a dolphin cannot do both. Dolphins can reportedly whistle and click at once, and many bursts here did start during whistles.
- **Cannot be separated:** one dolphin not doing both at once, or several dolphins taking turns. That needs caller identity.
- The stronger effect for loud bursts could fit a single nearby caller, but loudness is not identity.

## Limits
- No recording IDs, so clips from one session are treated as independent. Intervals are too narrow, and the two halves may share sessions.
- The clips were chosen by the authors' whistle detector. If it misses whistles under bursts, some overlaps never entered the data. The pilot measured about a 5% loss per whistle window, which is too small to explain the effect alone, but I could not test the original selection.
- One site and five known dolphins, so this may not hold for dolphins in general.

## Number of tests
About 225, not counting calibration and planted controls: about 155 on OpenWhistle and 72 on Oltremare. Many are overlapping versions of the same question. I also looked at the Oltremare audio once at 72 files before the full run. The verdict rests on the two calibrated nulls in both halves and the two pre-stated Oltremare tests.

## Next step
Ask the OpenWhistle authors for recording IDs and, if possible, caller labels or video. Another single-day public recording will not settle this.

## Files
- `00_prestated_plan.md` plan, with the later addition marked
- `w0_events.py`, `w1_ridge.py`, `w2_prep.py`, `whdef.py` bursts, whistle edges, planting
- `nulls.py`, `n1_calib.py` nulls and calibration; `n2_real.py`, `n3_lag.py`, `n4_extra.py`, `p4_onset.py` tests
- `m1_mask.py`, `m2_plant.py`, `m3_tab.py` masking; `p1_slices.py`, `p2_panels.py`, `p3_score.py` blind pictures
- `o1_labels.py` to `o8_pool.py` Oltremare; `fig.py` figure; results in `out/`
- Labels were unpacked to `/Users/matt/Worker/data/oltremare_labels/`
