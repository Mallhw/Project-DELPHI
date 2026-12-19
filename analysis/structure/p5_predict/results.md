# Plan 5: how much structure does a prediction model find? (bits removed by context)

## Setup
- **Data:** 8,354 labelled whistles in 261 recordings (Nov 2019 – Mar 2020), ordered by start time within each recording.
- **Tokens:** whistle *type* (10 tokens) or *type + sub-type* (90 tokens).
- **Gap bins:** the gap to the previous whistle is binned as start, overlap, <0.5 s, 0.5–2 s, 2–10 s or >10 s. A gap over 10 s starts a new "bout".
- **Evaluation:** 5-fold cross-validation grouped by recording, so no recording appears in both training and test. Smoothing constants are tuned on an inner split.
- **Score:** cross-entropy on held-out recordings, in **bits per whistle**. Lower means more predictable.

**Models:**
- unigram (no context);
- "repeat previous" baseline, as probabilities;
- bigram and trigram with backoff smoothing;
- bigram + gap bin;
- 1-layer GRU over the whole recording;
- GRU + gap bin.

**Controls:**
- (i) whistle order shuffled within each recording;
- (ii) whistle order shuffled within each bout, which keeps *who is active when* and destroys only the order inside a bout.

Shuffle controls use 5 seeds for n-grams and 2 for the GRU. Seed-to-seed spread is ≤ 0.02 bits.

## Headline numbers (bits per whistle)

| Model | Type: real | Type: shuffled in bouts | Type: shuffled in recordings | Type+sub: real | Type+sub: shuffled in bouts | Type+sub: shuffled in recordings |
|---|---|---|---|---|---|---|
| unigram (no context) | 2.529 | 2.529 | 2.529 | 5.203 | 5.203 | 5.203 |
| repeat previous | 2.011 | 2.083 | 2.485 | 5.027 | 5.057 | 5.204 |
| bigram | 1.843 | 1.929 | 2.386 | 4.590 | 4.685 | 5.137 |
| trigram | 1.784 | 1.855 | 2.333 | 4.578 | 4.678 | 5.152 |
| bigram + gap | 1.784 | 1.889 | 2.395 | 4.570 | 4.700 | 5.215 |
| GRU | 1.718 | 1.773 | 2.091 | 4.309 | 4.376 | 4.751 |
| **GRU + gap** | **1.642** | **1.687** | 2.098 | **4.236** | **4.320** | 4.791 |

## What it means

1. **Context makes the next whistle much more predictable.**
   - Type level: the best model saves **0.89 bits per whistle**, 35% of the 2.53 bits needed with no context.
   - Sub-type level: it saves **0.97 bits**, 19% of 5.20 bits.
2. **Almost all of that is "who is calling right now", not order.** Splitting the 0.89 bits at type level (GRU + gap):
   - **0.43 bits:** which dolphins are present in the recording (real-order unigram minus shuffled-in-recordings GRU).
   - **0.41 bits:** which dolphins are active in the current bout (shuffled-in-recordings minus shuffled-in-bouts).
   - **0.045 bits:** the actual order of whistles inside a bout (shuffled-in-bouts minus real). That's about **5% of the gain, or 1.8% of the total uncertainty**. It's small but consistent: real order beats the within-bout shuffle in all 5 folds, by 0.00–0.09 bits.
   - Sub-type level: true order is worth **0.084 bits**, positive in all 5 folds.
3. **Repetition is the main pattern, and it's mostly about bout make-up.**
   - Adjacent whistles share a type 63% of the time and a sub-type 23% of the time.
   - At type level, the bigram's saving over unigram comes entirely from repeats: +1.57 bits per repeat event. On switches it does worse than unigram (−0.76 bits), because it bets on a repeat.
   - Shuffling within bouts keeps most repeats, because bouts are dominated by one or two callers.
4. **When the caller changes, the previous whistle barely predicts which type comes next.**
   - Given a switch, the bigram saves 0.18 bits at type level (2.78 → 2.60), but the within-bout shuffle already saves 0.14.
   - So genuine "A is followed by B" structure is **about 0.04 bits** at type level and about 0.08 at sub-type level. That fits the earlier notebook finding that direction effects rest on a few pairs, such as Nana → Yosefa.
5. **Context beyond one step adds nothing specific to order.**
   - Trigram beats bigram by 0.06 bits, but by 0.07 in the within-bout shuffle too.
   - The GRU beats bigram by 0.13 bits (0.16 in the shuffle).
   - The extra gain from longer memory is about remembering who is present, not about sequence rules.
6. **Timing helps a little, mostly as a bout boundary.**
   - The gap bin adds 0.06–0.08 bits.
   - The bigram saves 1.1 bits after short gaps (<0.5 s or overlapping, 80% repeats) but only 0.15 bits after gaps over 10 s.
   - Timing alone, with no token context, saves only 0.03 bits.

**Verdict:** at the level of labelled whistle types and sub-types, the sequence looks like **"who is calling, and they tend to repeat"**, with only a thin layer (~0.05–0.08 bits per whistle) of genuine order. There is no sign of multi-step grammar in these tokens. This doesn't rule out structure *inside* whistles (contour variation, loops) or in the timing between callers. Those are the places to look next: plans 2 and 3.

## Caveats
- **Labelling may be incomplete.** We don't know whether every whistle in a recording was labelled, so missing whistles would break up real sequences and understate order effects.
- **Overlaps.** 12% of whistles overlap the previous one, which means more than one dolphin is calling at once. A single ordered sequence is a simplification.
- **Mixed callers.** Types are signature whistles, so a token mostly means *who* is calling. These tests measure caller order as much as "word" order. Copies of another dolphin's whistle would blur this.
- **Small data.** 261 recordings with a median of 25 whistles each. A larger model might find more structure. The GRU is small (64 units) with early stopping.
- **Bout definition.** The >10 s gap cut-off is a choice. The within-bout shuffle can only remove order *inside* bouts it defines.

## Files
- `common.py`: data loading, tokens, gap bins, shuffles, grouped folds.
- `ngram.py`: n-gram, repeat and gap models; writes `ngram_results.csv` and `detail_*.parquet`.
- `gru.py`: GRU models; writes `gru_*.csv`.
- `all_results.csv`: everything combined.
- `predictability.png`: the figure.
