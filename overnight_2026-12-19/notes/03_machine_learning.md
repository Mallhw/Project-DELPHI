# Machine learning and signal processing for unlabelled animal audio: what could advance OpenWhistle

State: 19 December 2026. Reading level is marked on each source:
**[FT]** = full text obtained and the relevant sections read (not necessarily every page); **[ABS]** = abstract only; **[CARD]** = model card, README or repo metadata; **[SEC]** = search-engine summary or a citation inside another paper; **[OWN]** = small check I ran on the public data (not peer reviewed).

## Which methods could produce a real advance? (overall judgement)

### Takeaway
The best opening is not a bigger encoder. It is **caller separation from the two-hydrophone clips**. A closely matched method was posted in Nov 2026 and demonstrated at the same dolphin reef, and a check I ran shows that the public OpenWhistle 2023-24 files contain sample-synchronous channel pairs with usable time delays. Generative and foundation models are mostly hypothesis generators; domain confounding is the main way they go wrong here.

### Cited Findings
- **New, directly relevant.** Chen & Diamant (28 Nov 2026) cluster whistles by *source* from time difference of arrival (TDOA) plus slant delay (direct path to first reflection), not from whistle shape. It needs no signature catalogue and at least two hydrophones. Their real-data example is from the Eilat Dolphin Reef: two synchronous hydrophones 5 m apart at 50 m depth, three dolphins present. It found three clusters, but they were "not fully separable", there was no ground truth, and accuracy could not be measured. [FT] — [arXiv 2611.38815](https://arxiv.org/abs/2611.38815)
- The OpenWhistle recorders were three B&K 8104 hydrophones feeding one National Instruments PCI-4474 card at 96 kHz. One card for all channels is consistent with synchronous sampling. [FT] — [OpenWhistle, App. A.1](https://arxiv.org/abs/2609.34839)
- The public pretraining set has 2023 ch0 4,446, ch1 5,992 and ch2 502 clips, and 2024 ch0 127 and ch1 1,879 clips. 2019-2021 are channel 0 only. [CARD] — [dataset card](https://huggingface.co/datasets/dolphinteam/OpenWhistle-Pretraining)

**Own feasibility check [OWN] (scripts, temporary: `/tmp/ow03/cnt.py`, `tdoa_get.py`, `tdoa.py`, `tdoa2.py`), on the [public dataset](https://huggingface.co/datasets/dolphinteam/OpenWhistle-Pretraining):**
- Start and end times sit on a 0.4 s grid. In 2023-24 there are 395 ch0/ch1 clip pairs with identical non-zero start and end times, against 245 (SD 17) when one channel is shifted in time. So about 150 exact pairs are real, and which ones they are must be confirmed acoustically.
- Total ch0/ch1 overlap above chance is about 2.8 h (shift SD 1.4 h). This is a rough estimate; the clips carry no recording ID.
- I downloaded 21 of the longest exact-match pairs and cross-correlated 5-20 kHz audio in 0.4 s windows, searching delays of +/-100 ms. The threshold was the 99th percentile of deliberately mismatched pairs. 18 of 21 pairs exceeded it in at least 6% of windows, 13 of 21 in at least 25%, and the best in 86%.
- About 97% of the accepted delays fell within roughly +/-20 ms although +/-100 ms was searched. That is what a fixed physical baseline gives. 20 ms of travel is about 30 m, so the OpenWhistle baseline appears to be **about 30 m, not the 5 m** of the Chen & Diamant set-up.
- Within a clip the delays drift smoothly in some cases and jump in others (e.g. about +1 ms and +5 to +14 ms alternating within seconds), as expected if sound comes from more than one place.
- **Not shown:** that the jumps are different dolphins. Competing explanations are reflections, cross-correlation side peaks (whistles are narrowband), clicks or noise dominating a window, and electrical crosstalk (some windows sit at exactly 0.0 ms). One clip held a constant -16.6 ms throughout, which suggests a fixed source.

### Inferences
Ranking by (chance of a real finding) x (feasible on one Mac) x (novelty):

| Rank | Method | What it could establish | Why it might fail |
|---|---|---|---|
| 1 | TDOA caller separation on the paired 2023-24 clips | Whether consecutive whistles come from different places: the first test in this dataset of exchange versus one animal repeating, of NSW_1's burst-whistle coupling, and of Nana/Yosefa-type alternation | Only ~3 h of pairs; no ground truth; hydrophone positions unpublished; gives "different place", not "which dolphin" |
| 2 | Trained, hand-validated click/burst detector over all 114 h | A census of pulsed sounds, the neglected half of the repertoire | Corpus was selected for whistles, so rates are conditional; needs several hundred hand labels |
| 3 | SNR-gated contour tracing, then clustering that must replicate across year and channel | New or drifting whistle types that are not recorder artefacts | Contours fragment at low SNR; year and channel are partly inseparable |
| 4 | Next-event model with prediction error, scored on held-out time blocks | Which contexts are predictable, over trigram | User already found small order effects; overlap and cut whistles inflate "structure" |
| 5 | fiwGAN/CDEV, VAE or SAE on whistles or bursts | Candidate dimensions to measure by hand | Finds recorder or clip-length factors; needs explicit follow-up measurement |
| 6 | Retraining a larger encoder | Better benchmark score | Not a biological discovery; heavy compute |

- Rank 1 can be strengthened without new data: relative delay *within* a clip is enough to ask "same place or not?". Pre-register a gate such as "two whistles under 1 s apart whose delays differ by more than any plausible swim speed allows are different callers".
- With a ~30 m baseline, 1 ms of delay change means about 1.5 m of path difference. A dolphin at 5 m/s could change the path difference by at most ~10 m/s, or ~6.7 ms per second. A jump of more than ~7 ms in 1 s therefore implies two sources, if it is not a reflection.
- A caller-separated subset could also supply **pseudo-labels**: train or test a mono caller-cue classifier on whistles of the same type from different positions. That is the only route I found to testing mono voice cues in this dataset. Position itself (multipath, level) would be the confound.

### Gaps
- OpenWhistle hydrophone coordinates were not found in the paper or card. Ask the authors; this is the most valuable single question.
- Chen & Diamant say "we share our code", but I found no URL in the PDF.
- Whether ch0 and ch1 sit in the same places in 2023 and 2024 is unknown.

## Self-supervised and foundation models: what is released, and at what sample rate?

### Takeaway
Many strong encoders are downloadable. Most general ones hear only to 8 kHz (16 kHz audio) or 16 kHz (32 kHz audio), so they cut off dolphin whistles. Use the dolphin wav2vec2 (44.1 kHz) as default and add one multi-band or generalist encoder as a check. DolphinGemma is still not out.

### Cited Findings

| Model | Released? | Input rate (top frequency) | Licence / size | Evidence and notes |
|---|---|---|---|---|
| OpenWhistle wav2vec2 | Yes, weights | 44.1 kHz (22 kHz) | CC BY 4.0, 95M params | 62.0 macro-F1 classification, 79.6 mAP detection with linear probe. [CARD](https://huggingface.co/dolphinteam/OpenWhistle-Wav2Vec2.0), [FT](https://arxiv.org/abs/2609.34839) |
| AVES-bio continued on OpenWhistle | Yes | **Expects 16 kHz**; trained with 3-band shifting to cover 22 kHz | No licence listed, 94M | Best linear probe on classification, 64.7. Feeding raw 44.1 kHz audio is wrong. [CARD](https://huggingface.co/dolphinteam/AVES-bio-OpenWhistle-100pct-44kHz), [FT](https://arxiv.org/abs/2609.34839) |
| AVES trained from scratch on OpenWhistle | Yes | 44.1 kHz | MIT | 61.0 / 76.2 linear probe; **best of all after full fine-tuning**. [CARD](https://huggingface.co/dolphinteam/AVES-OpenWhistle-Stage-2-320-100pct), [FT](https://arxiv.org/abs/2609.34839) |
| Dolph2Vec | Code yes; a model repo with weights but no card exists | 44.1 kHz | No licence found | 82.0% accuracy on 6 balanced classes. Same site and overlapping data, so **not independent evidence**. [FT](https://arxiv.org/abs/2606.12503), [code](https://github.com/chiarasemenzin/Dolph2Vec), [weights](https://huggingface.co/dolphinteam/model-dolph2vec_type-base_data-DolphinChat_version-v0) |
| AVEX family (sl-BEATs, sl-EAT, EfficientNet) | Yes, `pip install avex` | 16 kHz (8 kHz) | CC BY-NC-SA | Best overall recipe across 26 datasets: self-supervised, then supervised post-training. [FT](https://arxiv.org/abs/2508.11845), [CARD](https://huggingface.co/EarthSpeciesProject/esp-aves2-sl-beats-all) |
| Perch 2.0 | Yes, Kaggle | 32 kHz (16 kHz); 60 Hz-16 kHz mel | 12M-param backbone; 101.8M total | Trained with almost no marine mammals, yet generally best on few-shot marine tasks. [FT](https://arxiv.org/abs/2508.04665), [FT](https://arxiv.org/abs/2512.03219), [Kaggle](https://www.kaggle.com/models/google/bird-vocalization-classifier) |
| MetaPerch | Paper says released in the Perch repo; not verified | Not checked | - | Adds location/time as training targets. For us this would *teach* the confound. [FT](https://arxiv.org/abs/2607.14072) |
| Bird-MAE | Yes | Not stated on card section read | No licence tag; card warns of possible errors | Birds only. [ABS](https://arxiv.org/abs/2504.12880), [CARD](https://huggingface.co/DBD-research-group/Bird-MAE-Base) |
| NatureLM-audio | Yes; needs gated Llama 3.1 8B access; macOS install route documented | Not confirmed (its BEATs encoder is released in the 16 kHz AVEX family) | CC BY-NC-SA | Text prompts about sound. Useful for screening, not for dolphin structure. [ABS](https://arxiv.org/abs/2411.07186), [README](https://github.com/earthspecies/NatureLM-audio) |
| animal2vec | Code yes | Not checked | MIT | Built for rare events in raw audio. [ABS](https://arxiv.org/abs/2406.01253), [code](https://github.com/livingingroups/animal2vec) |
| DolphinGemma | **No** | Not stated | ~400M params announced | Google's page still reads "currently in development. On release, it will be openly available." No weights found on Hugging Face under Google. Trained on Atlantic spotted dolphins. [page](https://deepmind.google/models/gemma/dolphingemma/), [blog, SEC](https://blog.google/technology/ai/dolphingemma/) |

- Discarding >8 kHz can be repaired by shifting upper bands down and fusing embeddings; this beat baseband-only input on two of three datasets. [ABS] — [Beyond the Baseband](https://arxiv.org/abs/2604.27936)
- More data still helps on OpenWhistle: 20.6, 55.0 and 62.0 macro-F1 with 10%, 50% and 100% of the corpus. [FT] — [OpenWhistle App. D](https://arxiv.org/abs/2609.34839)
- Animal pretraining is not magic. Across 15 frozen encoders, speech models were significantly better in 3 of 7 tasks and no different in 4. Useful layers differ by model: waveform models peak early. This fits the user's layer-4 result. [FT] — [arXiv 2610.07107](https://arxiv.org/abs/2610.07107)
- Four frozen foundation models on underwater whale detection: test SNR mattered more than model choice (0.139 vs 0.062 AP spread), and scores stayed low. [FT] — [arXiv 2610.33068](https://arxiv.org/abs/2610.33068)
- Benchmarks: BEANS-Zero exists for audio-language models; **BEANS-Next** (Oct 2026) finds existing models weak beyond the task types that earlier benchmarks emphasised. [ABS] — [arXiv 2610.10663](https://arxiv.org/abs/2610.10663)
- Compute for pretraining: OpenWhistle's 10% model took 28.75 V100 GPU-hours for 40,000 updates ([card](https://huggingface.co/dolphinteam/OpenWhistle-Wav2Vec2.0-10pct)); the full model used 16 V100s and 400,000 updates ([card](https://huggingface.co/dolphinteam/OpenWhistle-Wav2Vec2.0)); Dolph2Vec used 32 A100s ([paper](https://arxiv.org/abs/2606.12503)).

### Inferences
- Full pretraining would be roughly 290 V100 GPU-hours (10x the 10% run). That is out of reach as a routine laptop job. Frozen embeddings, probes, small adapters and small CNN/VAE models are in reach: the user has already run the 95M model over the labelled set.
- Disagreement between a 44.1 kHz dolphin model and a multi-band generalist is a useful warning sign: structure seen by only one is more likely an artefact.

### Gaps
- No encoder found that was trained at the full 96 kHz (48 kHz bandwidth), so clicks and bursts above 22 kHz are unmodelled.
- I did not benchmark speed on the M5 Pro.

## Removing recording or domain effects: what works?

### Takeaway
No method reliably removes it. Best evidence supports evaluating across held-out domains, swapping backgrounds, and simple distribution matching on frozen features. But when year and channel are tied to behaviour, no algorithm can tell biology from equipment; only overlap (the same moment on two hydrophones) can.

### Cited Findings
- Stowell et al. showed that individual-ID classifiers can exploit recording conditions, and gave model-agnostic data manipulations (mixing in backgrounds, testing on background alone) that expose and reduce this. [ABS] — [J. R. Soc. Interface 2019](https://doi.org/10.1098/rsif.2018.0940)
- The problem persists in modern encoders. With training and test backgrounds deliberately different, a BEATs probe reached only 0.185 (chiffchaff), 0.290 (little owl) and 0.061 (pipit) accuracy, versus 0.963 on macaques without that control. [FT] — [AVEX Table 9](https://arxiv.org/abs/2508.11845)
- Clearest ablation found (mosquitoes, 271,000 recordings, held-out sites): frozen Perch features plus a light probe raised balanced accuracy from 0.175 to 0.305, against 0.881 in seen conditions. Only the **MMD** term (matching feature distributions across domains) mattered; removing it cost 0.092. CORAL, supervised contrastive and a lightly weighted domain-classifier term did nothing. Rebalancing by domain *hurt* strong encoders. One corpus only. [FT] — [arXiv 2610.09737](https://arxiv.org/abs/2610.09737)
- ProtoCLR pulls same-class examples from different domains together and improved few-shot bird classification over the standard contrastive loss. It needs class labels. Code released. [ABS] — [arXiv 2409.08589](https://arxiv.org/abs/2409.08589), [code](https://github.com/ilyassmoummad/ProtoCLR)
- A Forum Acusticum 2026 bird-call paper (Frean & Marsland) reportedly compared spectrogram normalisation, noise augmentation and adversarial training, with adaptive background subtraction best and an 18-32% performance loss remaining. [SEC; I could not open the original, so treat as a lead only] — [conference PDF link](https://dael.euracoustics.org/confs/fa2026/data/articles/000241.pdf)
- Sperm whale codas, date-separated folds and year holdouts "expose generalization limits" of learned encoders; simple click timing alone remained best for coda type (0.987). [ABS + parts] — [DCCE, arXiv 2610.29101](https://arxiv.org/abs/2610.29101)
- In a four-species comparison, encoder-derived "structure" profiles correlated 0.874 with nuisance-only measures (duration, level, channel). A direct warning about embedding-based structure claims. [FT] — [arXiv 2609.16612](https://arxiv.org/abs/2609.16612)
- Denoising may remove the signal of interest: one caller-ID study rejected a bioacoustic denoiser because it seemed to suppress identity-relevant bands. [FT] — [arXiv 2610.07107](https://arxiv.org/abs/2610.07107)
- CallCleaner (Nov 2026, 19M parameters, ~90x real time on a laptop CPU; authors say code and weights are released) leaves 11 dB less noise around calls than the Biodenoising model. [ABS] — [arXiv 2611.11491](https://arxiv.org/abs/2611.11491)

### Inferences
- **Use the paired clips as a ruler.** The same whistle on ch0 and ch1 differs only in hydrophone and path. Distance between paired embeddings measures the channel effect directly, and any feature that differs between pairs cannot support a biological claim. This also gives natural positive pairs for contrastive training, with no labels.
- Recommended order: (1) split every result by year x channel; (2) contour features as primary, embeddings as secondary; (3) subtract per-clip background; (4) MMD or a small projection trained on paired clips; (5) gradient-reversal adversarial training last, because it can erase real year-to-year change.
- Year effects cannot be fixed by pairs: 2019-2021 are channel 0 only, so ch0 in 2021 versus 2023 is the only same-channel comparison, and equipment may still have moved.

### Gaps
- No study found that removes domain effects from dolphin whistle embeddings specifically.

## Finding new categories, detecting clicks and bursts, tracing whistles and separating overlaps

### Takeaway
Detection and tracing tools are mature enough to use; unsupervised "new call type" discovery is not, and needs stability tests plus human checking. For pulses, a tiny waveform network trained with the right negatives is the best recent template.

### Cited Findings

**Catalogue**

| Tool | Job | Code status (Dec 2026) | Evidence on animal sound | Laptop? | Main failure |
|---|---|---|---|---|---|
| SAM-whistle | Whistle contours | [GitHub](https://github.com/xixinzhang/sam_whistle) | F1 0.897; covers 89% of each contour; tested on dolphins. [ABS + code section](https://doi.org/10.1038/s41598-025-21642-x) | Likely for inference | Trained on DCLDE 2011 only |
| Silbido profundo | Whistle contours | [GitHub](https://github.com/MarineBioAcousticsRC/silbido), MATLAB, no licence tag | Precision >96%, recall ~80%. [ABS](https://doi.org/10.1121/10.0016631) | Yes, MATLAB | Faint whistles missed |
| CREPE (torchcrepe) | Pitch tracking | [MIT](https://github.com/maxrmorrison/torchcrepe) | Smoothest contours at SNR >20 dB (the study used its own CREPE-tt variant). [ABS](https://doi.org/10.1111/mms.70263) | Yes | Poor at low SNR |
| TokEye | Generic time-frequency tracks | [MIT](https://github.com/PlasmaControl/tokeye), weights | Trained on fusion plasma; finds 78% of dolphin whistles with no retraining. [FT](https://arxiv.org/abs/2602.20317) | Likely | Not whistle-specific |
| TRIDENT | Clicks, buzzes, bursts | No code URL found | **5,362 parameters**; beat ~24M-parameter SurfPerch models at 1% false alarms; energy detector AUC 0.30, entropy detector 0.56. [FT](https://arxiv.org/abs/2610.35641) | Trivial | Positives came from a rule-based picker, so unusual sounds may be missed |
| PAMGuard | Clicks, whistles, localisation, deep-learning module | [GPL-3, active](https://github.com/PAMGuard/PAMGuard) | Standard field tool; includes [delphinID](https://www.pamguard.org/deep_learning_models/deep_learning_models/delphinID_NEAtlantic.html) species classifiers. [SEC] | Yes | Fewer usable contours than manual/semi-automatic tools. [ABS](https://doi.org/10.1111/2041-210x.70065) |
| DeepSqueak v3 | Detection, contour clustering | [BSD-3, active](https://github.com/DrCoffey/DeepSqueak), MATLAB | Similar category counts to ARTwarp on four dolphin species, but faster. [ABS](https://doi.org/10.1111/2041-210x.70065) | Yes | Category count depends on settings |
| DAS | Trainable segmenter | [Apache-2, active](https://github.com/janclemenslab/das) | Insects, birds, mammals; works on raw audio. [ABS](https://doi.org/10.7554/eLife.68837) | Yes | Needs labels |
| TweetyNet / vak | Frame labelling | [BSD-3](https://github.com/vocalpy/vak) | Songbirds. [ABS](https://doi.org/10.7554/eLife.63853) | Yes | Assumes mostly one singer |
| TweetyBERT | Unsupervised song parsing | Not checked | Recovers canary syllables without labels. [ABS](https://doi.org/10.1016/j.patter.2025.101491) | Small model | Canary song is clean and repetitive |
| Voxaboxen | Overlapping event detection | [AGPL-3](https://github.com/earthspecies/voxaboxen) | [paper, title only read](https://arxiv.org/abs/2503.02389) | Probably | Needs labels |
| Perch-Hoplite | Search plus active learning over embeddings | [Apache-2, active](https://github.com/google-research/perch-hoplite) | Used for marine few-shot tests. [FT](https://arxiv.org/abs/2512.03219) | Yes | Only as good as the embedding |
| BioCPPNet | Overlap separation, mono | [GitHub](https://github.com/earthspecies/cocktail-party-problem), no licence tag | Tested on bottlenose dolphins, macaques and bats with 2-3 callers. [ABS](https://doi.org/10.1038/s41598-021-02790-2) | Probably | Trained on artificial mixtures |
| MixIT | Unsupervised separation | [Archived, Apache-2](https://github.com/google-research/sound-separation) | Helps bird classification. [ABS](https://arxiv.org/abs/2110.03209) | Heavy to retrain | No dolphin test found |

- **Contours and identity.** On whistles from known dolphins with SNR >20 dB, SAM-whistle, Silbido and CREPE-tt each covered ~80% of the contour. But *every* automatic method reduced separation between individuals and lowered ID accuracy. The authors call for explicit SNR cut-offs. [ABS] — [Mind the Gap, 2026](https://doi.org/10.1111/mms.70263). For scale, OpenWhistle's median SNR is 9.9 dB in the pretraining set and 13.3 dB in the labelled set. [FT] — [OpenWhistle](https://arxiv.org/abs/2609.34839)
- **Burst-pulse training data now exist.** Oltremare Marine Park released annotated bottlenose sounds: 3,111 whistles and 1,277 pulsed sounds (click trains, bursts, feeding buzzes). [ABS; release status SEC] — [PLOS ONE 2025](https://doi.org/10.1371/journal.pone.0336419)
- A CNN separated whistles, clicks, bursts and buzzes with 87.8% mean F1. [SEC] — [Sensors 2025](https://www.mdpi.com/1424-8220/25/8/2499)
- For wild bottlenose dolphins, repetition rate is the feature that best separates pulsed-sound types; 93.5% of 930 signals matched their by-ear class. [ABS] — [PLOS ONE 2016](https://doi.org/10.1371/journal.pone.0157781)
- Another delphinid makes stereotyped, repeated *series* of burst pulses (eight distinct series), which are proposed to act like stereotyped whistles. A precedent for what to look for. [ABS] — [northern right whale dolphin, 2007](https://doi.org/10.1121/1.2404919)
- **Few-shot detection is unreliable off the shelf.** DCASE 2024: best 65.2% F on the evaluation set, prototypical baseline 41.6%; several entries scored above 50% on validation and below 10% on evaluation. [official table] — [DCASE 2024 results](https://dcase.community/challenge2024/task-few-shot-bioacoustic-event-detection-results)
- **Clustering limits.** With the true number of types given, AVEX encoders still scored only ~0.27-0.41 NMI on killer whale calls in the rows read. [FT] — [AVEX Table 9](https://arxiv.org/abs/2508.11845). Dolph2Vec clusters agreed with the six whistle types at only ARI 0.36, NMI 0.42. [FT] — [Dolph2Vec](https://arxiv.org/abs/2606.12503)
- A 2025 comparison of 15 bioacoustic feature extractors uses clustering and nearest neighbours to test behaviour on classes outside training; useful as an evaluation template. [ABS] — [arXiv 2504.06710](https://arxiv.org/abs/2504.06710)
- General category discovery (finding new classes beside known ones) has modality-agnostic versions such as OmniGCD, but I found no animal-sound application. [ABS] — [arXiv 2604.14762](https://arxiv.org/abs/2604.14762)

### Inferences
- **Burst detector recipe on this Mac:** start from the user's 9,900 unvalidated candidates; hand-label a few hundred positives and hard negatives across all years and channels; mix at controlled SNR; train a very small waveform CNN; report precision by year x channel. Do not require smooth gaps, so rhythmic, coda-like patterns survive. Pulses are broadband, so use the 96 kHz files, not 44.1 kHz.
- Pulse *pattern* (sequence of gaps) is safer than pulse *spectrum* as a category feature, because spectrum changes strongly with head direction (next section).
- A new whistle type should count only if it appears in at least two years or on both channels of a pair, survives resampling and different encoders, and is confirmed blind by a human.
- Mono neural separation is a poor basis for discovery: the network can invent plausible whistles. Contour tracing handles crossing whistles more transparently.

### Gaps
- No released, validated burst-pulse detector for far-field bottlenose recordings found.
- "Laptop?" entries are judgements from model size and tooling, not timed runs.

## Individual identification without labels: what is feasible from mono far-field audio?

### Takeaway
From mono audio, only whistle *type* is dependable, and type is not caller. Evidence for usable dolphin voice cues is negative or missing. Two-channel delay can say "different place", which is the realistic target.

### Cited Findings
- Wild dolphins did **not** respond differently to non-signature whistles of kin versus familiar non-kin (40 paired trials; 10.8 vs 12.1 head turns, P = 0.52), though they do for signature whistles. The authors suggest pressure changes in the nasal sacs make voice cues unreliable, and say alternative explanations cannot be ruled out. [FT] — [Sayigh et al. 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5640738/)
- Dolphins recognise identity from whistle shape even with all voice features removed. [ABS] — [Janik et al. 2006](https://doi.org/10.1073/pnas.0509918103)
- Dolphins copy others' signature whistles in the wild, so type labels cannot be read as caller labels. [ABS] — [Janik et al. 2006](https://doi.org/10.1073/pnas.0509918103)
- Clicks and bursts are strongly directional (~11 dB), and high harmonics of whistles are more directional than low ones. Spectrum therefore depends on which way the animal faces. [ABS] — [Branstetter et al. 2012](https://doi.org/10.1121/1.3676694)
- Sperm whale individual ID has a physical basis in inter-pulse interval, but even there that cue fails for near-surface and similar-sized animals, and researchers add hydrophone arrays and video. [FT, parts] — [Berkenbaum et al. 2026](https://arxiv.org/abs/2609.12593)
- Learned coda encoders reach 0.597 macro-F1 on individual identity on random splits; a simple timing-plus-spectrum baseline reached 0.724. [ABS] — [arXiv 2610.29101](https://arxiv.org/abs/2610.29101)
- Unsupervised ID has been claimed for manatees: scattering wavelets, PaCMAP and HDBSCAN grouped 83.75% correctly with 14% count error over 23 animals. The abstract does not describe a control for recording session. [ABS] — [Frontiers 2024](https://doi.org/10.3389/fmars.2024.1416247)
- Fixed-geometry learning can localise whistle-like sounds in a reverberant pool, but used 16 hydrophones and 14 known source positions. [ABS] — [PLOS ONE 2020](https://doi.org/10.1371/journal.pone.0235155)
- Two hydrophones 5 m apart were used to cluster sources at the same reef (see first section). [FT] — [arXiv 2611.38815](https://arxiv.org/abs/2611.38815)
- **Do not trust two-sensor geometry blindly:** with realistic uncertainty in sound speed, clocks and receiver positions, two PAMGuard 3-D localisers gave very large unreported errors (hundreds of metres and up) in simulations. Grouping by relative delay avoids needing absolute positions. [ABS] — [arXiv 2609.20350](https://arxiv.org/abs/2609.20350)

### Inferences

| Approach | Data needed | Verdict for OpenWhistle |
|---|---|---|
| Signature type as identity | Mono | Good for "whose name", not "who called" |
| Voice cues in mono | Same type from known callers | Not testable now; weak prior |
| Click inter-pulse interval | Sperm-whale-like head acoustics | No basis found for bottlenose dolphins |
| Click spectrum | On-axis, close recording | Not feasible far-field; orientation dominates |
| TDOA plus slant delay | Synchronous pairs | **Feasible on ~3 h of 2023-24** |
| Tags or video | Authors' data | Definitive. The paper says contextual and video data are available at the site ([FT](https://arxiv.org/abs/2609.34839)) |

- With two sensors, one delay fixes a surface of possible positions, not a point. Two dolphins on the same surface look identical, so the method undercounts callers and "same delay" is not proof of the same caller.

### Gaps
- No published test of machine-learned voice cues across the same whistle type from known dolphin callers found; "dolphins do not use them" is not the same as "they do not exist".
- No source found for bottlenose click inter-pulse ID.

## Interpretable and generative approaches: discovered versus demonstrated

### Takeaway
The clearest case of a generative network leading to a published biological finding is fiwGAN pointing to spectral structure in sperm whale codas, and the finding rested on later hand measurement. VAEs have also produced real results. WhAM, next-token models and sparse autoencoders have, so far, mainly demonstrated capability.

### Cited Findings

| Approach | Actually discovered | Only demonstrated | Code |
|---|---|---|---|
| **fiwGAN + CDEV** | It flagged click number, click regularity and *spectral mean* as meaningful; the last was the clue behind the "coda vowels" paper | That the flagged variables carry meaning for whales | [CDEV repo, BSD-3](https://github.com/gbegus/Approaching-an-unknown-communication-system), [fiwGAN](https://github.com/gbegus/fiwGAN-ciwGAN) |
| **VAE (AVA)** | Evidence that mouse calls form a continuum rather than clusters; gerbil families differ stably in call usage and transitions (583,237 calls) | - | [AVA, MIT](https://github.com/pearsonlab/autoencoded-vocal-analysis) |
| **UMAP latent maps (AVGN)** | Comparative views over 20+ species | Clusters in a 2-D map are not proof of categories | [MIT](https://github.com/timsainb/avgn_paper) |
| **WhAM** | None found | Generates plausible codas; embeddings classify rhythm, unit and vowel | [MIT](https://github.com/Project-CETI/wham), [weights](https://doi.org/10.5281/zenodo.17633708) |
| **Codebooks (Dolph2Vec)** | None firm | Codes carry more whistle-type information than a random network (0.70 vs 0.43 bits) | [code](https://github.com/chiarasemenzin/Dolph2Vec) |
| **Sparse autoencoders** | No animal-sound application found | Work on speech, music and singing models | - |
| **Next-token / context prediction** | Small context effects in codas, disputed by stricter controls | - | - |

- fiwGAN/CDEV's three flagged properties: [ABS] — [arXiv 2303.10931](https://arxiv.org/abs/2303.10931). The coda-vowel paper calls itself a "post hoc explicit analysis of a clue provided by fiwGAN", and tests movement, depth and hydrophone placement as alternatives. [FT, parts] — [Open Mind 2025](https://doi.org/10.1162/opmi.a.252). A follow-up reports that a-codas are generally longer and that i-codas have two length classes. [ABS] — [Proc. R. Soc. B 2026](https://doi.org/10.1098/rspb.2025.2994)
- VAE results: mouse and finch [ABS] — [eLife 2021](https://doi.org/10.7554/eLife.67855); gerbil [ABS] — [eLife 2024](https://doi.org/10.7554/eLife.89892). Only three gerbil families were studied, so family and recording set-up could be confounded (my concern; not checked in the full text).
- WhAM trained for five days on one GPU on about 10,000 codas. [FT, parts] — [arXiv 2512.02206](https://arxiv.org/abs/2512.02206). Its output keeps measurable acoustic differences from matched real codas. [FT, parts] — [arXiv 2610.33974](https://arxiv.org/abs/2610.33974)
- Prediction as a probe: knowing the coda before last improved prediction over 1,952 codas, "but stricter controls do not establish a general higher-order rule", and callers and dates were unknown. [FT, parts] — [arXiv 2606.16084](https://arxiv.org/abs/2606.16084)
- Dolph2Vec shuffling test: destroying time order cut whistle-type accuracy only from 82.0% to 75.1%. [FT] — [arXiv 2606.12503](https://arxiv.org/abs/2606.12503)
- Sparse autoencoders make audio models more explainable on a human singing task. [SEC] — [arXiv 2509.24793](https://arxiv.org/abs/2509.24793). On speech encoders, about half of the features recur across random seeds, so half do not. [SEC] — [arXiv 2602.05027](https://arxiv.org/abs/2602.05027)

### Inferences
- The fiwGAN pattern worth copying is: network proposes one measurable property; humans measure it directly; physical artefacts are tested; someone else's data confirm it. Steps two to four are the discovery.
- A sparse autoencoder on the frozen dolphin model's layer 4 is cheap and, as far as I found, would be new for animal sound. Accept a feature only if it recurs across seeds, fires equally on both channels of a paired clip, and is not predictable from year, channel, SNR or position in the clip.
- A prediction-error study should use events (type, gap, TDOA class), not raw audio tokens. Raw-audio surprise mostly tracks noise and overlap. TDOA-separated callers would make it new: does a *different* animal's whistle improve prediction?
- Discovery claims need a split fixed in advance, e.g. explore 2021 ch0 and confirm on 2023-24.

### Gaps
- No evidence found of a dolphin-specific discovery from any generative model, including DolphinGemma.
- Public code for the Sinha & Chavan coda analyses was not found in the PDFs.
- I did not reproduce any published model result.
