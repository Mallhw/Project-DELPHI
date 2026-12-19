# Marking whistles, click trains and bursts by hand

100 five-second clips of unlabelled OpenWhistle audio (96 kHz), to measure how well the automatic finders work.

- `index.html`: the marking page. Marks are saved in the private page's database, not in this folder.
- `clips_key.csv`: where each clip came from and why it was picked. **Don't open it until marking is finished.**
- `click_runs_all.csv`: every click train (gaps of 10 ms or more) and burst (under 10 ms) that `scripts/find_dolphin_clicks.py` found in all 159 files. Unchecked: with gaps shuffled, it still finds 217 trains (against 4,720) and 1,437 bursts (against 5,154).
- `clips/` is not committed. Rebuild it with `python scripts/make_marking_clips.py <pretraining folder>`; the sample is fixed.

60 clips are random moments, 20 hold an automatic click train and 20 an automatic burst. Every block of ten has the same mix, so a partly finished set is still usable. Estimates of how common a sound is must use the 60 random clips only.

## Correction, 19 Dec 2026

About 16% of the runs in `click_runs_all.csv` (1,574 of 9,874) have a gap of almost exactly 10 ms. Nearly all are from 2023, where they are 43% of runs. That steady 100-per-second rate is almost certainly electrical buzz, not dolphins.

- They are now marked `likely_buzz = yes`. Leave them out of any analysis.
- Without them there are 4,188 click trains (not 4,720) and 4,112 bursts (not 5,154). A few real runs near 10 ms may be marked too.
- The shuffled-gap counts above were not recalculated.
- 8 of the 100 marking clips overlap one of these runs. The clips are unchanged, because marking by ear is the check.
