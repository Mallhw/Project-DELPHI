# Pre-stated plan, round 4 (occasions). Written 19 Dec 2026 before any new result.
Already known to me from notes 14-15: 31 labelled full calls on 16 dates found by the round 3 finder; 51 of 134 clips with 0.5 s lead-in had no burst detected; calls in runs about 1.4 s apart; 229 tier A calls. I did not build that finder. I am an AI reading spectrograms, not a bioacoustician.

## 1. Labelled set
- Stitch: within a recording, place every clip (all types) at its label onset; contiguous where clips overlap or touch (gap <= 5 ms).
- Anchor: highest falling-whistle template score (round 3 `F` template, time 0 = start of fall) whose start lies from 0.1 s before label start to label end. Score >= 8 needed, else "fall not located". The anchor is chosen before lead-in is checked.
- Event: anchors within 0.3 s in one recording are one event.
- **Lead-in rule: at least 0.60 s of contiguous audio before the anchor** (typical burst 1 onset to fall start is ~0.53 s). Sensitivity 0.75 s.
- Routes: lead-in inside the NSW_1 label itself, or only through a neighbour label. Reported apart, because a long label may be long BECAUSE the annotator saw bursts.
- Primary reading: blind pictures, eligible NSW_1 mixed with 120 controls (other types passing the same anchor and lead-in rule: up to 30 Luna, 30 Neo, 60 other), mark at the anchor. Codes: F = two broadband bursts ~330 ms apart, whistle dip visible between, fall after; P = both bursts, dip not visible; 1 = one burst; 0 = no burst; U = unclear, or no fall at mark.
- Full form = F. "Both bursts" = F+P. Denominator = all eligible events, U included; also given without U.
- Secondary: automatic reading (round 3 burst rule, floor = 25th percentile per band over the recording) for all types.
- Intervals: resample dates (10,000). Leave-one-date-out range. Equal weight per date as sensitivity.
- Selection: eligible against not eligible on date, SNR, label duration, recordings covered.
## 2. Harder blind test
60 tier A (60 random clips, one random call each); 60 burst pairs 290-370 ms apart (burst 1 80-250 ms, burst 2 >= 80 ms, clean gap, as round 3) not called full, one per clip; 40 falls (score >= 11): 20 with one burst, 20 none. Last two groups year-matched to the first. Random time jitter. 2 = clear call (two bursts, dip between, fall after), 1 = probable (one part faint or hidden), 0 = no. Then 54 reshuffled with new jitter. Ratings hashed before the key is opened. I know the group sizes, not the membership.
Outcome: share rated 2 and >= 1 per group, Wilson intervals; weighted kappa and exact agreement on repeats.
## 3. Repetition
Overlapping same-type labels merged first. Share of events with another start 1-10 s away (either side): full calls to full calls; full calls to any NSW_1; NSW_1 rated 0 or 1 to any NSW_1; each signature type to same type. Null: types shuffled within recording. "Usual criterion" (from memory, no web): at least 4 occurrences in a recording and at least 75% of them within 1-10 s of another. Sensitivity: end-to-start gaps; merging gaps < 0.5 s.
## 4. Occasions
Labelled: dates with at least one F. Unlabelled: years; 60 s time-in-recording blocks (neither upper nor lower bound); and a hard lower bound = largest set of tier A clips in one year that cover the same time-in-recording on the same hydrophone with different audio.
