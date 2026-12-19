# Context: what is already known (from the user's own repos, unpublished)
Data: OpenWhistle (arXiv 2609.34839, Sumbre lab; CC BY 4.0). Five known dolphins at Dolphin Reef (4 T. truncatus ponticus, plus visiting T. aduncus Yosefa).
- classification: 8,354 expert-labelled whistles, 261 recordings, Nov 2019-Mar 2020, 44.1 kHz; type names are whistle shapes, NOT callers; recording names/times available.
- pretraining: 31,780 clips (median ~8 s, mean 13 s), 114 h, 96 kHz, 2019-2024; only year, hydrophone, start time; NO recording ID or date. Whistle-free audio was removed. Some 2023-24 moments are on two hydrophones.
- 6,272 h were recorded in total but not released. No video, behaviour or caller identity.
Sperm whale: DSWP audio (1,501 clips), Sharma 2024 Dominica codas, Begus coda-vowel annotations, Galapagos codas.
Already found (do not re-propose as new):
- NSW_1 whistle has a broadband burst in 55% vs 2-10% for other types. AUTHORS ALREADY REPORTED a burst-preceded non-signature whistle (2024 preprint, bioRxiv 10.1101/2024.10.15.618471).
- 2021 multi-loop upsweep: ~1/5 of 2021 detections, loops 0.77 s apart, last loop longer/higher, not byte-identical; caller unknown.
- Dana-type next to Neo-type 148 vs 28 expected; Dana (Neo's mother) died 2013.
- Nana->Yosefa more common and faster (0.21 s) than expected; the two types are hard to tell apart.
- Trigram beats bigram by ~0.09 bits; order effects modest. Zipf: not strictly, noise passes the eye test.
- Frozen dolphin wav2vec2 layer 4: 83.6 macro-F1. Embeddings strongly confounded by year/hydrophone.
- First click finder over all 114 h: 4,720 click trains (217 with gaps shuffled), 5,154 bursts (1,437 shuffled). Unvalidated; requires smooth gaps, so it cannot see coda-like rhythms.
- Sperm whale: a-codas (1+1+3) ~130 ms longer than i-codas, only ~17 ms at switches <10 s (n=34).
Recording setup, cut-up looping whistles (~1 in 5 labels is a piece) and overlap are major confounds.
