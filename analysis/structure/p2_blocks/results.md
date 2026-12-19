# Plan #2: Are whistles built from reusable building blocks?

Data: the OpenWhistle labelled set (Nov 2019–Mar 2020), plus the 2021 upsweep loops from the bout browser (95 events, all 2021). Figure: `building_blocks.png`.

## Verdict

**There is no shared "alphabet" from which whistles are composed. There are shared sub-parts beyond chance, but they're mostly generic or within families of whistles that already look alike.**

- **Partial sharing that holds up.** Elements of different dolphins line up in absolute pitch and duration more than chance. This holds at every segmentation threshold and with generic short flats removed.
- **Shared elements sit in different orders.** Within one dolphin, element-sequence overlap is 65% of element overlap; between dolphins it's 45%.
- **No shared alphabet.**
  - Separate dictionaries for each dolphin still describe the data more compactly than one shared dictionary.
  - Transposable shapes (ignoring absolute pitch) are barely shared beyond chance.
  - The element space shows no sign of being discrete: BIC chooses about 20 clusters for both the real data and the null.

## Method

1. **Tracking.** Every labelled whistle was re-tracked at 2.9 ms resolution, using the same peak tracker as before (3–16 kHz band).
   - Whistles were kept only if the tracker caught at least half the labelled duration and the median pitch was at least 4.2 kHz.
   - **3,004 of 6,599 tracked whistles were kept.**
2. **Element rule.**
   - Work in octaves; smooth with a 72 ms Savitzky–Golay filter and take the slope.
   - A **rise** starts when the slope exceeds +θ oct/s and continues while it stays above θ/2. A **fall** is the mirror image. Everything else is **flat**.
   - Pieces shorter than 40 ms are merged into their longer neighbour.
   - θ = 1.0 is the main setting; 0.6 and 1.6 were run as robustness checks.
   - At θ = 1.0 a whistle has a median of 2 elements (Neo has 4).
3. **Element features:** start pitch, end pitch, log duration, curvature (mid-point minus straight line).
4. **Dictionary:** a Gaussian mixture with K chosen by BIC. The sample is balanced at up to 150 whistles per dolphin: **881 signature whistles and 2,448 elements**. Shy has only 34 whistles.
5. **Nulls.** Each dolphin's own repertoire stays intact; only its alignment with the others is broken. 40 replicates each unless stated.
   - **Swap (main):** each dolphin's repertoire is moved to another dolphin's median pitch and duration, so overall band occupancy is unchanged.
   - **Shift:** a random ±0.5 octave pitch shift and ±0.5 log2 duration change per dolphin.
   - **Scale (shape only):** features are pitch change, duration and curvature. Each dolphin's pitch excursion and duration are randomly scaled.

## (a) How many element types are shared?

The dictionary has K = 20 element types. A type counts as "used" by a dolphin if at least 10% of that dolphin's whistles contain it.

| | Real | Swap null (mean ± sd) | p |
|---|---|---|---|
| Types used by ≥ 2 dolphins | 17 | 12.3 ± 1.3 | 0.024 (smallest possible with 40 replicates) |
| Types used by ≥ 3 dolphins | 11 | 7.95 ± 1.2 | 0.024 |

Against the shift null, the ≥ 2 count is 17 vs 13.4 ± 1.8 (p = 0.07).

What is actually shared (`clusters_theta1.0.csv`):

- **Generic:** a short flat of about 50 ms near 8.6 kHz, used by all 7 dolphins (15–44% of their whistles). These are most likely whistle onsets and offsets.
- **Upsweep family (Nana, Yosefa, Shy):**
  - a rise from 7.6 to 10.1 kHz over 344 ms;
  - a flat from 7.9 to 8.6 kHz over 134 ms;
  - a long rise from 4.9 to 13.2 kHz over 521 ms.
- **Downsweep family (Luna, Neo, Dana, Nikita):**
  - a flat from 10.8 to 10.3 kHz (Neo 83%, Luna 49%);
  - a fall from 10.8 to 8.8 kHz (Dana 56%, Luna 38%);
  - a fall from 15.7 to 7.0 kHz (Nikita 67%, Dana 26%).

## (b) Does a shared dictionary describe the repertoire more compactly than chance?

"Saving" is the bits per element saved by one shared dictionary compared with separate per-dolphin dictionaries, using a description length that includes the parameter cost. Negative means per-dolphin dictionaries are cheaper.

| Test | Saving: real vs null | z | Distance to another dolphin's nearest element: real vs null | z |
|---|---|---|---|---|
| Swap null, θ = 1.0 | −0.82 vs −1.32 | +7.4 | 0.20 vs 0.29 | −5.8 |
| Shift null, θ = 1.0 | −0.82 vs −1.31 | +4.8 | 0.20 vs 0.29 | −3.3 |
| Swap, short flats removed | −0.96 vs −1.39 | +5.7 | 0.24 vs 0.32 | −5.1 |
| Swap, θ = 0.6 (20 replicates) | −0.84 vs −1.46 | +6.3 | 0.23 vs 0.36 | −9.2 |
| Swap, θ = 1.6 (20 replicates) | −0.87 vs −1.28 | +4.8 | 0.24 vs 0.29 | −5.2 |
| **Shape only** (scale null) | −0.62 vs −0.74 | +2.0 (p = 0.049) | 0.10 vs 0.11 | −1.6 (n.s.) |

- **Overall profile overlap and mutual information show no effect.** Mutual information between dolphin and element type is 0.75 vs 0.82 bits (z −0.8); mean pairwise overlap is 0.44 vs 0.46.
- **Reading:** the excess sharing is *local* (particular elements line up), not a general mixing of repertoires.

**Recombination** (`recombination_pairs.csv`, `recombination_within.csv`):
- The ratio of element-sequence overlap to element-type overlap is 0.65 (median) for two halves of the same dolphin's whistles, i.e. what identical whole whistles look like.
- Between dolphins it's 0.45 (0.47 for the 9 pairs with element overlap ≥ 0.4).
- The exception is Nana–Yosefa at 0.83, meaning near-identical whole whistles. This fits the classifier's Nana/Yosefa confusions.
- 50% of whistles have a full element sequence that another dolphin also uses. But sequences are short (median 2 elements from a 20-type alphabet), so collisions are expected; this one has no null and is descriptive only.

## (c) Are the 2021 upsweep's loops made of known elements?

- **Sample:** 335 loops from 95 events (2021 only), median 2 elements per loop.
- **Reference:** 5,495 held-out labelled elements that were not used to fit the dictionary.

| Part of the loop | Main rise (longest rise per loop) | Low start (elements before it, ending below 5.8 kHz) |
|---|---|---|
| n | 332 | 401, in 209 of 335 loops |
| Shape | 4.3 → 11.1 kHz, 599 ms | 4.6 → 4.8 kHz, 84 ms; mixed flat / rise / fall |
| Typicality: median percentile vs known elements (50% = typical) | **1%** (68% below the 5th percentile) | 15% (21% below the 5th) |
| Distance to nearest labelled element: median percentile among known-to-known distances | **99%** (70% beyond the 95th) | 86% (30% beyond the 95th) |
| Nearest labelled elements (10-NN votes) | Nana 48%, Yosefa 46% | Neo 32%, Luna 30%, Yosefa 13% |

**Reading:**
- **The low start reuses existing material:** short, low elements near 4.5–5 kHz that occur, rarely, at the ends of known downsweeps.
- **The long rise has no counterpart in the labelled repertoire.** The nearest is the Nana/Yosefa long rise, which starts higher (about 5–7.5 kHz) and is shorter.
- **The flat start is often not a separate element.** Its slope (about 0.6–1 oct/s) is close to θ, so in 126 of 335 loops it merges into the main rise.

## Caveats

- **Tracker coverage:** only 3,004 of 6,599 whistles were tracked well enough. It's a single-peak tracker limited to 3–16 kHz, so harmonics and whistle parts above 16 kHz are lost.
- **Arbitrary choices:** the element rule, the 10% "use" threshold and the Gaussian-mixture partition are all arbitrary. Robustness across θ is shown. The clusters partition a continuum rather than proving discrete units: BIC chooses K ≈ 20 for both real and null data.
- **Dana and Shy aren't really separate callers.** They are whistle types of absent dolphins, produced by pod members (the 2024 preprint says the pod emits its deceased mothers' whistles). Their overlaps with Luna, Nana and others may be copying, not building blocks.
- **What the nulls can't rule out:** shared physical or acoustic preferences (e.g. common pitch values), and bias from the ARTwarp-template labels.
- **Nana–Yosefa:** their high whole-sequence overlap may partly be a labelling mix-up.
- **Tiny types:** non-signature types (NSW) were excluded from the sharing test. NSW_2 had only 1 usable whistle.

## Files

All in `/Users/matt/.claude/jobs/8f945097/tmp/structure/p2_blocks/`, scripts in run order:

- `p2_track.py`: high-resolution contours, saved to `contours_hr.pkl`.
- `p2_segment.py`: element rule, saved to `elements_theta{0.6,1.0,1.6}.parquet`.
- `p2_analyse.py <theta> <n_null> <swap|shift|scale>`: writes `sharing_theta*.json`. Set `NOSHORTFLAT=1` to drop flats under 80 ms.
- `p2_clusters.py`: writes `clusters_theta1.0.csv`, `S_theta1.0.parquet` and `dict_theta1.0.pkl`.
- `p2_recomb.py`: writes `recombination_*.csv`.
- `p2_2021.py`: writes `bout2021_elements.parquet`.
- `p2_figure.py`: draws `building_blocks.png`.
