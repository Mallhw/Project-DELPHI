# Is there structure in dolphin whistles? Seven tests on OpenWhistle (19 Dec 2026)

Each test asks one structural question and compares against a shuffle or null that removes only the thing being tested.

- **Labelled set:** 8,354 whistles in 261 recordings, Nov 2019–Mar 2020.
- **Unlabelled set:** 153,625 detections, 2019–2024.
- **Code and per-test write-ups:** `analysis/structure/p*/`. The scripts were run from the job scratch folder, so their relative paths point there.

## Headline

1. **What we see is mostly "who is calling", with only a thin layer of order.** Knowing which dolphins are active removes about 0.84 of the 0.89 bits of predictable information about the next whistle. True order adds about 0.05–0.13 bits and reaches back only 1–2 whistles.
2. **Dolphins whistle the *same* whistle at the same time far more than chance.** Overlapping whistles share a type 1.75× more often than expected. This is the clearest social signal here, and it looks like whistle matching or copying.
3. **The repertoire on the main hydrophones changes almost completely after 2020.** The known residents' falling whistles nearly vanish, and new rising whistle families dominate. Two independent checks rule out time-reversed or sped-up audio. The cause is unknown and needs the lab's recording metadata.

There is no evidence yet of combinatorial "words", long-range grammar, or whistles that change depending on who called before.

## Results by test

### 1. Grammar: how far back does order matter?

Files: `p1_grammar/`, `order_decay.png`.

- **Who is in the bout explains most of it.** Mutual information between whistles one step apart is 0.99 bits within bouts, and a shuffle that keeps who is in each bout already gives 0.86.
- **What order adds:**

  | Whistles apart | Extra bits from order | Strength |
  |---|---|---|
  | 1 | +0.13 | z = 19 |
  | 2 | +0.07 | z = 6 |
  | 3 and beyond | +0.02–0.07 | about 2 sd |

  The faint residue at 3+ is most likely callers joining and leaving partway through a bout.
- **Most of the order is repetition.** There are 186 more back-to-back repeats than chance (4,056 vs 3,870), and switches to a different type are mostly *rarer* than chance. Dolphins finish a run before handing over.
- **One pair is more common than chance:** Neo → Dana, 104 vs 83 expected (z = +4.3). It is not a fused two-part call: the median gap is 1.5 s, and only 1% are under 0.3 s.
- **Earlier power-law fits (`mi_decay.png`) aren't valid.** Past about 20 whistles apart the estimates are dominated by small samples.

### 2. Building blocks: are whistles made of a shared "alphabet"?

Files: `p2_blocks/`, `building_blocks.png`.

- Contours were cut into rise, flat and fall elements and the elements clustered into 20 types.
- **Sharing is above chance, but there's no alphabet:**
  - Dolphins share more sub-parts than a swap null predicts: 17 vs 12.3 ± 1.3 element types used by at least 2 dolphins (z ≈ +4 to +9 across settings).
  - Each dolphin's own dictionary still describes its whistles more cheaply than a shared one.
  - Elements don't fall into discrete units.
  - Shared parts sit in different orders across dolphins. The one exception is Nana and Yosefa, whose whole whistles are near-identical.
- **What is shared** is mostly generic onsets, plus shapes within the "upsweep family" (Nana, Yosefa, Shy) and the "downsweep family" (Luna, Neo, Dana, Nikita).
- **The 2021 upsweep's main rise is unlike any known element.** Its distance to the nearest known element is at the 99th percentile.

### 3. Does a whistle change depending on what came before?

Files: `p3_context/`. All tests permute within recordings.

- **Sub-type choice shifts a little between repeating and switching.** Each dolphin's whistle has variant sub-types. After noise control (permuting within recording × noise tercile), the effect holds for Luna (p = 0.007) and Neo (p = 0.025); combined across all six types, p = 0.003. Effect sizes are modest: Luna's sub-type 40 makes up 60% of her repeats vs 50% of her switches.
- **Contour shape does not differ** between repeats and switches within recordings (p = 0.16–0.47). The earlier pilot (p < 0.01) didn't control for recording.
- **Shape does not depend on *which* dolphin called before** (p = 0.13–0.34). So there's no evidence of "modifier" or addressing structure at this resolution.

### 4. Who answers whom, and copying

Files: `p4_network/`.

- **Overlaps are real simultaneous calling.** 1,052 whistles (13%) start before an earlier one ends. The overlaps are long (median 368 ms; 80% over 100 ms), so they aren't boundary errors.
- **Same-type overlaps far exceed chance:**

  | Overlap length | Same type, observed | Expected |
  |---|---|---|
  | Over 300 ms | 459 | 263 ± 19 |
  | Over 100 ms | 667 | 392 ± 23 |

  Luna's and Neo's whistles account for most of them.
- **What that means:** two animals producing the same signature whistle at once. This matches known whistle matching or copying. The alternative is one animal producing two overlapping whistles, which can't be ruled out without knowing who is calling.
- **Copies are as close to the original as self-repeats:** contour difference 0.90 vs 0.94 kHz.
- **Response times:** only Luna → Yosefa is faster than expected (0.75 vs 1.55 s, p = 0.012), and Nana → Neo is slower. Given how many pairs were tested, these could be chance.

### 5. Prediction model: how much does context tell you?

Files: `p5_predict/`, `predictability.png`. Cross-validated by recording.

- **At the type level** (n-grams and GRU):

  | Bits per whistle | |
  |---|---|
  | No context | 2.53 |
  | Best model (real order) | 1.64 |
  | Same model, within-bout shuffle | 1.69 |
  | Same model, within-recording shuffle | 2.10 |

- **Where the 0.89-bit saving comes from:** recording composition 0.43, bout composition 0.41, true order **0.045**. Real order beat the shuffle in all 5 folds.
- **With sub-types,** true order is worth 0.084 bits.
- **Gains are mostly repeats.** After a caller change, the previous whistle barely helps.
- **Timing gap:** adds another 0.06–0.08 bits.
- **Longer context than one step** helps no more than it does on shuffled data.

### 6. Repertoire across 2019–2024

Files: `p6_years/`, `type_share_by_year.png`, `unknown_gallery.png`.

- **Method:** 18,603 sampled detections and 14,572 clean pitch contours, clustered together with the labelled contours. Unlabelled 2019–20 audio reproduces the labelled mix, which is the calibration check.
- **Turnover:** Luna, Neo, Nikita, Dana and non-signature type 1 make up about 50% of 2019–20 whistles. On 2021 ch0, 2023 ch0/ch1 and 2024 ch1 they make up under 6%.
- **Direction:**

  | | Falling | Rising |
  |---|---|---|
  | 2019–20 | 55% | 27% |
  | 2021 ch0 | 5% | 87% |

- **The two small deployments look like 2019–20:** 2023 ch2 (n = 136) and 2024 ch0 (n = 245). So which recording site, time or animals are near the hydrophone matters as much as the year.
- **Not time reversal:**
  - Shrimp clicks keep a sharp onset and slow tail in every year: median log(decay/rise) +0.22 to +0.59.
  - Time-reversed 2021+ contours don't reproduce the 2019–20 mix either.
  - Earlier speed tests rule out sample-rate changes.
- **New whistle families:**
  - The 2021 multi-loop upsweep: about 36–40% of 2021 contours.
  - **Family A+B:** a slow upsweep starting around 7.7 kHz and reaching 10.5–13 kHz in 0.7–0.9 s.

    | | Labelled | 2019 | 2020 | 2021 | 2023 ch0 | 2023 ch1 | 2024 ch1 |
    |---|---|---|---|---|---|---|---|
    | Per 1000 contours | 13 | 17 | 25 | 84 | 236 | 363 | 377 |

    It's close to Nana and Yosefa but starts 1.3–1.6 kHz higher.
  - Two candidates are probably equipment: a wobbling 10 kHz tone (2023 ch0) and an 8.8 kHz hum (ch1).
- **Absent dolphin:** Dana's whistle (a dolphin not in the pod) appears in 2019–20 at about the labelled rate, then drops below the false-positive floor.
- **Drift:** can't be separated from replacement with contours alone.

### 7. Context and meaning

None of the above can reach *meaning*, because OpenWhistle has no behaviour data. The draft email to the Sumbre lab (Outlook, unsent) asks for four things: pod history 2020–21, recording or session IDs, whether anything was played into the water, and any behaviour or video context.

## What would move this forward

1. **Recording IDs and timestamps for 2021–24.** These would show whether the turnover reflects certain sessions or locations, and would make the signature-whistle (SIGID) test possible.
2. **Caller identity.** Video or localisation would separate copying from self-overlap, and show who is answering whom.
3. **Behaviour labels.** Needed to test whether sub-type shifts (test 3) or matching (test 4) go with particular situations.
4. **Within-whistle detail.** Order between whistles carries little information, so remaining structure, if any, is more likely in contour variation, loops and timing. That calls for a finer contour model than the 30-point summaries used here.

### Addendum: who copies whom? (`p4_network/leader_follower.py`)

If overlaps were "call Bob, Bob answers", the first whistle (the copy) should be less typical than the second (Bob's own).

- **Not seen.** The leader is the less typical whistle in 47% of 519 overlapping pairs (p = 0.91). The baseline for non-overlapping repeats is 49%.
- **The exception is Nana (n = 30).** Her leader is *more* typical in 83% of pairs, which would fit "Nana calls, someone copies her back". The sample is small and the result isn't corrected for multiple tests.
- **Why the test is inconclusive:**
  - Overlap degrades contour tracking: overlapping whistles score less typical overall, 1.5 vs 1.2.
  - Close associates may copy accurately.
- **What would settle it:** caller identity, from video or localisation.

### Addendum 2: cleaner leader/follower test (`p4_network/leader_follower_clean.py`)

Each whistle is scored only on its *unoverlapped* part: the leader before the follower starts, the follower after the leader ends. The baseline scores non-overlapping repeats on exactly the same start and end stretches. A reversed control (leader end vs follower start) gives 58%, which confirms that whistle endings vary more than starts, so the matched baseline is needed.

| | Leader off-typical | Follower off-typical | Leader is the less typical one |
|---|---|---|---|
| Overlapping same-type pairs (n = 303) | 0.79 kHz | **1.62 kHz** | 38% |
| Matched baseline, ordinary repeats (n = 1,488) | 0.70 kHz | 0.99 kHz | 43% |

- **Overall,** overlapping pairs differ from the baseline at p = 0.002 (Mann–Whitney). The second whistle is 0.63 kHz further from typical than in ordinary repeats; the first whistle is about normal.
- **Neo drives it** (n = 102, p < 0.0001): the second whistle is +0.75 kHz off and the first is normal. **Luna shows nothing** beyond the baseline (p = 0.36).
- **Reading:** the "call with a copy, then the owner answers" prediction is not supported. The pattern fits **"owner whistles first, someone else copies it with modifications"**, as King et al. (2013, Proc. R. Soc. B) report for mothers and calves and for allied males.
- **Caveats:**
  - The tracker can be pulled by the leader's tail in the follower's clip.
  - The second whistle could be Neo's own variant rather than another animal's copy.
  - Caller identity is unknown.

### Addendum 3: one caller or two? Loudness test fails its control (`p4_network/two_callers.py`)

Idea: two dolphins at different distances should differ more in received level than one dolphin repeating itself.

- **Results (median level difference):**

  | Pair type | Level difference |
  |---|---|
  | Quick self-repeats (one dolphin) | 3.3 dB |
  | Overlapping *different*-type pairs (two dolphins) | 2.3 dB |
  | Overlapping *same*-type pairs | 2.1 dB |

- **The test is uninformative.** The two-dolphin control shows a *smaller* difference than the one-dolphin control. That's likely because the dataset's SNR is measured against the background noise in each whistle's own window, which overlapping whistles share, and because whistle loudness varies a lot within one animal.
- **Next step:** caller identity needs localisation (simultaneous multi-hydrophone recording) or video.

## Triangulation: some 2023–24 channels were recorded simultaneously (`analysis/structure/triang/`)

The pretraining metadata gives `start_time` and `end_time` within each recording, but no recording ID.

- **Finding simultaneous pairs.** 437 cross-channel pairs in 2023–24 share an identical window. GCC-PHAT on the 96 kHz audio, with edges tapered and |lag| < 0.2 ms excluded, flags pairs where the two halves agree on the delay to within 2 ms: 11.7%, against 0.7% for cross-channel controls that can't be simultaneous.
  - **46 confirmed simultaneous windows (7.7 min):** 41 in 2023 (ch0 + ch1), 5 in 2024.
  - **Hydrophone spacing.** Background delays pile up at ±15–17.5 ms, so the hydrophones are about 26 m apart. With two hydrophones this gives a **direction**, not a 2D position.
  - The earlier assumption that "channels don't overlap" was wrong for these windows.
- **Locating each whistle.**
  - A multi-peak tracker plus a pitch-masked, PHAT-weighted cross-spectrum gives each whistle its own delay. A 1 s misaligned null sets the quality cut.
  - **614 whistles located.** 99% have |delay| ≤ 18 ms, the physical limit. The two halves of each whistle agree to a median 0.48 ms.
  - **One-dolphin reference** (loops of one whistle under 0.25 s apart): median delay difference 0.27 ms, 95th percentile 2.55 ms.
- **Results.**
  - **Same-shape whistles 0.25–3 s apart (n = 576):**
    - Never a big direction jump: 0% over 8 ms.
    - Moderate shifts grow with the gap (6% → 8% → 19%), as expected from one dolphin swimming.
    - If even 10% were copies by an animal elsewhere, about 4–5 big jumps would be expected; 0 were seen (p ≈ 0.01).
  - **Different-shape whistles (n = 2,602):** 7–8% over 8 ms and 21–27% over 2.55 ms. Different whistle shapes come from different places, which is independent physical support for "one whistle shape = one individual".
  - **Overlapping whistles:** 17% of time-overlapping pairs come from different places, a lower bound since harmonics count as the same place. So two or more dolphins often whistle at once.
  - **Same-shape overlaps:** only 26, and 1 from a different place. Too few to test copying, and some may be the same whistle tracked twice.
- **Limits.**
  - Only 7.7 minutes, all 2023–24, so a different repertoire from the labelled 2019–20 set. The 2019–20 copying candidates (mono) can't be located.
  - Two dolphins at the same bearing can't be separated.
  - Only identical-window pairs were tested. About 257k overlapping-but-offset pairs remain, which would need a faster fingerprint search.
