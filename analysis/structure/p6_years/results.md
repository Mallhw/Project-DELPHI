# Plan 6: how the repertoire changes, 2019–2024 (unlabelled OpenWhistle detections)

## What was done

- **Sample:** a stratified sample of up to 3,000 detections per year × hydrophone, 18,603 events in total (2023 ch2 has 204 and 2024 ch0 has 399, which is all of them).
- **Contours:** extracted with the project pitch tracker (`contour/track.py`): 23,313 contours.
- **Junk filter:** removes contours with more than 50% of points below 4.3 kHz (low-frequency noise lock), shorter than 0.2 s, with less than 0.25 kHz of pitch range, or out of band. That leaves 14,572 unlabelled and 5,627 labelled clean contours. The filter also removes 14% of labelled contours, which are tracker failures too.
- **Pitch contours only.** These are robust to year and hydrophone; wav2vec2 embeddings are not, and were not used.

Scripts, all in this folder:
- `extract.py`
- `common.py`
- `classify.py` (open set)
- `tune.py`
- `drift.py` (persistence and drift)
- `cluster.py` (UMAP + HDBSCAN on labelled and unlabelled together)
- `summarize.py`

## Open-set classifier (k-NN on log-pitch contour + duration)

**Held-out accuracy, holding out whole recordings:**
- Closed-set accuracy 0.72; macro 0.52. Contours alone are a weak type classifier.
- At the strict "known" cut-off (per-type 50th percentile of held-out own-type distance), it keeps 46% of whistles at 78% accuracy.
- Precision in that tier by type:

| Type | Precision |
|---|---|
| Neo | 0.87 |
| Luna | 0.85 |
| Nikita | 0.85 |
| Dana | 0.78 |
| NSW_1 | 0.70 |
| Nana | 0.52 |
| Yosefa | 0.48 |
| Shy | 0.20 |
| NSW_3 | 0.33 |

**Unknown handling:**
- Only 1% of the 2021 multi-loop upsweep loops get through as "known"; 65% land in the "unknown" tier.
- If a whole type is never seen in training, 0.1–7.6% of its whistles are still absorbed into each known type (Yosefa and Neo absorb the most).
- **The classifier is not trustworthy for type shares after 2020.** It puts a large new population into Nana/Yosefa (see Family A). The cluster analysis below is the main result.

## (a) Type shares by year (clusters; `type_share_by_year.png`, `category_share.csv`)

% of clean contours:

| Category | labelled | 2019 ch0 | 2020 ch0 | 2021 ch0 | 2023 ch0 | 2023 ch1 | 2024 ch0 | 2024 ch1 |
|---|---|---|---|---|---|---|---|---|
| Luna-like | 31.0 | 29.4 | 26.7 | 2.3 | 4.7 | 2.9 | 30.6 | 1.6 |
| Neo-like | 18.6 | 7.9 | 8.3 | 0.7 | 3.1 | 1.6 | 0.8 | 1.2 |
| NSW_1-like | 8.3 | 5.9 | 6.5 | 0.5 | 0.5 | 0.5 | 1.2 | 0.1 |
| Dana-like | 2.8 | 1.5 | 1.7 | 0.0 | 0.5 | 0.3 | 5.0 | 0.3 |
| Nikita-like | 2.9 | 2.0 | 1.8 | 0.0 | 0.4 | 0.2 | 0.8 | 0.2 |
| 2021 multi-loop upsweep | 0.2 | 0.6 | 0.6 | 35.7 (+C, D variants ≈ 40) | 0.0 | 0.1 | 0.0 | 0.2 |
| Family A+B (7.7 kHz-start slow upsweep) | ~1.3 | 1.7 | 2.5 | 8.4 | 23.6 | 36.3 | 7.0 | 37.7 |
| unclustered | 22 | 22 | 27 | 33 | 35 | 35 | 21 | 36 |

- **Calibration check:** the unlabelled 2019–20 audio looks like the labelled set (Luna about 27–29% vs 31%). The method therefore reproduces the known repertoire when it should.
- **Sharp break after 2020.** Luna-, Neo-, NSW_1-, Nikita- and Dana-like whistles fall to near zero in 2021 ch0, 2023 ch0/ch1 and 2024 ch1. Two whistles that are rare in 2019–20 take over:
  - the 2021 upsweep (in 2021);
  - Family A+B (in 2023–24).
- **2024 ch0 is the exception.** Only 242 clean contours, but it looks like 2019–20 (Luna 31%, Dana-like 5%). In the same year, ch1 looks like 2023. Channel and deployment matter as much as year. Without recording IDs we can't tell whether 2024 ch0 is a different place, a different time of year, or mislabelled metadata.

## (b) Dana and Shy, the absent dolphins (`persistence_per1000.csv`)

Per-type detectors were set to a 1% false-positive rate on the other labelled types. Rates are detections per 1000 clean contours.

**Dana:**

| Group | Rate |
|---|---|
| 2019 | 6.8 |
| 2020 | 12.1 |
| What the labelled mix predicts | 13.8 |
| 2021 | 1.1 |
| 2023 ch0 | 2.1 |
| 2023 ch1 | 0.0 |
| 2024 ch0 | 4.1 (1 contour) |
| 2024 ch1 | 0.5 |

- After 2020 that's 12 detections in all, below the roughly 10 per 1000 false-positive floor.
- The Dana-like cluster share agrees: 1.5–1.7% → 0–0.5%, except 2024 ch0 at 5% (about 12 contours).
- **Dana's whistle does not persist after 2020, except possibly in the small 2024 ch0 sample.**

**Shy: can't tell.**
- The contour detector has about 0 sensitivity on held-out Shy recordings (only 66 labelled whistles, and very variable).
- Its rising rate after 2020 (33–113 per 1000) comes from other upsweeps, mainly Family A. It is not evidence about Shy.

## (c) Drift (`drift.png`, `drift.csv`)

Each group's median contour was compared with the labelled median. The null is a bootstrap 95th percentile for the same n.

- **Within 2019–20** most types sit at the null (ratio about 0.7–1.6), so the method doesn't create drift.
- **Luna:** in 2021–24 the end of the whistle is about 0.8 kHz higher (8.9 vs 8.1 kHz; 2–3× the null) when ambiguous matches are included. In the strict tier there's no drift, because selection removes it. Inconclusive; possibly a small upward shift at the end.
- **Nana and Yosefa "drift"** (start about 7.8 kHz vs 6.1–6.4; 4–7× the null) is mostly Family A being absorbed into those labels, not real change in Nana or Yosefa.
- **Neo, Nikita, NSW_1 and Dana:** after 2020 there are too few genuine matches. What gets assigned is short and flat (about 9–10 kHz), most likely other whistles or fragments. No defensible drift estimate.
- **Bottom line:** the method can't separate "the same dolphin's whistle drifted" from "different whistles replaced it" after 2020, because the repertoire is mostly replaced. Recording IDs or caller identity would be needed.

## (d) Recurring unknown whistle families (`families.csv`, `clusters.csv`, `unknown_gallery.png`)

There are 95 HDBSCAN clusters (29% of contours unclustered). Families are clusters with ≤7% labelled members, n ≥ 50, after excluding the 2021 multi-loop upsweep clusters.

| Family | Contour (median) | n | Labelled members | Per 1000: 2019 / 20 / 21 / 23 ch0 / 23 ch1 / 24 ch0 / 24 ch1 | Repeats in event (obs vs chance) | Verdict |
|---|---|---|---|---|---|---|
| **A + B: slow upsweep from ~7.7 kHz** | Rises 7.7 → ~10.5–13 kHz over ~0.7–0.9 s; the tracker splits it into ~0.3 s pieces (A ≈ 7.7→8.9, B ≈ 9.8→11.5) | 2,537 | 1.35% of labelled (39 Yosefa, 29 Nana) | 17 / 25 / 84 / 236 / 363 / 70 / 377 | A 0.14 vs 0.11; B 0.03 vs 0.08 (not repeated) | **Main new candidate for 2023–24.** Present at ~1–2% in 2019–20 (labelled as Yosefa or Nana), dominant by 2023–24. Either a Nana/Yosefa variant whose use exploded, or another animal's whistle. |
| C: long rise to ~14 kHz (2021) | 6.8→14 kHz, 0.9 s | 85 | 0 | 2021 only (16.5) | 0.01 vs 0.03 | The gallery shows it's a longer 2021-upsweep loop; fold into the 2021 upsweep |
| D: low rise 3.3→7.9 kHz (2021) | flat ~4.5 kHz then rise | 140 | 0 | 6 / 3 / 26 / ~0 | 0.36 vs 0.05 | Same flat-then-rise shape; most likely 2021-upsweep loops cut short by the tracker |
| E: ~10 kHz FM tone (2023 ch0 only) | Continuous ~10 kHz tone wobbling ~10 times a second, 0.4 s+ pieces | 231 | 2.6% | 2023 ch0: 91; elsewhere ≈ 0 | 0.70 vs 0.23 | **Likely equipment or other non-dolphin tonal noise**; one channel and year only. Check by ear. |
| F: 7.6 kHz rise then drop | A-like start, then the tracker jumps down | 198 | 5% | 2023–24: 21–37 | 0.03 | A fragment plus tracker error; fold into A |
| G: 5.8→8.5 kHz rise (2024 ch1) | Follows a constant 8.8 kHz line | 112 | 7% | 2024 ch1: 34 | 0.00 | **Probably hum-contaminated.** A constant 8.8 kHz tone appears in 2023–24 ch1 spectrograms. |

**Fragmentation check for A + B:** when an A piece is followed within 0.15 s by another contour, that piece is B 29% of the time (B's base rate is 8%). The pitch is continuous across the join: A ends at 9.47 kHz and B starts at 9.72 kHz after about 35 ms. So A and B are one whistle.

## Headlines

1. **There's a near-complete repertoire turnover after 2020 on the main hydrophones.**
   - The 2019–20 signature whistles (Luna, Neo, NSW_1, Nikita, Dana) drop from about 50% of contours to under 6%.
   - The 2021 multi-loop upsweep dominates 2021 (about 36–40%).
   - A slow 7.7 kHz-start upsweep (Family A+B) dominates 2023–24 (24–38%).
2. **Family A+B is the new candidate.** It's rare in 2019–20 (about 1–2%, with labelled members called Yosefa or Nana) and then becomes the most common whistle. It differs from labelled Nana and Yosefa: it starts 1.3–1.6 kHz higher, rises more slowly and lasts longer. It isn't repeated within events. A playback-speed artifact is unlikely: earlier speed tests put 2023/2024 at ×1.00–1.05, which would need about ×1.2.
3. **Dana's whistle is not detectable after 2020**, except possibly in the small 2024 ch0 sample. Shy can't be assessed with contours.

## Caveats

- **No recording IDs.** Each group could come from a few sessions, places or seasons. Turnover could reflect *who was near the hydrophone* rather than repertoire change, and 2024 ch0 vs ch1 shows deployment matters.
- **Contour type assignment is weak** (macro 0.52), and Nana/Yosefa labels are confused even in the labelled set.
- **The tracker fragments long or faint whistles**, so families are partly tracker pieces. Two clusters (E, G) are probably tonal noise.
- **2019/2020 pretraining audio** may overlap the labelled recordings (Nov 2019–Mar 2020), which would make the calibration check partly circular.
- **Sample sizes:** 2023 ch2 (107 contours) and 2024 ch0 (242) are small.
