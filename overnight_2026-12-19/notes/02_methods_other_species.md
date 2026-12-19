# Methods behind animal-communication breakthroughs, and what transfers to OpenWhistle

State as of 19 December 2026. Reading-depth tags: [FT] full text or most of it read (some via an extraction tool); [AB] abstract only; [SEC] secondary source or search snippet only. "OW" = OpenWhistle. "Class. set" = 8,354 labelled whistles in 261 recordings. "Pretrain set" = 31,780 unlabelled clips. Verdicts on OW fit are this note's inferences, not published claims.

**Three things the writer should not miss**
1. Two headline results now have strong published or public statistical challenges that most coverage misses: bonobo compositionality (PeerJ, Aug 2026, peer reviewed) and the sperm whale "exchange-level" features (EcoEvoRxiv, Sept 2026, not peer reviewed). Both challenges use better null models on the original authors' own public data. This is exactly the kind of work a small team can do.
2. OW clips were built by merging detections less than 6 s apart, from a detector with 0.4 s windows. Interval distributions are therefore truncated by construction at both ends. Any rhythm, bout, Hawkes or turn-taking result on the pretrain set must simulate that pipeline.
3. The most transferable designs are "rubato" drift tests, interval-permutation exchange nulls, variable-length Markov "style" models and unlabelled signature-whistle bout analysis. Addressee ("names") and compositional-meaning designs are blocked because OW has no caller, receiver, behaviour or playback.

## 1. Sperm whales: what methods were used, and what critiques followed?

### Takeaway
The strongest parts are discrete rhythm/tempo types and clan-level "style" differences, which used large samples and simple controls. The claims that whales use rubato, ornaments and vowels on purpose in exchanges remain contested, mainly because nulls did not preserve each whale's own timing or rule out acoustic artefacts.

### Cited Findings
**Sharma et al. 2024 (rhythm, tempo, rubato, ornamentation) [FT]**
- Data: 8,719 Eastern Caribbean codas. Codas are split into 18 rhythm types (intervals normalised by duration), tempo types (modes of duration), rubato and ornaments — [Sharma 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11076547/)
- Rubato test 1: adjacent same-type codas from one whale differ by 0.05 s on average, against 0.08 s for random pairs of the same type (permutation p = 0.0001, n = 2,593). Test 2: drift between successive pairs correlates (Spearman 0.57, n = 2,588). Test 3: overlapping codas from different whales match in duration more than non-overlapping same-type codas (0.099 s vs 0.129 s, n = 908) — [Sharma 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11076547/)
- Ornaments: an extra final click, defined relative to a neighbouring coda within 10 s; 4% of codas. More common at starts (odds ratio 2.00) and ends (1.71) of sequences, and before a change in chorusing (1.56), by Fisher's exact tests — [Sharma 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11076547/)
- Press coverage quoted an outside researcher saying ornaments are rare and may be production glitches — [SEC, Zimmer/NYT](https://carlzimmer.com/scientists-find-an-alphabet-in-whale-songs/)

**Re-analysis by Cordivari (Sept 2026) [FT of preprint; single independent author, NOT peer reviewed]** — [EcoEvoRxiv 10.32942/X2F100](https://doi.org/10.32942/X2F100)
- Used the authors' own deposited labels and pre-registered the tests and predictions. It reports finding no earlier independent statistical evaluation.
- Overlap is more common than chance: 25.4% of adjacent pairs, against 15.6% when one whale's whole timeline is rotated and 16.1% under ±2 s jitter.
- Turn-taking as Sharma defined it is *below* chance: 0.136 vs 0.234 when each whale's own inter-coda intervals are permuted (z = -6.97).
- Null calibration is the key lesson. On synthetic data with zero cross-whale coupling, the interval-permutation null gave z = -0.19 ± 1.01 (unbiased). Rotation and jitter gave -4.43 and -2.97 (biased). Injected real responders were detected, so the test has power.
- Ornament position depends on how sequences are cut (appears only at 10–15 s cuts), and rhythm-class mix explains a third to a half of it.
- Rubato within a whale survives all nulls (z = 6.4–19.4). Cross-whale matching (r = 0.30) is fully reproduced by a jitter null with no coupling (p = 0.48–0.97). So: real structure, undemonstrated use.
- Data trap: several tags on one deployment recorded the same scene twice, so 3,840 codas fell to 3,083 after removing duplicates.
- Its own limits: only two-whale recordings for the exchange test (1,192 codas), and arrival times assume whales within about 750 m.

**Coda "vowels" (Beguš et al.)**
- 2025 paper [FT]: 1,375 tagged-whale codas, 1,214 analysed. A-codas have one spectral peak and i-codas two; automatic peak-finding agreed with hand labels 84–100% per whale. But hyperparameters were chosen *per whale to best match the hand labels*, so agreement is optimistic — [Open Mind](https://pmc.ncbi.nlm.nih.gov/articles/PMC12594577/)
- Artefact controls used: tag-recorded focal clicks only, the pattern seen across whales and coda types, and example codas showing formant change without matching depth, head, pitch or roll change. The authors state no meaning has been established — [Open Mind](https://pmc.ncbi.nlm.nih.gov/articles/PMC12594577/)
- 2026 paper [AB]: vowel quality interacts with coda type; a-codas are longer; i-codas have short and long forms; baseline length differs by whale; mismatching edge clicks often match the adjacent coda (likened to coarticulation) — [Proc B](https://doi.org/10.1098/rspb.2025.2994)
- Critique, expert comment [SEC, snippet only; page blocked]: Stephanie King doubts whales notice or produce the pattern on purpose; Denise Herzing says recording artefacts were not sufficiently excluded — [Science News](https://www.sciencenews.org/article/ai-new-sperm-whale-communication)
- Critique, blog (28 Jan 2026, author not a bioacoustician) [FT]: about 22% of codas mix click types, which the author reads as comb-filter interference from a reflection; a parameter grid search nevertheless reproduced the authors' peak counts in most settings — [LessWrong](https://www.lesswrong.com/posts/eZaDucBYmWgSrQot4/how-articulate-are-the-whales)
- Independent acoustic basis for concern: coda clicks recorded near the whale's acoustic axis show clear multi-pulse structure and off-axis clicks do not — [SEC, Schulz et al.](https://research-portal.st-andrews.ac.uk/en/publications/off-axis-effects-on-the-multi-pulse-structure-of-sperm-whale-coda/)
- A 2026 preprint on 1,952 codas with frozen audio encoders reports click-form composition adds to timing in predicting coda form, and that the second-previous coda predicts better than the previous one, but that stricter controls do not establish a general higher-order rule — [AB, Sinha & Chavan, arXiv 2606.16084](https://arxiv.org/abs/2606.16084)

**Vocal style (Leitão et al.) [FT via tool]** — [arXiv 2307.05304v4](https://arxiv.org/html/2307.05304v4)
- Method: cut inter-click intervals into 0.05 s bins, then fit variable-length Markov chains (context depth up to 10, extra memory kept only if it earns its keep statistically). Compare the fitted "trees" between groups. Data: 8,719 Atlantic and about 23,555 Pacific codas.
- Result: style recovers known clans without labels. Clans living in overlapping areas have more similar style for non-identity codas, but not identity codas; read as social learning across clans.
- Controls: shuffling each whale's intervals gives an empty tree; results hold at 0.01–0.1 s bins; 1,000 subsamples; style distance is unrelated to coda-type mix. Weak points: Pacific samples lack individual identity, sympatry is a 1,000 km proxy, and few per-type slopes are significant.
- Forerunner: 23,429 codas classified with contaminated mixture models into seven clans; identity-coda use diverges more where clans overlap, framed as symbolic marking — [AB, Hersh 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9478646/)

**Newer CETI work**
- Birth paper [AB]: statistically significant shifts in coda style at key events of one observed birth, with concurrent audio, drone video and photography. n = 1 event — [Sci Rep 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13022504/)
- Ship noise study (2026) [SEC; reports disagree on 13 vs 15 whales]: about 1,400 codas; codas shorten and a-codas become more common with ships nearby; outside experts say the cause is unknown — [Smithsonian](https://www.smithsonianmag.com/smart-news/sperm-whales-seem-to-change-their-calls-when-ships-are-near-highlighting-the-implications-of-underwater-noise-pollution-180989257/). It also reportedly became harder to tell a- from i-codas in noise — [National Geographic](https://www.nationalgeographic.com/environment/article/sperm-whale-communication-near-ships)
- WhaleLM [AB, first part]: trains a neural sequence model on codas to ask what past context predicts the next coda and behaviour — [bioRxiv](https://doi.org/10.1101/2024.10.31.621071)
- A preprint claiming Menzerath's law, higher-order structure and turn-taking in the same 8,719 codas — [AB, Bond 2026](https://doi.org/10.64898/2026.03.11.711226). Cordivari argues its latency result follows partly from the fact that a whale cannot overlap itself — [EcoEvoRxiv](https://doi.org/10.32942/X2F100)

### Inferences
- **Best direct transplant: the rubato test.** OW has labelled same-type whistles in sequence. Test whether duration, frequency and loop gap drift smoothly from one whistle to the next within a recording, beyond type and recording averages. Then test whether neighbouring *different* types covary, using a jitter null. A change in distance or signal strength can fake drift in frequency range and duration, so include a loudness control and prefer mid-contour measures.
- **Style models transfer well.** Turn contours into symbols (pitch-slope bins or wav2vec tokens) and fit variable-length Markov trees per type. Ask whether style within a type shifts by month or by preceding type. The class. set spans only about five months, so style change over years needs the pretrain set, where year and hydrophone are confounded.
- **The burst + NSW_1 pattern is the closest OW analogue of an ornament,** but the authors already reported it. The new question is positional: is the burst at the start or end of a bout, or before a change of type, when tested *within* NSW_1 and across several bout cut-offs? Cordivari's ornament result shows this must be swept over cut-offs.
- Vowel-like claims on dolphin clicks or bursts would be very weak with a fixed hydrophone: no tag, no orientation data.

### Gaps
- The eLife reviews of Leitão et al. would not load. The Proc B 2026, ship-noise and WhaleLM full papers were not read.
- No formal journal comment on Sharma 2024 or the vowel papers was found.

## 2. Humpbacks, bonobos, chimpanzees, names, birds and bats: what convinced, and what critiques followed?

### Takeaway
Work convinced when it had known callers and receivers, held-out data, a null that kept the data's grouping, and a playback. Work failed when a flexible pipeline was tested against a null that ignored repeated measures. Zipf-type laws are now known to appear cheaply and should be treated as descriptive only.

### Cited Findings
**Humpback segmentation and Zipf (Arnon et al. 2025)**
- Eight years of New Caledonia song; dips in transitional probability (as infants use) mark segment boundaries; resulting segments follow a Zipfian frequency distribution — [AB, Science](https://doi.org/10.1126/science.adq7055)
- Coverage reports that 1,000 shuffled versions did not match — [SEC, search summary of press coverage](https://www.scientificamerican.com/article/whale-songs-follow-basic-human-language-rules/). Garland says it does not mean whales have language; commenters note random text also gives Zipf — [Language Log](https://languagelog.ldc.upenn.edu/nll/?p=73012)

**Linguistic laws more broadly**
- Youngblood 2025 [FT via tool]: 16 whale species, 11 follow Menzerath's law (longer sequences have shorter parts); only 2 of 5 testable species show the brevity law; elements also tend to shorten toward the end — [Science Advances](https://pmc.ncbi.nlm.nih.gov/articles/PMC11797547/)
- Controls: single-element sequences dropped, whole duration distributions modelled rather than means. Individual identity was unavailable. A production-constraint null was judged too conservative on human data and moved to the supplement. Three *Cephalorhynchus* dolphins did not follow the law — [Science Advances](https://pmc.ncbi.nlm.nih.gov/articles/PMC11797547/)
- Key deflating result [FT]: zebra finches tutored on songs with shuffled, equally common syllables produced Menzerath and Zipf rank-frequency patterns within one generation, at human-like strength; brevity was only weakly supported — [Youngblood 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13013388/). It cites deafened finches also showing Menzerath's law, so it may be physical.
- Chimpanzee gestures [AB, 16 Dec 2026]: brevity law present, reversed or absent depending on how units are cut and which community is tested — [RSOS](https://doi.org/10.1098/rsos.261815)

**Bonobo compositionality (Berthet et al. 2025) and its rebuttal**
- Original [AB]: distributional semantics on call contexts; four combination types compositional, three non-trivially — [Warwick record](https://wrap.warwick.ac.uk/id/eprint/190948)
- Rebuttal [FT, peer reviewed]: 735 observations, 336 context features, 30 bonobos, combinations seen only 5–18 times. Running the pipeline on random data gave "significant" results in 34.5% of simulations, and 84.3% when the real missing-data pattern was kept. A full permutation that rebuilt the whole space each time gave p = 0.26 — [Wartel et al. 2026, PeerJ](https://pmc.ncbi.nlm.nih.gov/articles/PMC13505523/)
- The rebuttal's authors say Science desk-rejected it as a comment — [PeerJ](https://pmc.ncbi.nlm.nih.gov/articles/PMC13505523/)
- My caution: its permutation shuffles labels freely across rows, so it does not restrict shuffling within individual bonobos. I found no reply from Berthet et al.

**Chimpanzee combinations (Girard-Buttoz et al. 2025) [FT via tool]**
- 4,323 utterances, 53 chimpanzees, 16 two-call combinations each made by at least 10 individuals. A Bayesian multinomial model with caller intercepts estimates which events go with each call, then compares combination and component distributions, carrying uncertainty through. 94.6% blind-coder agreement — [Science Advances](https://pmc.ncbi.nlm.nih.gov/articles/PMC12063654/)
- Limits: meaning inferred from context, no playback, some thresholds arbitrary — [Science Advances](https://pmc.ncbi.nlm.nih.gov/articles/PMC12063654/)

**Elephant names (Pardo et al. 2024) [FT]** — [paper PDF](https://gwern.net/doc/psychology/linguistics/2024-pardo.pdf)
- Random forest named the receiver for 27.5% of calls vs 8.0% for shuffled features. Same caller + same receiver calls were more alike even after controlling for relationship, context and *recording date*; the authors found calls from the same day were more alike anyway.
- When all calls of one caller–receiver pair were kept in a single fold, accuracy fell to chance (P = 0.896). So shared names across callers were **not** shown by that test, though a similarity test gave weak support.
- Playback to 17 elephants gave stronger responses to calls originally addressed to them.
- An [Author Correction](https://doi.org/10.1038/s41559-025-02823-3) was published in August 2025; its content was not accessible.

**Marmoset labels (Oren et al. 2024) [AB]**
- Receiver-specific phee calls, more consistent replies to calls aimed at the listener, and family members sharing features — [Science](https://doi.org/10.1126/science.adp3757)
- Critique: at least one other explanation fits the data equally well — [AB, Jaakkola 2025](https://doi.org/10.3758/s13420-024-00662-z). The authors replied that vocal accommodation does not explain it — [SEC, reply record](https://cris.huji.ac.il/en/publications/vocal-labeling-of-others-by-nonhuman-primates-a-response-to-jaakk/)
- A 2026 review sets three minimum criteria for names: individual reference, symbolic representation and shared meaning, and reviews parrotlets, marmosets, elephants and bottlenose dolphins against them — [AB, Jaakkola, King & Bruck](https://doi.org/10.1016/j.tics.2026.06.008)

**Dolphin playback benchmark (June 2026) [FT, partly]**
- 34 playbacks to 17 wild females, filmed by drone and combined with decades of behaviour records. Available females avoided the signature whistles of more coercive males more strongly — [Bouchard et al., PNAS](https://pmc.ncbi.nlm.nih.gov/articles/PMC13273335/)

**Bird syntax**
- Japanese tits scan to ABC, approach to D, do both to ABC–D, and rarely do so to reversed D–ABC — [SEC, Suzuki 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4972080/)
- Critique: compositional claims need systematicity, not just order effects in one sequence — [SEC, Phillips & Wilson 2016](https://www.frontiersin.org/articles/10.3389/fpsyg.2016.01171/full). A follow-up substituted willow tit calls to create novel combinations and got the same response — [SEC, via search; linked record](https://repository.kulib.kyoto-u.ac.jp/dspace/bitstream/2433/276501/1/1440-1703.12200.pdf)

**Fruit bats (Prat et al. 2016) [FT]**
- 75 days of video and audio, 162,376 vocalisations, 14,863 analysed from 7 females. Balanced accuracy: caller 71% (chance 14%), context 61% (chance 25%), addressee 50% (chance 33%) for the best-sampled bat. Addressee models were fitted *separately per caller*, so caller identity could not leak in; part of the effect was just male vs female addressee — [Sci Rep](https://pmc.ncbi.nlm.nih.gov/articles/PMC5178335/)

### Inferences
- **The elephant fold test is the model for OW.** Report every result under progressively harder splits: random, by recording, by month, by hydrophone. A claim that dies at one step should say so.
- **"Addressee" analysis is blocked.** The nearest OW question is contextual: does the fine shape of type A differ when the *next* type is B rather than C, within the same recordings? This tests context sensitivity, not naming.
- **Segmentation by transitional probability** could run on wav2vec or contour tokens to find recurring sub-whistle pieces. The informative test is not Zipf. It is whether pieces found in one set of recordings recur in held-out recordings more than pieces from a first-order Markov simulation, and whether boundaries match expert cut points.
- **Loops offer a clean Menzerath and final-lengthening test**: do whistles with more loops have shorter loops, and is the last loop longer? The 2021 upsweep already shows the latter. Cut-up looping whistles (about 1 in 5 labels) would create a false Menzerath effect, so rejoin pieces first.

### Gaps
- Science full text and supplement for Arnon et al. and Berthet et al. were not accessible; no formal technical comment on Arnon was found.
- Jaakkola 2025, the Oren reply and the 2026 names review were abstract or record only. No specific published critique of Prat et al. or of the elephant statistics was found.

## 3. Sequence and information methods: what does each need, and can OpenWhistle support it?

### Takeaway
Choose methods that work with short labelled sequences and no caller identity: within-recording permutation, low-order or variable-length Markov models, renewal models and hierarchical models. Long-memory, transfer-entropy and fully individual-level exchange models are not supportable.

### Cited Findings
**OW facts that decide feasibility [FT]** — [OpenWhistle, arXiv 2609.34839](https://arxiv.org/abs/2609.34839)
- Detector uses non-overlapping 0.4 s windows; segments less than 6 s apart are merged into one sequence. Sequences average 12.95 s (range 5–246 s). Reported gaps between whistle segments: median 2.40 s, mean 4.11 s.
- Benchmark splits keep each session in one split. Confidence is estimated by resampling the test set 1,000 times; the paper does not say that sessions, rather than whistles, are resampled.
- The authors name coverage bias by time of day and year, and say video and context exist at the site for future work.

**Markov order and entropy**
- A chain of order K over C unit types needs about C^(K+1) transition probabilities; models above order two are rare in practice. In hyraxes, 81% of sequences had five or fewer units, with 3,125 possible five-unit strings and only 2,374 recorded sequences — [FT in part, Kershenbaum et al. review](https://pmc.ncbi.nlm.nih.gov/articles/PMC4444413/)
- Entropy is an upper bound on information, not evidence that information is sent — [Kershenbaum et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC4444413/)
- Comparing six generators over seven species, a *renewal process* (strong tendency to repeat) fitted five best, including pilot and killer whales; a first-order Markov model was rejected for hyrax and orangutan. Killer whales had only 8 sequences — [FT via tool, Kershenbaum 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4150325/)
- Humpback song has strict order with 6–8 and 180–400 unit periods, so no practical Markov model fits; information capped below 1 bit per second — [AB, Suzuki, Buck & Tyack 2006](https://doi.org/10.1121/1.2161827)
- Captive dolphins: whistle-to-whistle dependence reaches the 2nd previous whistle with global shuffling and the 4th with local shuffling. Mean sequences were about 3 whistles and the largest sample 334 whistles. The authors argue this rules out "die-rolling", which had been used to dismiss Zipf in dolphins — [FT in part, Ferrer-i-Cancho & McCowan 2012](https://arxiv.org/abs/1205.0321)

**Mutual information decay**
- Birdsong and speech show exponential decay at short distance and power-law decay at long distance. The authors shuffled bout order and within-bout order separately to find which scale carries the effect. Detecting the long tail depends on dataset size (r = 0.57) — [FT in part, Sainburg 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6690877/)

**Point processes and turn-taking**
- Right whale up-calls on 10 recorders: a Hawkes model separates a background rate (time of day, noise, smooth drift) from calls triggered by earlier calls — [SEC, Kang et al.](https://arxiv.org/abs/2404.12583)
- A 2026 multivariate version adds inhibition between call types and needs only times and types. In meerkats, alarm calls excite short notes, while close calls and short notes inhibit each other. Includes residual (time-rescaling) checks. Data were pooled across animals and fits took 3–20 hours — [FT via tool, arXiv 2603.05938](https://arxiv.org/html/2603.05938)
- SONG is an R package that builds chance levels of song overlap by resampling — [SEC, Masco et al. 2016](https://knowledge.uchicago.edu/records/vqrjq-9hs04)
- Wild dolphins: exchanges (different animals within 5 s) differed from 10,000 randomisations within each follow, and preceded 9 of 10 group joins — [SEC, Quick & Janik record](https://scholars.duke.edu/individual/pub1120525)

**Bout timing as a label source (SIGID)**
- Signature whistles tend to repeat 1–10 s apart; the rule requires 75% of a type's whistles to do so. A secondary source reports 8 of 11 known signature whistles found with no false positives — [SEC, via search; original record](https://research-portal.st-andrews.ac.uk/en/publications/identifying-signature-whistles-from-recordings-of-groups-of-unres/). It was extended to spinner dolphins (18 types from 1,902 whistles) — [AB, Rio 2023](https://doi.org/10.1007/s10071-023-01824-8)

**Rhythm**
- A workflow compares Fourier fit, beat-overlay fit and interval variability (nPVI), with a decision tree — [SEC, Burchardt & Knörnschild 2020](https://ideas.repec.org/a/plo/pcbi00/1007755.html). A later universal goodness-of-fit score works per element — [SEC, Burchardt 2021](https://doaj.org/article/c4a1ce6ebdea4d2b865244debcf49a2e)
- Sperm whale male slow clicks are strongly rhythmic at 0.1–0.3 Hz — [AB, Videsen 2026](https://doi.org/10.1111/nyas.70289)

**Hidden Markov models**
- State number is usually chosen by AIC/BIC; hidden states may not match real behaviour, and models from different datasets are hard to compare — [Kershenbaum et al. review](https://pmc.ncbi.nlm.nih.gov/articles/PMC4444413/)

**Networks and permutation**
- Networks suit large repertoires where transition probabilities cannot be estimated well; they need matched random networks for comparison — [Kershenbaum et al. review](https://pmc.ncbi.nlm.nih.gov/articles/PMC4444413/)
- Shuffling raw data streams to test regression coefficients gave false-positive rates above 30% in simulations, against about 5% for node-label shuffles, because it tests the wrong null — [SEC, Weiss et al.](https://www.biorxiv.org/content/10.1101/2020.04.29.068056v1.full-text). Problems and partial fixes — [SEC, Farine & Carter](https://pmc.ncbi.nlm.nih.gov/articles/PMC9033095/)

**Sequence models on this same colony**
- Dolph2Vec (same Dolphin Reef site): shuffling time order dropped classification from 82.0% to 75.1%, so most type information survives loss of order. Five-fold cross-validation; recording-level separation is not stated — [FT via tool, arXiv 2606.12503](https://arxiv.org/html/2606.12503)

### Inferences
**Catalogue: method, need, pitfall, OW verdict**

| Method | Needs | Main pitfall | OW verdict |
|---|---|---|---|
| Smooth drift ("rubato") within a type | Ordered same-type units, precise features | Drift from distance, noise or bout mix | **Yes, class. set.** High priority |
| Cross-type covariation with jitter null | Times and types | Shared arousal or recording conditions mimic matching | **Yes.** Claim "types covary", never "animals match" |
| Exchange/overlap test with interval permutation | Sound times, types; ideally callers | Wrong null biased by z ≈ 3–4 even with no effect | **Yes, class. set**, re-testing Nana→Yosefa and Dana–Neo. Check type confusion first |
| Within-recording label permutation | Recording IDs | Free shuffling inflates order effects through type mix | **Yes, class. set only.** Make it the default |
| Renewal / repeat-length model | Short sequences | Cut-up loops fake repeats | **Yes.** A missing baseline: does it beat the reported trigram gain? |
| Markov order 1–2; variable-length Markov | Many transitions; regularisation | Parameters explode with order | **Order ≤2 only** for types; variable-length on contour symbols is promising |
| Mutual information decay | Long sequences | Mix of recordings yields a false long tail | **Weak.** ~32 labels per recording on average; pretrain token-level within clip only |
| Entropy rate | Large samples | Small-sample bias; upper bound only | Descriptive, with matched simulated comparisons |
| Transfer entropy | Two identified, long, parallel streams | Common driver looks causal | **No** |
| Multivariate Hawkes | Times, types, background covariates, full gaps | Background drift read as triggering; dead time from duration | **Class. set yes**, with a rate per recording. **Pretrain: only with a truncation-aware likelihood**; gaps of 6 s or more are cut |
| Hidden (semi-)Markov bout states | Long records | States over-interpreted | **Maybe**, for "signature bout" vs "mixed" states within recordings; hold out recordings |
| SIGID-type bout test on unlabelled clusters | Contour clusters, gaps 1–10 s | Window partly removed by the 6 s merge | **Yes with a simulated correction.** The best use of 2019–2024 data for finding unnamed signature-like types such as the 2021 upsweep |
| Rhythm ratios / isochrony | Accurate onsets, 3+ events | Detector that demands smooth gaps creates rhythm | **Loops: yes. Click trains: only after a new detector** without the smooth-gap rule |
| Transitional-probability segmentation | Long token streams | Zipf as "success" test; token quality | **Maybe**, scored by recurrence in held-out recordings |
| Network of types | Transition counts | Wrong permutation null | Visual aid; only ~10 nodes |
| Menzerath / brevity / Zipf | Sound unit boundaries | Appears cheaply; depends on units | Loops only; never a headline |
| Distributional semantics | Context features per call | Flexible pipeline finds structure in noise | **No** (no context). Neighbour-based version must rebuild the embedding in each permutation |
| Caller / addressee decoding | Known callers, receivers | Session and pair leakage | **No** |
| Playback | Animals, permits | Few stimuli, unblinded scoring | Not from data alone; needs a site collaborator |
| Hierarchical Bayesian model | Grouping factors | Only five animals, caller unknown | **Yes**, with recording, day, hydrophone and type effects; random slopes by recording |

- Suggested default for OW order claims: permute inter-whistle gaps and types separately within recording, keep whistle durations fixed, stratify by bout, and *first* show that the test returns z near 0 on synthetic uncoupled data and detects an injected effect. This copies the calibration step that made the sperm whale re-analysis persuasive.
- The known 0.21 s Nana→Yosefa response needs an alternative checked: one whistle split into two labels, or one caller making a two-part whistle. Test continuity of pitch, loudness and echo pattern across the gap, against known joins and known two-caller overlaps.

### Gaps
- The warning that mixing recordings can fake a long mutual-information tail is general statistical reasoning; no animal paper testing it directly was found.
- The dataset paper's gap histogram runs to 20 s although sequences are split at 6 s, so it may include gaps between sequences. Check in the released pipeline what gap range survives inside clips.
- No published Hawkes, transfer-entropy or hidden semi-Markov analysis of dolphin whistle exchanges was found in quick searches; this is not proof of absence.
- The later parts of the Kershenbaum review, SONG's algorithm and the SIGID paper were not read in full.
- Suzuki, Buck & Tyack (2005), the main critique of Zipf in dolphins, was record only: [record](https://repository.lib.umassd.edu/esploro/outputs/journalArticle/The-use-of-Zipfs-law-in/9914419644501301).

## 4. How do such results usually go wrong, and how do strong papers guard against it?

### Takeaway
Most failures come from testing against a null that is easier than reality: it treats grouped data as independent, lets the recording stand in for the animal, or reuses the same data to define and test a pattern. Strong work calibrates its test on fake data, splits by session and ends with an independent check.

### Cited Findings
- **Recording effects.** A 2026 preprint on 13 datasets and nine species found background sound *without the animal* identified individual chiffchaffs at 0.71 balanced accuracy, against 0.79 for the song itself. Random clip splits raised accuracy by 0.20–0.51. Where animals shared recordings, only one of three datasets clearly showed the animal rather than the recording was recognised — [AB, Wallington & Lighten](https://doi.org/10.64898/2026.10.08.757537)
- The same preprint gives four checks: session splits, background-only tests, within-recording permutation and paired clips, and open-set tests — [AB](https://doi.org/10.64898/2026.10.08.757537)
- Earlier work flagged background sound as a confound in individual recognition — [SEC, Stowell 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6505557/), and to leakage in bonobo caller classification — [SEC, Arnaud 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10129004)
- **Pseudoreplication.** 38% of inferential primate communication studies took more than one point per individual in an early survey — [SEC, Waller 2013](https://researchportal.port.ac.uk/en/publications/pseudoreplication-a-widespread-problem-in-primate-communication-r/); this fell to 23.0% for 2009–2020 — [SEC, Whitehouse 2023](https://eprints.whiterose.ac.uk/id/eprint/204805/)
- Random intercepts alone can give overconfident results; random slopes are recommended — [SEC, Schielzeth & Forstmeier](https://pmc.ncbi.nlm.nih.gov/articles/PMC2657178)
- **Pipelines that find structure in noise.** The bonobo pipeline's 34.5–84.3% false-positive rate — [PeerJ 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13505523/)
- **Circular definitions.** Ornaments are defined by neighbours within 10 s, and their edge effect appears only at 10–15 s cut-offs — [EcoEvoRxiv](https://doi.org/10.32942/X2F100). Vowel detector settings were tuned to hand labels — [Open Mind](https://pmc.ncbi.nlm.nih.gov/articles/PMC12594577/)
- **Duplicate recordings of one scene** — [EcoEvoRxiv](https://doi.org/10.32942/X2F100)
- **Unit choice drives the law** — [RSOS 2026](https://doi.org/10.1098/rsos.261815)

### Inferences
| Failure | Guard used elsewhere | OW version |
|---|---|---|
| Whistles treated as independent | Grouped permutation, random slopes | Unit of replication = recording or day; only five animals and one colony, so no population claims |
| Recording stands in for type or year | Background-only test | Classify type and year from whistle-free edges of clips; if it works, embeddings are suspect |
| Two hydrophones, one event | De-duplicate scenes | Match 2023–24 clips by start time. Also use the pairs as a gift: features that disagree between hydrophones are recording effects |
| Annotation circularity | Blind second coder; test of stability to tuning | Relabel a blind sample without context. Experts may have used neighbours to name whistles, which would fake order effects; ask the authors |
| Selection by detector | Simulate the pipeline | Push synthetic uncoupled whistles through the 0.4 s / 6 s rule |
| Same data to find and confirm | Pre-registration, held-out data | Explore on Nov 2019–Jan 2020, freeze, then test on Feb–Mar 2020. Check for seasonal change and note that already-seen patterns are contaminated |
| Structure called meaning | Playback, behavioural outcome | State the ceiling: structure yes, use or meaning no |

- A credible OW "breakthrough" from public data alone is most likely a *well-controlled structural or methods result*, or a decisive re-test of a famous claim. Meaning or naming claims need the unreleased video and context, or playbacks, via the dataset authors.
- The duplicate-hydrophone pairs are unusual and valuable: they give a direct measure of how much any feature changes with recording position alone. I did not see this used in the sources read.

### Gaps
- Wallington & Lighten is a non-peer-reviewed preprint read in abstract only; its figures should be rechecked before quoting prominently.
- I did not verify feasibility against the OW files themselves; counts rest on the context note and the dataset paper.
