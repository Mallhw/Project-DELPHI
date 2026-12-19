# Pilot: do dolphin clicks and bursts have repeated types, and do they relate to whistles?

Run 19 Dec 2026 on local OpenWhistle audio. Scripts, tables and pictures are in `pilots_clicks/`.

## Short answer
1. **No sign of coda-like click rhythms.** Groups that look irregular are mostly regular trains in which the detector missed some clicks. The same test finds sperm whale coda types easily.
2. **Click rate has two broad modes**, bursts (gap about 4 ms, about 240 clicks/s) and trains (gap about 55 ms). Within each there is no reliable evidence of further types, and the space between them is not empty.
3. **Bursts start during whistles about 17% less often than chance** (846 starts, 1,017 expected). This holds in both halves of the data, and a planted-burst test does not reproduce it as an artefact. I found no locking to whistle starts. It is the one positive lead, and it is modest.
4. **30 of 30 regular detections looked real** by eye, against 0 of 15 decoys. Only 3 of 15 short "isolated groups" did.
5. **Warning for the earlier click list:** about 13% of it (1,247 of 9,377 runs) sits at a gap of exactly 10 ms, nearly all in 2023-24. This is almost certainly a 100 Hz electronic buzz, not dolphins.

## Data and detector
- 31,680 clips, 113.7 h: all 159 files, minus the 100 reserved clips, which were excluded by code and never shown.
- Discovery half = even-numbered files, held-out half = odd-numbered files. Clips are scattered across files with no recording ID, so **the same recording session can be in both halves**. Held-out agreement shows a result is stable, not that it holds for new sessions or animals.
- Loose detector: every sharp peak above 15 kHz, at least 8x the clip median, with no regularity needed (5.47 million peaks).
- Strict runs, used for pilots 2-4: at least 12 clicks, smooth gaps, median gap at least 2 ms, 6,434 runs. Shorter gaps were dropped because echoes fill that range.
- False-alarm check (gaps shuffled within the clip, at least 12 clicks, 2019-21, gap at least 2 ms): 5,852 real runs against 549 shuffled, about 9%. In 2023-24 the 6-10 ms range is no better than shuffled before buzz clips are removed (455 against 421).
- 1,040 clips were removed as buzz, machine-regular runs or two faulty channels (2023 channel 2, 2024 channel 0). The "machine-regular" rule may also have removed some very steady real bursts (124 clips in 2019-21).

## Pilot 1: repeated rhythm types
**Method.** A click classifier trained on discovery files only (held-out AUC 0.84; 0.90 in 2021, 0.65 in 2023) removed likely shrimp snaps. I kept isolated groups of 3-10 clicks from 2019-21, which gave 4,610 groups. The test counts discovery/held-out pairs whose gap patterns agree within 10%, against the same groups with their gap order shuffled. A second null keeps each group's speed and steady drift and shuffles only the rest.

| Set (discovery / held-out) | Matches vs order-shuffled | p |
|---|---|---|
| Irregular, 3 clicks (418/433) | 1.00x | 0.47 |
| Irregular, 4 clicks (277/242) | 1.04x | 0.28 |
| Irregular, 5 clicks (217/204) | 1.09x | 0.26 |
| Irregular, 6 clicks (171/133) | 1.88x | 0.02 |
| Irregular, 7 clicks (123/117) | 1.84x | 0.03 |
| Irregular, 8 clicks (125/114) | 3.56x | 0.002 |
| Three bursts in a row (204/201) | 0.96x | 0.80 |
| Sperm whale, 5 clicks (200/200) | 4.76x | 0.002 |
| Sperm whale, 7 clicks (200/185) | 21.2x | 0.002 |

**Why the 6-8 click excess is not a rhythm**
- Neighbouring gaps pile up at a 2:1 ratio, which is what one missed click produces.
- In 77% of doubled gaps (n=235) there is a quieter click at the exact midpoint, against 9% of ordinary gaps (n=2,340).
- After removing regular groups (37%) and groups explained by missed clicks (28%), 36% remain. Their match ratios for 3-7 clicks are not significant (p 0.13-0.54).
- At 8 clicks there is still an excess (p=0.006), but it is 4 matching pairs, and these are steady trains with a long last gap or one stray or missed click.
- In 16 random leftovers viewed as pictures, I judged about 12 to be pieces of a regular train or burst, 4 unclear and 0 clear coda-like patterns.

**Sensitivity.** Five planted types making up 5% of irregular groups were detected at 4-7 clicks. At 2% they were missed at 4 clicks. So a small set of types shared across at least about 5% of groups would probably have been seen; rarer types could be missed.

**Tests that gave the opposite answer, and why I discount them**
- Two other nulls (independent gaps with the same spread; gaps blurred by 25%) gave large "excesses" in every set, up to 32x. They are unfair: they destroy the evenness of ordinary trains, so any regular train beats them.
- The drift null also stayed high at 5 clicks (3.6x, p=0.004, only 5 matching pairs).
- The curve of click rate within runs (1,750 bursts, 3,540 trains) clusters slightly better than heavy-tailed random clouds (silhouette 0.453 vs 0.412 and 0.275 vs 0.245, both p=0.016, the lowest possible). The scatter is one cloud with a dense "steady rate" centre and no separate islands. I read this as a continuum, but the test does not settle it.

## Pilot 2: one continuum or several modes?
Silverman tests on log gap, one run per clip (3,329 runs).
- **More than one mode:** p=0.01 in both halves (1,706 and 1,623), and in 2019, 2020 and 2021. Peaks near 4.2 and 54-56 ms. 2023 channel 0 agrees (p=0.02); 2023 channel 1 does not (p=0.18).
- **More than two modes:** not supported (p=0.31 overall; 0.68 and 0.07 in the halves).
- **The gap between the modes is partly filled:** 9-14% of runs lie at 8-20 ms in 2019-21, and 24-40% in 2023-24.
- **Bursts alone (1,057):** a second small bump near 11-12 ms (p=0.01). It is at the edge of my 15 ms cut, so it is probably the start of the train mode. Peaks at 2.3-2.9 and 4.2-4.5 ms change with year and are not established types.
- **Burst duration (1,057):** one mode, median about 70-120 ms depending on year and channel (p=0.79 for more than one). The 12-click minimum sets a floor, so short bursts are missing and the link between rate and duration is partly built in.
- **Median burst rate by year and channel:** 166-243 clicks/s. Equipment, animals and clip selection all change between years, so I do not read this as behaviour.

## Pilot 3: timing against whistles
Whistle times come from the existing labels. Null = burst times rotated within each clip, 2,000 times.

| Set | Clips | Starts | During whistles | Expected | Ratio | p |
|---|---|---|---|---|---|---|
| Bursts, discovery | 600 | 993 | 431 | 525 | 0.82 | 0.0005 |
| Bursts, held-out | 575 | 936 | 415 | 493 | 0.84 | 0.0005 |
| Trains, discovery | 1,219 | 1,911 | 939 | 977 | 0.96 | 0.046 |
| Trains, held-out | 1,170 | 1,822 | 923 | 962 | 0.96 | 0.03 |

- **By year, bursts:** the ratio is below 1 in all five years (0.94, 0.82, 0.87, 0.73, 0.72), but 2019 alone is not significant (p=0.16). Removing likely two-hydrophone copies gives 0.84.
- **Second null** (bursts taken from another clip of the same year and similar length): 0.86 in both halves.
- **Before or after?** Bursts are more common than chance in the second after a whistle ends (about 1.2-1.3x) but also 1-2 s before one starts (1.44x and 1.30x). That pattern fits "bursts fall in the gaps between whistles" better than a fixed order. The 0.5 s before a whistle shows nothing significant in either half.
- **Trains:** 4% fewer during whistles; too small to rely on.
- **NSW_1:** only 102 clips and 225 bursts. No excess before NSW_1 was visible (0.25 s before: 1.41x, 95% interval 0.76-2.34). This is underpowered and neither supports nor contradicts the known burst before NSW_1.

**Could it be a detector artefact?** Three checks:
- *Planted bursts:* I added 600 real bursts at random times and reran both detectors. The artefact-only ratio was **0.99 (0.90-1.07; 408 recovered bursts)**, against 0.82-0.84 observed. Planted bursts were found equally well inside (70%) and outside (66%) whistles. They did erase 5% of the whistle windows they touched and create false ones in 3%, so the corruption is real but small.
- *Quiet against loud bursts:* the quieter half shows the effect at least as strongly (0.80 vs 0.86). Corruption by loud bursts would predict the reverse.
- *Snaps:* 43,805 snap-like peaks, which dolphins do not control, gave 1.02.

## Pilot 4: picture check
60 pictures in random order, rated before opening the key.

| Kind | Real regular clicks | Unclear | Not |
|---|---|---|---|
| Bursts | 15 | 0 | 0 |
| Trains | 15 | 0 | 0 |
| Short isolated groups | 3 | 2 | 10 |
| Decoys (random windows) | 0 | 1 | 14 |

For bursts and trains, 30/30 means the true share is probably above 90%. The rater was Claude, one pass, not a trained listener. The check shows they are real click series, not which animal made them. The groups here came before the click classifier was added.

## Number of tests
About 320 dolphin tests, not counting controls: 78 in pilot 1, 45 in pilot 2, about 200 in pilot 3 (mostly time bins). At p<0.05, about 16 would pass by luck. I only lean on the results that repeat in both halves with a working control: two rate modes, and fewer bursts during whistles. The p-values treat clips as independent, which they are not, so they are too small.

## Limits
- No caller identity, so I cannot say whether one dolphin avoids doing both at once or different dolphins take turns.
- Clips were chosen for containing whistles. Bursts in whistle-free periods are missing, so nothing here describes how often bursts occur overall.
- Whistle times sit on a 0.4 s grid. Bins finer than that mean little, and precise timing needs better whistle edges.
- Audio stops at 48 kHz, and dolphin clicks carry much energy above that, so faint clicks are missed. That is what creates the false rhythms.
- Planted bursts had sound below 3 kHz removed, so the artefact test is close but not exact.
- The rhythm test covers 2019-21 only and up to 8 clicks.

## What I would do next
1. Drop "coda-like click types" as a main project on this data.
2. Remove the 10 ms buzz from the earlier click list, and check whether the 100-clip blind set contains buzz clips. I did not look.
3. If following up on bursts and whistles, get exact whistle edges for the roughly 1,200 clips with bursts, then repeat the test within recordings, if the authors can supply recording IDs.

## Files
- `s1_peaks.py` detector; `s2_events.py` runs and groups; `s4_clicktype.py` classifier
- `s5_rhythm.py`, `s6_rhythm2.py`, `s7_missed.py`, `s7b_hits.py`, `s11_irregular_pics.py` pilot 1
- `s8_modes.py` pilot 2; `s9_whistles.py`, `s10_inject.py`, `s13_during.py` pilot 3
- `s3_pictures.py`, `s3_score.py` pilot 4; `s12_oldfinder.py` buzz check
- Most scripts were run before the shared memory rules and use up to 8 workers. Lower the `Pool(...)` numbers before rerunning.
