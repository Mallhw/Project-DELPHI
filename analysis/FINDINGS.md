# What the first full pass over OpenWhistle shows

Dec 16, 2026. 8,354 expert-labelled whistles (Nov 2019 - Mar 2020) and all 114 hours of unlabelled audio (2019-2024).
These are patterns in sound. Nothing here says what a whistle means. `SW_Neo` is a whistle *shape*, not proof that Neo made it.

## Holds up

**1. The "Dana" whistle keeps company with the "Neo" whistle.** Dana, Neo's mother, died in 2013, so another dolphin makes it.
Among whistles the classifier and the experts both agree on, the two are neighbours 148 times against 28 expected (46 recordings, 33 days).
It repeats in separate unlabelled audio: 26 vs 7 in 2019, 86 vs 25 in 2020. Luna is also Dana's calf, but Luna + Dana is *rarer* than chance (2 vs 8).
Open: does Neo make both, or does someone answer Neo? Loudness could not settle it (`same_caller_loudness.py`).
The authors already reported dolphins making dead mothers' whistles; the tie to Neo is what we add, if their full paper does not already have it.

![](figures/dana_neo.png)

**2. Burst + falling whistle (NSW_1).** 55% of labelled NSW_1 whistles have a burst, against 2-10% for every signature type.
It repeats in all three later periods, also with the start of each whistle hidden from the classifier (66%, 79%, 75% vs 31-41% at random moments).
In 2023-24 only Luna, Nana and Nikita were there, so at least one of them makes it. The 2023-24 sample is small (12).
Not new: the authors' 2024 preprint reports a non-signature whistle consistently preceded by a burst. Ours is a check in more audio.

![](figures/burst.png)

**3. One looping whistle fills 2021, and its last loop is different.** A 4.6 to 11 kHz rise makes up 55% of 2021 detections (about 66,000) and 0.1-3% in other years.
Loops come every 0.77 s with about 0.2 s of silence, so by the usual 0.25 s rule each series is *one* whistle of up to about 10 loops.
The last loop is longer (82% of series of 3+) and ends about 1 kHz higher. Series with more loops use shorter loops.
Special last loops are already known in signature whistles. Who made this one is unknown.

![](figures/last_is_longest.png)
![](figures/riser_2021.png)

**4. Order is not random, but the effect is modest.** With cut-up whistles joined and only unmistakable ones kept: repeats 0.869 vs 0.855 shuffled (p=.0003),
one-way order 72 vs 40 (p=.0007), and A-B-A 56% vs 46% (p=.0003, only 150 cases). Only the last two whistles help predict the next one.

## Warnings about the data

- **Cut-up whistles.** About 1 in 5 labelled whistles is a piece of a longer looping one (8,354 pieces, about 7,376 calls). In the 12 overlapping labels checked by eye, most were this, not two dolphins.
- **Sub-types are partly cutting.** Sub-type goes with position inside a cut-up whistle (Cramer's V 0.12-0.35). Do not treat the 90 sub-types as a vocabulary.
- **`SW_Yosefa` is not safely Yosefa.** A plain rise like it is common in 2023-24, after Yosefa left in 2021.
- **Labels have a ceiling.** Two experts agreed on 82% of a test sample. The classifier gets 85% on recordings it never saw, 96% when at least 80% confident.
- **The classifier does not travel well.** It is confident on 61% of 2019 whistles but 11% in 2023 and 5% in 2024. Unlabelled counts by type are rough.
- **2023-24 counts sounds twice.** Some moments were recorded by two hydrophones and appear as separate clips.
- **Audio without whistles was removed,** so burst-only and click-only exchanges are missing.

## Tried, not answered

- **Neo-type whistles after Neo died (Apr 2021).** 31 confident detections in 2023 (about 27 after removing doubles) look like Neo's, but the classifier's false-alarm rate could produce that many.
- **Finding the caller with two hydrophones.** Arrival delays are consistent and follow a moving animal, but only 5 mixed neighbour pairs could be placed.
- **A burst test by shape alone** failed: the rule caught other falling whistles.

## Ask the authors for

Full synced recordings with hydrophone positions, recording dates for the unlabelled clips, and video or behaviour notes.

## Rerun

`DATA` is the folder holding `openwhistle/`. `bursts_in_clips.py` also needs `DATA/spectrograms` from `scripts/export_spectrograms.py`.

    python analysis/extract_events.py DATA               # whistles and bursts in all audio
    python analysis/train_classifier.py DATA             # about 15 min on an M1 Pro
    python analysis/label_events.py DATA
    python analysis/strict_order_tests.py DATA           # findings 1, 4
    python analysis/unlabelled_tests.py DATA             # findings 1, 2
    python analysis/bursts_in_clips.py DATA              # finding 2
    python analysis/burst_check_start_hidden.py DATA     # finding 2
    python analysis/riser_2021.py DATA analysis/figures  # finding 3
    python analysis/subtypes_vs_cutting.py               # sub-type warning
    python analysis/two_hydrophones.py DATA && python analysis/who_is_where.py DATA
