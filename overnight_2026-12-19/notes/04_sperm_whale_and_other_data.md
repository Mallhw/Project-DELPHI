# Sperm whale codas, other dolphin datasets, and what counts as a breakthrough (state as of 19 Dec 2026)

Reading level is marked on each item: **[FT]** full text read in whole or in the relevant sections; **[ABS]** abstract only; **[PAGE]** official/dataset/repository page or API record; **[SEC]** secondary source or search excerpt; **[OWN]** computed in this session. No personal details were sent in web requests.

## Q1. Public sperm whale datasets: contents, licences, errors, re-analyses

### Takeaway
Public coda data are small, mostly one clan and largely click timings. The main Dominica files have been re-analysed repeatedly in 2026, including the "vowels persist within a bout" result. The less-worked material is Mediterranean (5,291 codas, public on OSF) and Galapagos. A new claim from Sharma/DSWP/vowel tables alone will be crowded.

### Cited Findings
| Dataset | Contents | Licence / access | Known problems |
|---|---|---|---|
| Sharma 2024 | 8,719 codas from Eastern Caribbean; click timings and dialogue table | GitHub shows **no licence**; last push Mar 2024 [PAGE] — [repo](https://github.com/pratyushasharma/sw-combinatoriality) | No audio: an open issue asks where the recordings promised by the paper are [PAGE] — [issue 1](https://github.com/pratyushasharma/sw-combinatoriality/issues/1) |
| DSWP audio | 1,501 clips, ~45 min, 2005-2018; mixed towed hydrophones, portable recorders and DTAGs | CC BY 4.0 [PAGE] — [Hugging Face](https://huggingface.co/datasets/orrp/DSWP) | The card itself says: no per-file metadata, not even which recorder; isolated snippets with no behaviour; one clan and region [PAGE] — [same](https://huggingface.co/datasets/orrp/DSWP) |
| Coda vowel phonology | Hand a/i labels; paper's base set is 3,948 speaker-identified codas from 15 whales on DTAG-3 at 120/125 kHz, 2014-2018 [FT] — [paper](https://doi.org/10.1098/rspb.2025.2994) | No licence on [GitHub](https://github.com/Project-CETI/coda-vowel-phonology) or in the [OSF record](https://osf.io/9t6qu/) [PAGE] | Vowel labels may be autocorrelated, so 1,375 labels are not 1,375 independent samples (see Q2) |
| Galapagos vowels | Table and R script | No licence stated on [GitHub](https://github.com/Project-CETI/galapagos-spectral-properties) (updated 20 Nov 2026) or [OSF](https://osf.io/xbaur/) [PAGE] | I could not find the published paper text |
| Gero 2016 | Inter-click intervals for nine Caribbean units over six years; 21 coda types | CC0 [PAGE] — [Zenodo/Dryad](https://zenodo.org/records/4963528) | Timings only |
| Assayag 2025/26 | Re-tagged Dominica 2014-16 codas, one CSV | Repo is Apache-2.0 [PAGE] — [repo](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction) | 3,933 rows; a student team using it keeps 2,075 and treats caller codes as provisional [PAGE] — [whale-coda-dynamics](https://github.com/iulia-costea/whale-coda-dynamics) |
| **Mediterranean 2026** | 5,291 codas over 112 days, 2003-2021, west and east basins; two dialect groups [ABS] — [paper](https://doi.org/10.1098/rspb.2026.0165) | Raw and analysed coda CSVs plus R code on OSF; no licence shown by API [PAGE] — [OSF nu4m5](https://osf.io/nu4m5/) | Timings, not audio |
| Madeira 2026 | Includes sperm whale audio at 288 kHz with behaviour metadata; example shown is regular clicks, not codas [FT] — [Sci Data](https://doi.org/10.1038/s41597-026-07675-5) | CC BY 4.0 [PAGE] — [Zenodo](https://zenodo.org/records/17952229) | Do not assume codas are present |

**2026 re-analyses to check before claiming anything new**
- Pre-registered test on 1,134 labelled, timed codas (13 whales, 19 tags, 94 bouts): 75 vowel switches observed versus 352 expected; p = 0.0001. Vowel mix also differs between tag deployments. It says this does not show vowels are artefacts; work was by AI agents and not expert-checked [FT, unreviewed] — [Munim](https://www.munimtech.com/research/sperm-whale-coda-vowels-persist-through-bouts)
- Student re-analysis found the same: 8.3% of consecutive pairs switch versus 41.9% shuffled; switches cluster after pauses. It also reports that the spectral contrast is visible on tag recordings but **not on far-field hydrophones** [PAGE, unreviewed] — [ariksal](https://github.com/ariksal/sperm-whale-coda-analysis)
- Pre-registered test of exchange, rubato and ornamentation (details in Q2) [ABS, preprint] — [Cordivari](https://doi.org/10.32942/x2f100)
- Frozen audio encoders on 1,952 codas: click sound adds information beyond timing; stricter controls do **not** establish a general higher-order sequence rule [ABS, preprint] — [Rhythm of the Deep](https://arxiv.org/abs/2606.16084). Companion work compares codas with music [ABS] — [arXiv 2610.33974](https://arxiv.org/abs/2610.33974) and with finch, marmoset and speech, noting that duration and recording-sensitive properties contribute [ABS] — [arXiv 2609.16612](https://arxiv.org/abs/2609.16612)
- A dual timing/spectrum encoder on 1,383 codas: raw inter-click intervals are best for coda type, date-grouped tests expose generalisation limits, and results do not show independent channels [ABS, DCASE 2026] — [arXiv 2610.29101](https://arxiv.org/abs/2610.29101)
- Topology/hyperbolic re-analysis of the 8,719 codas [ABS, preprint] — [Bond](https://doi.org/10.64898/2026.03.11.711226)

### Inferences
- The user's finding that DSWP clip number is not `codaNUM2018` is potentially a useful, checkable correction. It is unpublished and not independently verified here; hand-check it first. Do not assert that arXiv 2610.29101 is wrong: only its abstract was read.
- The "vowel follows the bout" fact should no longer be framed as new. The narrower duration question (below) is still distinct.
- Link to unlicensed tables; do not redistribute them.

### Gaps
- Hersh 2022 Pacific coda release was not checked directly. DSWP raw recordings and tag sensor data were not found publicly.

## Q2. Open questions and critiques

### Takeaway
The strongest published critique (PNAS, 18 Nov 2026) comes from the people who run the leading dolphin playback programmes. It accepts that structure exists and rejects the jump to alphabet, vowels or language without evidence from listeners. The best open sperm whale questions are tests that separate vowel, bout, tag and depth.

### Cited Findings
**Vowels**
- Rendell, Sayigh, Janik, Jensen, King, Madsen and Tyack say "much stronger evidence is required" for any function of subtle click variation. Their points: no demonstrated effect on listeners; a loose vowel definition; no evidence for the air-sac filter mechanism; and clicks recorded on the caller's body may not match what another whale hears, because clicks are directional [FT] — [PNAS](https://doi.org/10.1073/pnas.2609992123), [free copy](https://pmc.ncbi.nlm.nih.gov/articles/PMC13798092/)
- The same authors call some findings "worthwhile and novel", naming rhythm/tempo variation and click synchronisation, and suggest testing coordination and bonding functions [FT] — [PNAS](https://doi.org/10.1073/pnas.2609992123)
- The phonology authors themselves write that they have not demonstrated that the contrasts are meaningful [FT] — [Begus 2026](https://doi.org/10.1098/rspb.2025.2994)

**Duration versus tempo**
- The published a-longer-than-i result uses 628 codas of type 1+1+3 from **four whales**: beta = -0.13 s, d.f. = 2.16, p = 0.017. With all whales, some random-slope models lose significance [FT] — [Begus 2026](https://doi.org/10.1098/rspb.2025.2994)
- The paper says some of Sharma's duration-based "tempo types" correlate with vowel [FT] — [Begus 2026](https://doi.org/10.1098/rspb.2025.2994)
- Depth correlates with spectral peak (r = 0.59, as cited by the student re-analysis from Begus 2025), and per-coda depth is not public, so depth change between bouts is not excluded [SEC] — [ariksal](https://github.com/ariksal/sperm-whale-coda-analysis)

**Coarticulation**
- The test used 760 codas, consecutive pairs at most 10 s apart, and four whales as the random effect. First clicks mismatch more often at vowel transitions [FT] — [Begus 2026](https://doi.org/10.1098/rspb.2025.2994)

**Turn-taking**
- Cordivari: overlapping adjacent pairs are 25.4% versus about 16% in surrogates. Turn-taking on Sharma's own definition is 13.6% versus 23.4% expected, so it is *below* chance. This assumes the whales averaged within about 750 m; a constant 1 s propagation delay would remove both effects [ABS, preprint] — [Cordivari](https://doi.org/10.32942/x2f100)
- The same preprint: rubato survives as structure, but cross-whale matching is fully reproduced by a null with no coupling. Ornamentation missed its registered criterion [ABS, preprint] — [Cordivari](https://doi.org/10.32942/x2f100)
- In apparent tension, Assayag, Gero, Paradise and Diamant report that a partner's next coda is predictable and shaped by up to 10 preceding codas [SEC] — [Bioacoustics summary](https://bioacoustics.info/article/exploring-statistical-relations-between-coda-sequences-dominica-sperm-whale-pairs)

### Inferences
Ranked by what can be done with existing public data:
1. **Does duration track vowel within a bout?** Pre-register the user's 17 ms (n = 34 fast switches) versus ~130 ms contrast. It needs tag-level resampling, a minimum detectable effect, and hand re-labelling. With 34 switches it can be a careful critique or a null, not a discovery. Galapagos may add a direction check, but its labels are automatic and lack whale ID.
2. **Are coarticulation clicks just labelling or switch-boundary noise?** Re-test with deployment-level blocking and independent blind labels. Feasible and focused.
3. **Do overlap/rubato results replicate in the Mediterranean set?** Public and less worked, but first confirm the file has caller and within-recording times. If it does not, this question cannot be answered there.
4. **Is the vowel received by other whales?** Highest value, but needs simultaneous far-field plus tag audio from CETI/DSWP.

### Gaps
- Peer reviews and decision letters for the phonology paper exist ([example DOI](https://doi.org/10.1098/rspb.2025.2994/v1/review1)) but the site blocked access. Read them in a browser; they are the cheapest source of expert criticism.
- No published CETI reply to the PNAS piece was found.

## Q3. Other dolphin and delphinid audio

### Takeaway
Best first replication target: the Di Nardo 2025 Oltremare set (24 h continuous, 192 kHz, time-stamped whistle *and* burst labels, seven dolphins, CC BY). Best wild check with behaviour: DOLPHINFREE. No public set found combines continuous audio, behaviour, caller identity and bursts.

### Cited Findings
**Very important prior art for NSW_1's burst**
- Blomqvist, Mello and Amundin (2005) found that play-fighting subadult bottlenose dolphins made a short pulse burst followed by an FM whistle. It was never observed in aggression, and did not match any play-fighter's signature whistle. Play bursts averaged 149 +/- 64 ms (n = 446) versus 433 +/- 618 ms for aggressive bursts (n = 1,085), with higher peak pulse rate, 480 versus 297 pulses/s [ABS via search excerpt; journal page blocked] — [Aquatic Mammals 31(2):187](https://www.aquaticmammalsjournal.org/article/vol-31-iss-2-blomqvist/)
- Gallo 2023 (seven captive dolphins, 479 vocal events) recorded 60 burst-pulse+whistle events, mostly in solitary play, and cites Blomqvist's play-fight signal [FT, accepted manuscript] — [HAL](https://hal.science/hal-04388186v1)
- The OpenWhistle group's 2024 preprint shows one category, **NSW_9** (its supplementary figure 4), consistently preceded by a burst. Its type names may not equal OpenWhistle's NSW_1, so the mapping must be checked. Its reference list includes Blomqvist and Amundin 2004 on aggressive bursts; I did not find the 2005 play-fight paper cited [FT, text search] — [bioRxiv](https://www.biorxiv.org/content/10.1101/2024.10.15.618471v1.full)

**Caller identity exists at Dolphin Reef, outside the OpenWhistle release**
- The 2024 preprint describes 402 signature whistles labelled with the emitter, from video of dolphins swimming alone. For Neo's whistle type, 27 were emitted by Neo and **21 by Yosefa** [FT] — [bioRxiv](https://www.biorxiv.org/content/10.1101/2024.10.15.618471v1.full)
- It gives a link for its 8,566 extracted whistles, but does not clearly say the 402-label subset is in it [FT] — [bioRxiv](https://www.biorxiv.org/content/10.1101/2024.10.15.618471v1.full). The [link](https://hub.bio.ens.psl.eu/index.php/s/zMZdy3ZgGW8CY38) timed out on 19 Dec 2026 [OWN].

| Dataset | Size and rate | Labels / context | Licence and access |
|---|---|---|---|
| **Di Nardo 2025, Oltremare** | 24 h continuous, 286 five-minute files, 192 kHz, ~30 GB, 7 dolphins | Start/end for whistle, multi-whistle, click train, burst, buzz, noise; training, play and fish sessions scheduled; no caller ID | CC BY 4.0 [PAGE] — [SEANOE](https://doi.org/10.17882/109081) |
| **DOLPHINFREE** | >400 min wild common dolphins, 2020-22; 275 unedited 1-min files at 512 kHz plus 117 four-channel files at 256-512 kHz; 39.9 GB | Group behaviour notes; ~4,600 whistle contours, ~350 pulsed sounds, 68,000 clicks; no caller ID; some sessions had a net deployed, so filter these | CC BY 4.0; use v3 "improved behavioural data" [FT] — [ESSD](https://doi.org/10.5194/essd-17-4495-2025), [Zenodo v3](https://zenodo.org/records/15681697) |
| Di Nardo 2023, trawler | 98 min 20 s continuous, 192 kHz, one haul, ~6-7 dolphins | Whistles, clicks, bursts, buzzes; one depredation context | Open article [FT] — [Sci Data](https://pmc.ncbi.nlm.nih.gov/articles/PMC10517007/); data licence not confirmed |
| Madeira 2026 | 2.3 GB, 288 kHz, 2022-25, visually confirmed single-species; includes bottlenose, pilot whale and rough-toothed dolphin | Species, group size, behaviour, time, place | CC BY 4.0 [PAGE] — [Zenodo](https://zenodo.org/records/17952229) |
| DCLDE 2011 | 49.8 GB in the bucket [OWN]; 192-480 kHz; bottlenose, common and other dolphins | Whistle contours, with denser 2025 annotations; organisers warn against other uses because equipment differs | Public bucket; licence not found [PAGE] — [overview](https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2011/dclde_2011/DCLDE2011_Overview.md) |
| Korkmaz 2023 | 27 days recorded, summer 2021, 96 kHz, two hydrophones ~200 m from **the same Eilat reef** | Whistle/noise and contour only; processing band 5-20 kHz | Paper says public [FT] — [Frontiers](https://pmc.ncbi.nlm.nih.gov/articles/PMC9909526/); [link](https://csms-acoustic.haifa.ac.il/index.php/s/2UmUoK80Izt0Roe) reset the connection on 19 Dec [OWN] |
| E. Mediterranean clips | 713 common and 222 bottlenose clips, 96 kHz | Species only; only 0.5 s padding | CC BY 4.0 [PAGE] — [Zenodo](https://zenodo.org/records/22649833) |
| Azores clips | 163 bottlenose and 44 Risso's whistles; one day, 96 kHz | Species only; short padding | CC BY 4.0 [PAGE] — [Zenodo](https://zenodo.org/records/23927414) |
| Cooperation experiment | Tables of whistles, echolocation and behaviour for a tagged dyad in noise | Behaviour and tags on each dolphin; tables and example video, not full audio | CC0 [PAGE] — [Zenodo](https://zenodo.org/records/7545977) |
| Watkins | ~2,000 recordings and ~15,000 clips, >60 species | Species, date, place, notes | Personal/academic use [SEC] — [WHOI](https://www.whoi.edu/news-release/historic-marine-mammal-sound-archive-now-available-online); site said "Under Maintenance" 19 Dec [OWN] |
| Orcas, DCLDE 2027 | >225,000 call annotations, 23 locations, 11 years [PAGE] — [NOAA](https://catalog.data.gov/dataset/dclde-2027-killer-whale-orcinus-orca-ecotype-and-other-species-annotations-for-the-de-2027); ~1.6 TB [OWN] | Population; some providers label call type, matriline, buzzes or rasps [FT] — [Sci Data](https://pmc.ncbi.nlm.nih.gov/articles/PMC12229703/) | Public bucket; **paper** is CC BY-NC-ND, data licence not confirmed |
| **Sarasota (SDWD)** | Known individuals; 22 shared non-signature types; NSWA from >=25 and NSWB from >=35 dolphins [ABS] — [Sayigh 2025](https://doi.org/10.1101/2025.04.21.647658) | Caller ID, tags, playbacks | **Not public**: raw-data requests considered by authors [FT statement] — [Frontiers 2022](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2022.923046/full) |

**Feasibility check run in this session [OWN, exploratory]**
- Downloaded only the CC BY Oltremare label zip (287 files). Raw tags: 3,214 W, 233 MW, 514 BPS, 517 ECT, 308 FB, 1,205 NOISE, plus a few typos. Source: [SEANOE](https://doi.org/10.17882/109081)
- Of 3,451 whistle events, only 13 began within 0.2 s of a burst ending (6.7 expected after rotating bursts within each file; max of 500 shuffles = 17). Within 1 s: 48 versus 33.7 (shuffled max 61). Overlaps: 61 versus 61.2.
- So across *all* whistles, tight burst-to-whistle pairing is rare (about 0.4%) and not clearly above chance. This is a useful contrast with 55% for NSW_1, but not a like-for-like comparison: whistles were not split by type, detectors differ, and annotators may have given a merged burst-whistle one label.

### Inferences
**Recommended replicated-discovery route: the burst-whistle compound**
- The new claim must not be "a burst precedes a whistle". That was reported in 2005, 2023 and 2024. A possible new claim is: *one stereotyped whistle contour carries a burst of fixed type and timing, across years and groups, unlike matched whistles*.
- Pre-specify: burst duration, peak pulse rate, gap, and whistle contour. Compare with Blomqvist's 149 ms / 480 pulses/s, which differs from aggressive bursts. A close match would support a play-signal *hypothesis*, not a meaning. Note the overlap between distributions and that detectors may define burst limits differently.
- Steps: (1) blind-label bursts in OpenWhistle; (2) search Oltremare audio for the whistle contour and any compound; (3) test DOLPHINFREE by behaviour, resampling by encounter or day, not whistle; (4) ask Sumbre for the matching video and the 402 labels.
- A different dolphin group lacking the same contour would not refute the signal; it could be group-specific. Pre-define whether "replication" means same contour, or same compound construction with a different contour.
- Clip-only sets with 0.5 s padding cannot test sequences, though some may retain a leading burst.
- The 21 Yosefa-emitted Neo-type whistles show directly that type is not caller. They also matter to the Nana-to-Yosefa and Dana/Neo results.

### Gaps
- DOLPHINFREE's exact minutes per behaviour and usable pulsed-sound timestamps need a 40 GB download. Oltremare has one play session, so play and time are confounded.
- No fully public caller-identified, behaviour-linked whistle+burst audio was found. This is not proof none exists.

## Q4. Prizes, benchmarks, venues and deadlines

### Takeaway
The immediate, realistic target is **DCLDE 2027 at Cornell: abstracts due 14 Feb 2027, with student travel support**. The 2027 Coller Dolittle window has closed, and a passive-recording result would not meet its measured-response criterion anyway.

### Cited Findings
**Coller Dolittle**
- Annual USD 100,000; grand prize is USD 10 million equity or USD 500,000 cash [PAGE] — [official site](https://coller-dolittle-24.sites.tau.ac.il/)
- Criteria: non-invasive; more than one context using the animal's own signals, preferably interactive; and a **measurable response to broadcast signals**. Work must already be done; papers accepted; data public; five-page limit [PAGE] — [official site](https://coller-dolittle-24.sites.tau.ac.il/)
- 2027 deadline conflict: 30 Sep 2026 on the current home page, [31 Aug on an alternate official page](https://coller-dolittle-24.sites.tau.ac.il/home-2-1), and [30 Aug in the foundation release](https://www.jeremycollerfoundation.org/news-and-insights/press-releases/scientists-win-us100-000-in-2026-coller-dolittle-prize) [PAGE]. All have passed. No 2028 call found.
- 2025 winner: Sayigh's team for shared dolphin whistles. 2026 winner: Julie Elie for an 11-category zebra finch call repertoire with playbacks showing that errors follow meaning more than sound alone [PAGE] — [foundation](https://www.jeremycollerfoundation.org/news-and-insights/press-releases/scientists-win-us100-000-in-2026-coller-dolittle-prize)

**Dates in 2027**
| Venue | Deadline | Event |
|---|---|---|
| BioDCASE task proposals | 8 Jan; challenge opens 1 Apr (tentative) | [official call](https://biodcase.github.io/challenge2027/call) [PAGE] |
| Acoustics '27 (ASA/EAA), Brussels | 25 Jan abstracts | 21-25 Jun — [dates](https://acoustics27.com/index.php/important-information/), [home](https://acoustics27.com) [PAGE] |
| **DCLDE 2027, Ithaca NY** | **14 Feb**; decisions 15 Mar | **1-6 Aug** — [details](https://www.dclde.org/event-details) [PAGE] |
| IBAC, Kruger, South Africa | 1 May abstracts and workshop proposals | 26 Sep-1 Oct — [official](https://www.ibac2027.com) [PAGE] |
| European Cetacean Society, Piran | Submission already **closed** | 21-23 Apr; workshops 19-20 Apr — [official](https://www.europeancetaceansociety.eu) [PAGE] |

- DCLDE abstracts are at most 250 words; priority goes to challenge-data users; presenting is in person. Students can compete for an award and seek partial travel/housing support, which needs an advisor letter [PAGE] — [call](https://www.dclde.org/submit-abstracts)
- The DCLDE challenge tasks are orca detection/population, fin whale localisation and density estimation, not whistle meaning [PAGE] — [challenges](https://www.dclde.org/challenges-and-data-sets)
- Society for Marine Mammalogy's next biennial is 11-15 Dec 2028, Portland [SEC] — [SMM](https://www.smmconference.org/past-conferences/). Evolang is spring/summer 2028 in Nijmegen; exact dates not set [SEC] — [Evolang](https://evolang.org/)
- NeurIPS hosted an "AI for non-human animal communication" workshop on 6 Dec 2025 [SEC] — [NeurIPS](https://neurips.cc/virtual/2025/workshop/109586)
- Relevant published venues shown by the work above: *Proc. R. Soc. B*, *Open Mind*, *Bioacoustics*, *JASA*, *Scientific Data*, *R. Soc. Open Science* and *PNAS* [PAGE, examples cited above].

### Inferences
- What "breakthrough" legitimately means has three levels:
  1. **Student-feasible:** a pre-registered pattern that survives recording confounds and replicates in an independent group; or a correction that changes a public dataset's use.
  2. **Strong field result:** the same signal linked to known callers and repeated behavioural contexts.
  3. **Prize-level:** listeners respond differently to controlled playback. "Decoding dolphin language" is not a credible description of levels 1 or 2.
- For DCLDE, submit a methods abstract: a validated burst/whistle compound detector with cross-site tests. State that it is ongoing if results are not final.
- A BioDCASE burst-whistle task could be attractive, but 8 January is probably too soon without a data owner.

### Gaps
- No confirmed VIHAR 2027, Interspecies workshop or NeurIPS 2027 animal-communication dates were found.

## Q5. Evidence needed to claim meaning, and who has it

### Takeaway
Meaning needs caller + context + listener response + controls. OpenWhistle supplies none of those directly. The nearest missing pieces are with Sumbre's team (video), Sayigh/Janik/Tyack's team (known callers and playbacks), and CETI (tag, drone and multi-sensor sperm whale data).

### Cited Findings
- The PNAS critics require detailed behavioural observations and playbacks testing production context, elicited response, and whether changing the signal changes the effect [FT] — [PNAS](https://pmc.ncbi.nlm.nih.gov/articles/PMC13798092/)
- Even in Sarasota, with two well-sampled shared types, NSWA drew mostly negative responses and NSWB varied. The team calls them suggested alarm and query functions, says received level changed response strength, and asks for larger samples [ABS] — [Sayigh 2025](https://doi.org/10.1101/2025.04.21.647658)
- A good design model: 34 drone-filmed playbacks to 17 wild females, combined with long-term behaviour. Available females avoided signals of more coercive males more strongly [ABS] — [Bouchard 2026, PNAS](https://doi.org/10.1073/pnas.2531602123)
- For sperm whales, CETI recorded a birth with audio, drone video and behavioural observation; coda style shifted at key events [ABS] — [Sci Rep 2026](https://doi.org/10.1038/s41598-025-27438-3). This is one event, so it supports association, not general meaning.
- Caller assignment is improving: a three-hydrophone-plus-video method assigned 11 overlapping sperm whale click trains, 882 clicks [ABS, preprint] — [Berkenbaum 2026](https://arxiv.org/abs/2609.12593). An unsupervised whistle separator uses bearing and delays and needs no signature catalogue [ABS, preprint] — [Chen and Diamant](https://arxiv.org/abs/2611.38815)
- WhAM's authors warn that synthetic coda playbacks could have unintended, harmful consequences without better understanding [SEC excerpt] — [WhAM](https://arxiv.org/abs/2512.02206). I found no published coda playback experiment.

### Inferences
**Evidence ladder**
| Claim | Minimum evidence |
|---|---|
| Stereotyped signal | Blind labels; detector audit; repeats across days; not one caller, year or recorder |
| Shared signal | Several verified callers, not whistle type used as caller |
| Context-linked | Repeated independent events; behaviour coded without hearing audio; group/day-level inference |
| Functional | Registered playbacks; matched sound controls; multiple exemplars; controlled received level; blind response scoring |
| Reference or "word" | Function generalises over callers and situations, and arousal, identity and location explanations fail |

**Collaborator requests, narrow enough to answer**
- **Sumbre / de Polavieja (OpenWhistle):** video around 30 blind-selected NSW_1 burst events and 30 matched controls, plus the 402 caller labels. This tests play versus agonistic contexts and is the highest-value request.
- **Sayigh / Janik / Tyack / Jensen / Wells:** does this contour or burst construction occur among the 22 shared Sarasota types? Ask them to score a small blinded set; raw access is by request.
- **Begus / Gero / CETI:** depth, tag placement and simultaneous far-field audio for a pre-listed set of vowel switches. First complete the DSWP mapping hand-check.
- **King / Madsen:** playback design advice, not a first request for unpublished data.
- A student should not independently run playbacks on wild or managed dolphins. It requires an authorised team, permits and animal-ethics approval.

### Gaps
- Willingness to share, current video coverage, and permits were not verified. Nobody was contacted.

## Bottom line for synthesis
1. Lead with the burst-whistle compound, using the 2005 play-fight paper as the competing explanation and starting hypothesis.
2. Use Oltremare then DOLPHINFREE for independent tests; ask Sumbre for video before making a context claim.
3. Keep sperm whale duration-versus-bout as a secondary, small, pre-registered critique. Vowel persistence itself is already reported twice.
4. Target the 14 February DCLDE abstract. Use "stereotyped compound signal replicated across groups" if supported, not "decoded meaning".
