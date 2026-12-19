# Pre-stated plan (written 19 Dec 2026, 01:15 Mac clock, before any 2019-2024 clip was matched or any Oltremare audio opened)
**Already seen:** labelled NSW_1 pictures (44.1 kHz); the train-label distribution of burst end minus whistle start; waveforms of 8 labelled bursts;
the earlier report's burst rates (labelled 55% vs 2-10%; nearest-neighbour "NSW_1" in 14 unlabelled shards, unvalidated); note 04's Oltremare label counts
(13 of 3,451 whistles within 0.2 s of a burst, all types pooled). None of the 8,354 labelled whistles was found inside the 2019-20 96 kHz clips, so those clips are different recordings.

**Fixed tools (tuned on train labels only).** Pitch: `ridge.py`. Matcher: `match.py`+`clf.py`, pitch from the whistle start onwards only; NSW_1-shaped = p > 0.8
(held-out labels: precision 0.72, recall 0.44). Other shapes = same procedure with Luna, Neo, Nikita, Yosefa, Nana, Dana templates, p > 0.8.
Burst: `burst.py`, 6-18 kHz median level > 10 dB over the clip's 20th percentile for >= 60 ms. Second, independent band: 24-44 kHz (above the pitch band).
Linked burst: starts before the whistle and ends between 150 ms before and 100 ms after the matched whistle start.
Excluded: 100 blind-test clips of another project. 2023 channel_2 and 2024 channel_0 (known faulty) are reported but not in the primary test.

**PRIMARY TESTS (two-sided, alpha 0.05 after Holm over all 15)**
- A1-A5, one per year (2019, 2020, 2021, 2023, 2024): linked share among NSW_1-shaped whistles vs circular shift of the burst track within the clip (clips >= 3 s, 2,000 shifts, at least 1 s).
- B1-B5, one per year: linked share, NSW_1-shaped vs all other shapes pooled; clip-level permutation of shape stratified by hydrophone.
- C1-C3, labelled clips: linked NSW_1 bursts vs other bursts in the same recordings: (C1) log duration, (C2) log pulse rate, (C3) spread of log pulse rate. Recording-level permutation.
- D1, Oltremare: contour clusters built on odd five-minute files; the cluster with the highest burst-linked excess there is tested once on even files vs circular shift.
- D2, Oltremare: whistles called NSW_1-shaped by the frozen matcher, linked share vs circular shift.
**Passing for "repeats across years":** at least four of five years pass both A and B, and the linked share is at least 5 times the shifted share.
**Same timing:** the year's median (burst end - whistle start) within 25 ms of the pooled value, with the interval reported.
**"Fixed type":** the linked bursts' spread (middle half) of duration and pulse rate is at most 0.7 of that of other bursts. Otherwise say "associated, not stereotyped".
**Independent-group claim** needs D1 or D2 to pass plus at least 70% of inspected cases looking right.
**Controls:** inject real bursts over non-NSW_1 whistle starts and measure false NSW_1 calls; delete channel duplicates (2023-24 same time on two hydrophones); cap matches per clip and per start-time hour mark;
the 24-44 kHz band; burst decay after its end (echo); leave out clips with regular machine pulses; picture audit, 40 cases + 40 controls, with the part before the whistle hidden while judging contour.
All other numbers are secondary and labelled so.
