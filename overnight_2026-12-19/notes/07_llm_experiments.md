# How well do language models predict dolphin whistles?

2026-12-19. Scripts, logs, per-item predictions and the pre-stated plan: `pilots_llm/` (plan in `PRESTATED.txt`). Everything ran locally; no web, downloads or repo changes.

## Bottom line

**Language models predict the next whistle a little better than a trigram, but hardly better than a simple count model that remembers which types it just heard. Nothing here is evidence of meaning.**

| Question | Answer | Main number |
|---|---|---|
| Does a small transformer beat a trigram? (pre-stated) | Yes, by very little | 0.024 bits per whistle [0.010, 0.037] |
| Does Qwen 27B beat that trigram? (pre-stated) | Yes, by a little | 0.062 bits [0.046, 0.079] |
| Does Qwen beat trigram + "recently heard types"? | No clear difference | 0.009 bits better [-0.004, 0.023] |
| Does a GPT beat a trigram on the 114 h? (pre-stated) | Yes, clearly | 0.217 bits [0.177, 0.256] |
| Is that GPT gain about whistle order? | Almost none of it | Scrambling the context costs 0.015 bits [0.010, 0.023] |
| Does pretraining on 114 h help on the labelled recordings? | Yes, but not through order | 0.074 bits [0.053, 0.094]; order-shuffled pretraining helps as much |
| Does the GPT carry over to a year it never saw? | 2023 and 2024 yes; 2021 no | In 2021 it loses to the count model by 0.23 bits |
| Does surprise point to anything interesting? | No | See section E |

![Model size against prediction error](pilots_llm/fig_llm.png)

*Left: real order. Right: the same whistles shuffled within each recording. Small models are one run per size. The two Qwen diamonds on the left are the two letter mappings. Qwen bars are 95% intervals across recordings; they mostly show how recordings differ, so use the paired differences in the text to compare models.*

**How to read the numbers.** "Bits" is how surprised the model is by the next whistle; lower is better. Brackets are 95% intervals from resampling whole recordings (A, B, transfer) or 2-minute time blocks (C). Differences are paired: both models are scored on the same whistles.

## A. Whistle types

- **Data:** 7,048 whistles after joining, 261 recordings, 10 types, 5 folds by recording (3 train, 1 tuning, 1 test).
- **Scored:** 6,787 whistles (all but the first in each recording), of which 2,996 are type switches.

| Model | Bits | Accuracy | Which type, at switches: bits | Accuracy |
|---|---|---|---|---|
| How common each type is | 2.587 | 33.1% | 2.750 | 28.1% |
| Repeat the last one | 2.157 | 55.9% | 2.750 | 28.1% |
| Bigram | 2.035 | 57.2% | 2.602 | 33.3% |
| Renewal (type + times repeated) | 2.010 | 57.5% | 2.607 | 33.3% |
| Recently heard types only | 2.006 | 57.4% | 2.540 | 38.7% |
| **Trigram** | 1.970 | 58.4% | 2.514 | 37.0% |
| **Transformer** (3 seeds) | 1.946 | 58.6% | 2.439 | 41.0% |
| HMM | 1.926 | 58.8% | 2.415 | 41.7% |
| Trigram-style + recently heard | 1.916 | 59.2% | 2.419 | 39.4% |
| LSTM (3 seeds) | 1.899 | 59.5% | 2.385 | 42.8% |
| Transformer + silence lengths | 1.842 | 59.6% | 2.399 | 41.5% |

*"Which type, at switches" removes the previous type and asks which of the others comes next. Without that help, the bigram and larger models are right on only 9-19% of switches, because they expect a repeat. "Trigram-style" means the best order from 2 to 7, chosen on the tuning fold.*

- **The transformer is not the best model.** It is 0.029 bits worse [0.012, 0.048] than the count model with recently heard types. The LSTM is 0.017 better [0.004, 0.030].
- **Useful context is about 3-5 whistles.**
  - Transformer, 64 whistles against 2: 0.025 bits [0.013, 0.037]. Against 3: 0.007 [-0.004, 0.018].
  - LSTM, 64 against 3: 0.023 [0.013, 0.032]. Against 5: 0.005 [0.000, 0.010].
- **Order before the last whistle matters slightly.** Scrambling everything except the last whistle costs the transformer 0.045 bits [0.033, 0.057].
- **Order within a recording matters more.** Shuffling each recording costs 0.31 bits for the transformer, 0.34 for the LSTM and 0.46 for the trigram. This mostly breaks up runs and bouts. A second shuffle gave the same scores to within 0.01 bits.
- **Silence lengths help more than a bigger model:** 0.103 bits [0.083, 0.124]. The silence just before the whistle being predicted is included.
- **Folds split by date** give the same picture: transformer minus trigram -0.034 [-0.053, -0.018].

### Renewal baseline (added on request)
It knows only the current type and how often it has repeated. It beats the bigram by 0.024 bits [0.017, 0.032], so run length explains **about 37%** of the trigram's 0.065-bit gain, not most of it.

| Gain over renewal | Overall | Raw, at switches | Which type, at switches |
|---|---|---|---|
| Trigram | 0.041 [0.029, 0.053] | 0.060 [0.035, 0.086] | 0.093 [0.069, 0.116] |
| Transformer | 0.065 [0.048, 0.081] | 0.087 [0.056, 0.117] | 0.167 [0.134, 0.198] |
| LSTM | 0.111 [0.093, 0.129] | 0.198 [0.164, 0.230] | 0.222 [0.186, 0.256] |
| Count model + recently heard | 0.094 [0.077, 0.112] | 0.171 [0.138, 0.203] | 0.188 [0.156, 0.219] |

What remains is largely knowing which types are active at the moment; the last row gets most of it without a neural net.

### Double-labelled sounds (note 14)
The joining step already merges them. The raw labels have 460 same-type pairs overlapping by more than 300 ms; after joining there are **0**. Different-type overlaps remain (109 before, 106 after) and count as switches.

Some long looping whistles may still count as several repeats: 1,110 of the 3,791 repeats follow within 1 s. Changing the joining rule changes the scores but not the pattern (exploratory):

| Joined if closer than | Whistles | Repeats | Trigram | Trigram + recently heard |
|---|---|---|---|---|
| no joining | 8,354 | 63% | 1.757 | 1.713 |
| 0.25 s (used) | 7,048 | 56% | 1.969 | 1.921 |
| 1 s | 5,915 | 47% | 2.185 | 2.135 |
| 2 s | 5,410 | 43% | 2.287 | 2.227 |

Without joining, every model looks better only because cut-up sounds are easy to predict.

## B. Qwen 27B

Whistle types were shown as random capital letters, with no mention of animals. The prompt held the same three training folds the trigram learned from. We read the probabilities of the 10 letters directly, with no generated text or reasoning.

| Condition (6,787 whistles each) | Bits | Accuracy | Minus trigram | Minus count model + recently heard |
|---|---|---|---|---|
| Training examples, letters 1 | 1.907 [1.833, 1.985] | 59.3% | -0.062 [-0.079, -0.046] | -0.009 [-0.023, +0.004] |
| Training examples, letters 2 | 1.913 [1.836, 1.992] | 59.1% | -0.056 [-0.074, -0.039] | -0.003 [-0.016, +0.010] |
| No examples | 2.391 [2.295, 2.490] | 50.4% | +0.422 [+0.377, +0.470] | +0.475 [+0.434, +0.520] |
| **Shuffled**, with examples | 2.235 [2.152, 2.319] | 48.8% | -0.198 [-0.231, -0.171] | +0.028 [+0.013, +0.043] |
| **Shuffled**, no examples | 2.651 [2.553, 2.748] | 41.5% | +0.218 [+0.163, +0.273] | +0.444 [+0.404, +0.490] |

- **The choice of letters does not matter:** the two mappings differ by 0.006 bits [-0.003, 0.015] and share the same top guess 93% of the time.
- **Much of its edge is not about order.** On shuffled data its lead over the trigram grows to 0.198 bits. That lead comes from tracking which types are present, and the simple count model does that slightly better.
- **The LSTM is as good or better.** Qwen with letters 1 is 0.013 bits worse [0.002, 0.023] than three averaged LSTMs.
- **It adds a little when combined:** averaging it with the count model improves that model by 0.025 bits [0.019, 0.033] (exploratory).
- **Without examples it has to learn the statistics from each recording.** It catches up with the trigram only after about 50 whistles.
- **Reliability:** no request failed for good, so no item is missing or counted as wrong. About 5% of its probability fell outside the 10 letters with examples, 13% without; scores rescale this away, which slightly favours Qwen.

## C. Sound tokens from the 114 hours

**Tokens.** One pitch tracker ran on all 153,625 detections and on the labelled clips. Pieces under 0.25 s apart were joined, giving 138,808 units. Each pitch shape became one of 64 codes, learned from training data only.

**Split.** Year x 2-minute blocks of recording time, 70/10/20. In 2023-24, a training segment was dropped if it overlapped a test or tuning segment on another hydrophone. Test set: 22,232 scored units, 5,916 segments, but only **26 time blocks**.

| Model | Bits | Accuracy |
|---|---|---|
| How common each code is | 5.197 | 14.9% |
| Same, per year and hydrophone | 5.066 | 14.7% |
| Context swapped with another segment, same year and hydrophone | 5.172 | 14.9% |
| Trigram | 4.452 | 22.7% |
| Count model + recently heard | 4.430 | 23.0% |
| GPT, all context scrambled | 4.251 | 24.0% |
| GPT, scrambled except the last unit | 4.239 | 24.3% |
| **GPT, true order** (3 seeds, about 0.8M parameters) | 4.235 | 24.3% |

**Does longer context help? Up to about 6 units.**

| Units of context | 0 | 1 | 2 | 3 | 4 | 6 | 8 | 32 |
|---|---|---|---|---|---|---|---|---|
| Bits | 5.243 | 4.486 | 4.331 | 4.284 | 4.262 | 4.244 | 4.238 | 4.235 |

Segments are short (median 4 units), so long context is barely tested. In the 4,167 units with 8 or more before them, the gain still stops at about 8-12.

**What the GPT has learned**
- **What is around, not in what order.** Scrambling all context costs 0.015 bits. Swapping it for another segment's costs another 0.92.
- **That shapes resemble each other.** With only 2 units of context the GPT (4.331) already beats the trigram (4.452), which treats similar codes as unrelated. The GPT's lead is partly the trigram's weakness.
- **Not just year or hydrophone,** which the swapped-context control rules out. **It may still be the session:** which animals, noise and distance. Sessions are not identified, so one session can be in both train and test.

**Robustness**

| Version | GPT minus trigram | True order minus fully scrambled |
|---|---|---|
| 16 codes | -0.091 [-0.106, -0.065] | -0.019 [-0.033, -0.011] |
| 64 codes (main) | -0.217 [-0.256, -0.177] | -0.015 [-0.023, -0.010] |
| 256 codes | -0.449 [-0.561, -0.378] | -0.009 [-0.021, 0.000] |
| wav2vec2 embedding codes, year/hydrophone directions removed | -0.288 [-0.308, -0.262] | -0.002 [-0.013, +0.005] |

The embedding codes are still contaminated. They carry 0.83 bits about year and hydrophone after correction (1.00 before), against 0.19 for pitch codes. Prefer the pitch codes. ("Corrected" in the cache means standardised within each year x hydrophone group; we used the stricter version with 7 group-separating directions also removed. Rows match the detections exactly.)

**Leave one year out** (5 time blocks each, so intervals are rough)

| Unseen year | Units | GPT | Trigram | Count model + recently heard | GPT minus that |
|---|---|---|---|---|---|
| 2021 | 15,225 | 5.793 | 5.922 | **5.561** | **+0.232 [+0.108, +0.571]** |
| 2023 | 4,762 | 4.122 | 4.281 | 4.262 | -0.140 [-0.199, -0.080] |
| 2024 | 917 | 3.693 | 3.832 | 3.826 | -0.133 [-0.163, -0.112] |

2021 supplies over half the detections and has its own common whistle, the multi-loop upsweep. A GPT that has not seen it does badly. What it learns is partly a given year's repertoire, not general rules.

**Does the unlabelled audio help on the labelled recordings?** 5,266 scored units, 238 recordings. Main version pretrains on 2021-24 only, so it cannot contain the labelled audio.

| Model | Bits |
|---|---|
| How common each code is | 4.673 |
| Pretrained, no fine-tuning | 4.848 |
| Bigram, labelled data only | 4.551 |
| GPT, labelled data only | 4.474 |
| GPT, pretrained then fine-tuned | **4.399** |

- The gain is 0.074 bits [0.053, 0.094], or 0.158 [0.120, 0.193] when recordings are cut at silences over 3.2 s.
- **It is not learned sequence structure.** Pretraining on segments with the order shuffled does equally well (difference 0.002 bits [-0.008, 0.013]). It probably learns which shapes are alike or occur together.

**Gap tokens.** In a model of gap, duration and shape together, the GPT gains only 0.028 bits on gaps over a 4-gram. Detections sit on a 0.4 s grid, and segments were cut at a silence limit (reported as 6 s; gaps inside segments rarely exceed 3.2 s here). **Nothing about gaps here should be read as dolphin behaviour.**

## D. Generated sequences

7,677 generated segments with the same lengths as real held-out ones.

| Statistic | Real held-out | Real training | GPT | 4-gram on mixed tokens |
|---|---|---|---|---|
| Repeat rate | 0.191 | 0.208 | 0.207 | 0.176 |
| Link between neighbours (bits) | 0.78 | 0.89 | 0.96 | 0.55 |
| Link 3 units apart (bits) | 0.63 | 0.81 | 0.80 | 0.11 |
| A-B-A share | 0.094 | 0.098 | 0.094 | 0.042 |
| Classifier telling it from real (AUC, 0.5 = cannot) | - | 0.538 | **0.615** [0.608, 0.624] | 0.738 |

The GPT copies simple statistics well, and much better than the 4-gram, but a classifier can still tell its output from real sequences. **Matching statistics is not evidence of meaning**; a weather generator does the same for rain.

## E. Does surprise line up with anything?

AUC 0.5 means no relation.

| Target | Model surprise | Control | Reading |
|---|---|---|---|
| Type switch, from types | 0.953 | Bigram 0.987 | Trivial: every model expects repeats |
| Type switch, from sound codes | 0.633 [0.617, 0.650] | Pitch distance to the previous whistle 0.676 | No model needed |
| Silence over 10 s, from types | 0.639 | 0.510 [0.486, 0.534] within the same type pair | Gone after control |
| Silence over 10 s, from sound codes | 0.574 | 0.549 [0.533, 0.565] with switches held fixed | Weak leftover |
| Longer gap, 114 h | 0.531 | 0.512 [0.507, 0.516] with gap grid and repeats held fixed | Negligible |
| Burst on an NSW_1 whistle (n = 527) | 0.427 [0.361, 0.496] | 0.467 [0.397, 0.536] with switches held fixed | Gone after control |

**Surprise is not a useful detector of hidden events here.** Bursts were tested only on labelled whistles.

## Limits

- **Types are whistle shapes, not proven callers.** "Which types are active" could mean who is present or who is calling.
- **Five animals, one pool.** The labelled data cover four months.
- **Missing units.** 26% of detections and 22% of joined labelled whistles had no trackable pitch. Nikita is worst: 56% missing.
- **Detections are not whistles.** They are 0.4 s windows joined together, and only the strongest sound is tracked.
- **The LLM is a modified ("abliterated") Qwen at 6-bit precision.** Other models may differ.
- **Small models were tuned; Qwen was not.** One prompt format was tried.

## What was tried

- **A:** 4 transformer and 3 LSTM sizes, 15 HMMs and 9 smoothing settings for each of 6 n-gram orders, all chosen on tuning folds; 3 seeds. 1 real and 2 shuffled datasets, plus date folds.
- **B:** 5 conditions, all reported.
- **C:** 4 GPT sizes chosen on tuning blocks, then 11 runs plus one joint gap, duration and shape model; 2 transfer setups.
- **Added after seeing results:** shuffled pretraining, the size sweep in the figure and the joining check. The renewal baseline was added before any A test result was read.
- **Many comparisons, no multiple-testing correction.** Treat differences near 0.01 bits as unproven even when the interval excludes zero.

**Problems on the way**
- The first rule for removing shared moments dropped over half of some years' training data. It was narrowed to different hydrophones before any C model ran.
- A first run of C was stopped and restarted when memory ran short. No results from it are used.
- The swapped-context control is slightly worse than simply knowing the year and hydrophone, so it understates what conditions alone give (by about 0.1 bits).

## Worth doing next

1. **Use the count model with recently heard types as the baseline**, not the trigram. Any claim of whistle "grammar" should beat it.
2. **Get session IDs and caller identity from the lab.** They are what would separate "who is there" from real sequence rules.
3. **Do not scale up.** An HMM with about 130 parameters scores 1.93 bits and Qwen with 27 billion scores 1.91. Bigger transformers trained here do no better than small ones. More labelled recordings would probably help more than bigger models.
