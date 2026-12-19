# Dolphin acoustic communication: what is published, what is open (state: 19 Dec 2026)

Reading-depth tags: **[FULL]** = full text opened (main claims read there); **[ABS]** = abstract only; **[SNIP]** = passages of the paper seen only as search-index excerpts; **[SEC]** = secondary source; **[CODE]** = read the authors' public code; **[WEB]** = authors' own web page.

**Access warning.** The most important paper for novelty, the 2024 bioRxiv preprint, could not be opened (bioRxiv returned HTTP 429 to every attempt; SSRN returned 403). Claims about it rest on its abstract, search excerpts and the authors' released code. Read it, and ideally the revised manuscript, before claiming novelty.

## 1. What has the OpenWhistle team already published or announced?

### Takeaway
The team has already claimed sub-types of signature whistles, non-random transitions between them, a modular network resembling the pod's social structure, "turn-taking" whistle variants, deceased mothers' whistles, and a non-signature whistle preceded by a burst pulse. Their released code suggests real weaknesses: a dataset-wide shuffle as null, no overlap analysis, no caller identity. A revised version is under review at Advanced Science, a PhD thesis was defended on 1 Oct 2026, and video annotation is under way, so behaviour-linked analyses are probably next.

### Cited Findings

**2024 preprint (Mustun et al., "Whistle variability and social acoustic interactions in bottlenose dolphins")**
- Claims: signature whistles vary in contour; unsupervised clustering finds sub-categories; these do not depend on the emitter and are "not random"; pairwise interactions are clustered in a way "similar to that of their social hierarchy"; some sub-categories act as hubs, bridges, or for turn-taking between main categories; dolphins emit signature whistles of deceased mothers; interactions are "dialogue-like". [ABS] — [bioRxiv](https://www.biorxiv.org/content/10.1101/2024.10.15.618471v1)
- 224 h over 115 days from the same 5 dolphins; ARTwarp gave 10 categories: 5 signature whistles and 5 non-signature (NSW_1, 2, 3, 6, 9). [SNIP] — [bioRxiv full text](https://www.biorxiv.org/content/10.1101/2024.10.15.618471v1.full)
- **Burst claim, near verbatim:** "NSW_9 is consistently preceded by a burst-pulse sound independently of the sub-categorization." [SNIP] — [bioRxiv full text](https://www.biorxiv.org/content/10.1101/2024.10.15.618471v1.full)
- "Turn-taking" is defined as the probability that the next whistle belongs to a different main category. It is a category switch, not evidence of a change of caller. [SNIP] — [bioRxiv PDF](https://www.biorxiv.org/content/10.1101/2024.10.15.618471v1.full.pdf); confirmed in code (outbound different-category transitions / all outbound transitions) [CODE] — [Whistle-MarkovModel](https://github.com/fmustun/Whistle-MarkovModel)

**How the sequence analysis works (code commits dated May 2026)**
- First-order Markov network on sub-categories, ~8,500 whistles; next whistle counted if it starts within 5.94 s of the current onset; edges kept at p < 0.05. [CODE] — [README and config](https://github.com/fmustun/Whistle-MarkovModel)
- The default null ("shuffle") permutes whistle labels **across the entire dataset, not within a recording**. A within-recording circular time-shift null is implemented but is not the default. I found no multiple-comparison correction in the scripts. [CODE] — [R/markov_whistle.R](https://github.com/fmustun/Whistle-MarkovModel/blob/master/R/markov_whistle.R)
- If the next whistle overlaps the current one, the code skips it and uses the one after, so overlaps are dropped, not analysed. [CODE] — [R/markov_whistle.R](https://github.com/fmustun/Whistle-MarkovModel/blob/master/R/markov_whistle.R)
- Category names in the code: SW_Neo, Luna, Yosefa, Nikita, Nana, **Dana, Shy**, NSW_3, NSW_6, NSW_9. [CODE] — [R/config.R](https://github.com/fmustun/Whistle-MarkovModel/blob/master/R/config.R)

**Revised version (under review, Advanced Science)**
- New title "...in a Small Pod of Bottlenose Dolphins". The summary says within-individual variability "falls into discrete sub-categories defined by stereotyped, localized frequency modulations"; transitions reveal "a modular communication network that mirrors the pod's social structure"; whistle types matching deceased mothers' signatures "are embedded within their offspring's clusters". [WEB] — [F. Mustun's page](https://fmustun.github.io/)

**OpenWhistle (arXiv 2609.34839 v2, 17 Nov 2026; NeurIPS 2026 spotlight)** [FULL]
- A dataset and benchmark paper. It makes **no new biological claim** about sequences, turn-taking or bursts; it says the data will *enable* work on vocal exchanges, interaction dynamics, temporal drift and vocal development, and cites the 2024 preprint as the example. — [arXiv](https://arxiv.org/abs/2609.34839)
- ~180,000 whistles is an *estimate* (duration-based); 114 h; 33,267 sequences; detections < 6 s apart were merged; 8,354 labelled (7,624 signature in 7 types, 730 non-signature in 3 types). — [arXiv HTML](https://arxiv.org/html/2609.34839)
- Label reliability is modest: two annotators agreed on 82.1% of 84 mutually classifiable whistles (kappa 0.76, 95% CI 0.65-0.86); 73.0% counting uncertain ones. Luna-Nikita made up nearly half the type disagreements; nearly a quarter of Yosefa whistles are predicted as Nana. — [arXiv HTML, App. B and E](https://arxiv.org/html/2609.34839)
- Stated limits: one site, five animals, uneven sampling, a gap in 2022, missed whistles skew quiet (median SNR 2.1 vs 11.5 dB), labels span 5 months. Benchmark success "should not be interpreted as evidence" of meaning. — [arXiv HTML, sec. 9](https://arxiv.org/html/2609.34839)
- Planned: more audio, labels across the five years, and integration of contextual and video data, which "are available at the site". — [arXiv HTML, sec. 8](https://arxiv.org/html/2609.34839)
- Best official scores: 64.7 macro-F1 (10 types), 79.6 mAP detection. Official splits are by recording session. — [arXiv HTML, Table 2](https://arxiv.org/html/2609.34839)

**Dolph2Vec (arXiv 2606.12503, Jun 2026; NeurIPS 2025 workshop)** [FULL]
- 82.0% accuracy on 6 balanced types vs 76.3% for AVES-bio; detection level with BioLingual (67.8 vs 67.6 mAP). — [arXiv](https://arxiv.org/html/2606.12503)
- Codebook units partly specialise by whistle type (mutual information 0.70 vs 0.43 untrained), read as *possible* sub-whistle structure. Shuffling features in time drops accuracy only from 82.0% to 75.1%. Whether units are "building blocks" in sequences (compositionality) is named as future work, not shown. — [arXiv](https://arxiv.org/html/2606.12503)
- Cross-validation here is stratified 5-fold with no mention of grouping by recording, so leakage between folds is possible. — [arXiv, sec. 3.5](https://arxiv.org/html/2606.12503)

**Other activity through December 2026**
- PhD thesis "From Whistles to Communication: Toward a Computational Understanding of Dolphin Acoustic Signals", defended 1 Oct 2026 (Adam, Glotin, Sayigh, Rozenberg on the jury). [WEB] — [Mustun page](https://fmustun.github.io/); [theses.fr record](https://theses.fr/s349442) (no public text found)
- Zooniverse "Dolphin Spotting", launched 3 Feb 2026 to label behaviour in underwater and aerial video so it can be linked to sound; 42,393 subjects and 439,717 classifications, state "paused" when checked. [WEB] — [Zooniverse](https://www.zooniverse.org/projects/sumbredolphin/dolphin-spotting)
- A team member describes current work on acoustic tokenizers, codebook structure and multimodal models relating sound to behaviour. [WEB] — [P. Robin Guerrero](https://veridisyndrome.github.io/)
- The team's own site lists only the three papers above. [WEB] — [Dolphin Team](https://sumbre-lab.github.io/)
- Same site, different group: >50,000 Eilat whistles classified by vessel presence with deep learning (Scientific Reports 2024). [SNIP] — [Nature](https://www.nature.com/articles/s41598-024-56654-6.pdf)

### Inferences
- **Label names were probably changed.** The preprint's NSW_1 and NSW_2 seem to have become SW_Dana and SW_Shy, and the preprint's NSW_3, 6, 9 seem to have become OpenWhistle's NSW_1, 2, 3. OpenWhistle's burst-linked NSW_1 is therefore probably the preprint's NSW_9. Confirm with the authors.
- A dataset-wide shuffle mixes "which animals were around that day" with "which whistle follows which". If recordings differ in composition, related types would look linked with no interaction at all. **Re-testing the modular network with within-recording nulls is new, cheap, and useful whichever way it comes out.** The data exist: labelled recordings have names and times.
- "Independent of the emitter" cannot rest on measured callers: no released material includes caller identity. I could not check how the preprint argues this.
- The team's likely next step is sound plus video. An outside group should compete on method and controls, or collaborate, not race on behaviour.

### Gaps
- Not seen: the preprint's sub-category counts, burst percentages and controls, and evidence for who emitted deceased mothers' whistles.
- The code may differ from the analysis in the preprint or the revision.
- SSRN lists a copy of the 2024 manuscript ([SSRN 5022505](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5022505)); not opened.

## 2. Signature whistles, copying, addressing, shared non-signature types, loops

### Takeaway
Identity coding by contour shape, calling back to a copy of one's own whistle, and long-term stability are well supported. Functions of shared non-signature types, copies of absent animals, and what within-type changes mean are open. OpenWhistle can address form and timing but not function or caller.

### Cited Findings

**Well supported**
- Contour shape carries identity even with voice features removed (playbacks). [ABS] — [Janik et al. 2006, PNAS](https://doi.org/10.1073/pnas.0509918103)
- Wild dolphins call back to a copy of their own signature and not to other whistles. [ABS] — [King & Janik 2013, PNAS](https://doi.org/10.1073/pnas.1304459110)
- Copying is almost exclusively between close associates (mother-calf, allied males) when separated. Copiers **consistently alter some acoustic parameters**, so copies are recognisable as copies. [ABS] — [King et al. 2013, Proc B](https://doi.org/10.1098/rspb.2013.0053)
- Wild groups exchange signature whistles mainly when joining; **no matching or copying was seen in any join**. [ABS] — [Quick & Janik 2012, Proc B](https://doi.org/10.1098/rspb.2011.2537)
- Contours were highly stable over 15 years, but minimum frequency fell 8.8%; males appeared more variable than females. [ABS] — [Ovsyanikova et al. 2025, JASA](https://doi.org/10.1121/10.0036433)
- Mothers raise maximum frequency and widen range with their own calves. [ABS] — [Sayigh et al. 2023, PNAS](https://doi.org/10.1073/pnas.2300262120)
- New in 2026: 34 playbacks to 17 female *T. aduncus*; reproductively available females avoided the whistles of more coercive males more strongly. [ABS] — [Bouchard et al. 2026, PNAS](https://doi.org/10.1073/pnas.2531602123)

**Shared non-signature whistles (Sarasota)**
- 22 shared types so far; NSWA from at least 25 dolphins, NSWB from at least 35. Playback: NSWA mostly negative responses (alarm-like?), NSWB varied (a "query"?). The authors stress varied responses and the need for larger samples; "language-like" is stated as something that *could* follow. Still a preprint as far as I found. [ABS] — [Sayigh et al. 2025, bioRxiv](https://doi.org/10.1101/2025.04.21.647658)
- It won the 2025 Coller Dolittle Prize. [SEC] — [WHOI](https://www.whoi.edu/press-room/news-release/dolphin-award). The 2026 prize went to zebra finch work. [SEC] — [Coller Foundation](https://www.jeremycollerfoundation.org/news-and-insights/press-releases/scientists-win-us100-000-in-2026-coller-dolittle-prize)
- March 2026, by the lead author: at least 20 types, drone-filmed playbacks still under way, functions only possible. Dolphins may copy *absent* animals' whistles, but chance resemblance is **not ruled out**. [WEB] — [The Conversation](https://theconversation.com/how-dolphins-communicate-new-discoveries-from-a-long-term-study-in-sarasota-florida-271276)
- Sharing in captivity was reported earlier: five members of one group shared a stereotyped contour besides their own signatures. [SNIP] — [PLOS ONE 2020](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7244121/)

**Loops and modifications**
- Esch et al. 2009: whistle rate, loop number and loop duration differed between capture-release and undisturbed dolphins, with more loops under stress. Repeats count as loops of one whistle only if **< 0.25 s** apart. One 2022 review knew of no other study of loop number by context. [SEC] — [Frontiers 2022](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2022.923046/full); original [doi:10.1644/08-MAMM-A-069R.1](https://doi.org/10.1644/08-MAMM-A-069R.1)

### Inferences
- The 2021 upsweep (0.77 s between loops) is outside Esch's 0.25 s rule, so many readers would call it a repeated whistle or bout, not a multi-loop whistle. State the definition used.
- "Dolphins produce a dead mother's whistle" is already claimed by the data's authors. The open part is *who* produces it and whether it is a copy, an inherited similar signature, or chance similarity. King et al.'s finding that copies are systematically altered gives a testable prediction: are Dana-type whistles near Neo-type whistles shifted relative to Dana-type elsewhere? The result would be suggestive only, without caller identity.
- Likely still open and possible here: multi-year drift within types for known animals (with hydrophone controls), and whether variants are truly discrete or a continuum. The team claims discrete; I found no independent test.

### Gaps
- Whether any Eilat non-signature type matches a Sarasota type (NSWA, NSWB): no comparison found. This would be notable across populations and subspecies, but needs the Sarasota library (available on request, per OpenWhistle's Table 1).
- No 2026 paper with the drone playback results found.

## 3. Burst pulses and click trains: discrete timing types?

### Takeaway
"No one has classified burst pulses by timing" is **false**: it has been done in bottlenose dolphins by repetition rate, and stereotyped timing patterns are published in at least three other small odontocetes. I found no test of coda-like, discrete *internal rhythm* types in bottlenose burst pulses, and no large-sample test with rhythm nulls. That narrower question looks open.

### Cited Findings

**Bottlenose dolphins**
- 930 pulsed signals, wild, Portugal: repetition rate best separates types; 93.5% matched traditional classes; clustering gave two main types split into five groups. The authors note both gradation and statistically distinct classes. They used mean rate/ICI per signal, not the pattern of intervals within it. [FULL, skimmed] — [Luis et al. 2016, PLOS ONE](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4934784/)
- 9,572 burst-pulse sounds from Burrunan dolphins in four classes (barks 71.74%), by spectral and aural class and not ICI pattern. [FULL, skimmed] — [Crittenden et al. 2025, R Soc Open Sci](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12395443/)
- Bray calls (gulp, grunt, squeak): 13 sequence types at two Italian sites, 2 shared; first-order Markov transitions are non-uniform. [FULL, skimmed] — [Pace et al. 2022, Biology](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8945472/). In Scotland bray calls correlate with feeding. [ABS] — [Janik 2000](https://doi.org/10.1098/rspb.2000.1091)
- Two working dolphins made "click packets": 2-10 clicks, ICI 7-117 ms, then 223-983 ms silence. The authors suggest a **sonar** function. [ABS] — [Ridgway et al. 2018](https://doi.org/10.1242/bio.031625)
- Automatic sorting of 1,277 pulsed sounds into click trains, burst pulses and buzzes by SNR and ICI, with open data. [ABS] — [Screpanti et al. 2025, PLOS ONE](https://doi.org/10.1371/journal.pone.0336419)
- A South Alabama dissertation defines burst-pulse subtypes by how click rate changes through the train and links them to positive contexts. [SNIP] — [thesis](https://jagworks.southalabama.edu/theses_diss/255/)

**Other species: discrete timing patterns already published**
- Northern right whale dolphin (does not appear to whistle): burst pulses always in series of 6-18; **eight unique, stereotyped, repeated series**; repeated series vary less in timing than burst pulses overall. [ABS] — [Rankin et al. 2007, JASA](https://doi.org/10.1121/1.2404919)
- Heaviside's dolphin: temporally patterned burst pulses in six categories, mostly < 20 ms between segments, linked to leaps, tail slaps, possible mating. Categories set by visual inspection. [FULL, skimmed] — [Martin et al. 2019](https://repository.up.ac.za/server/api/core/bitstreams/9840a940-7092-4895-822d-9951d00de5c7/content)
- **Franciscana, Sept 2025: the closest to "dolphin codas".** 152 sequences, 109 click packets, common patterns 2c (30), 2c+1 (15), 3c (11), 3c+1 (11); ICI 2.21-35.15 ms; explicitly likened to sperm whale codas. Small sample, visual classification; the method follows earlier rough-toothed dolphin work (Rankin et al. 2015). [FULL, skimmed] — [Frontiers Mar Sci](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2025.1641888/full)
- Harbour porpoise, 96 h of tags: at least two broad categories of high-rate social click trains, possibly coded by repetition rate, in bouts with nearby animals. [ABS] — [Sorensen et al. 2018, Sci Rep](https://doi.org/10.1038/s41598-018-28022-8)
- Guiana dolphin: four burst-pulse categories; click repetition rate the best separator. [SNIP] — [2022 study](https://agris.fao.org/search/en/providers/122535/records/65df93e67c7033e84bee2980)
- 2024 review: for common bottlenose dolphins only isochronous rhythm is listed for bray/buzz and buzz bouts; both isochronous and heterochronous for bray calls and whistle/buzz bouts. Calls cetaceans the "next frontier" for rhythm. [FULL, skimmed] — [Hersh et al. 2024, PNAS](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11194516/)

**Whistle-burst combinations**
- Mixed emissions are context-linked in 7 captive dolphins (479 events): burst+whistle+click with sexual, burst+whistle with solitary play, click+whistle with affiliative behaviour. [ABS] — [Gallo et al. 2023](https://doi.org/10.1007/s00114-023-01884-3)
- Synchronised whistle/buzz, bray/buzz and buzz bouts in aggression among Bahamas bottlenose dolphins. [SNIP] — [Herzing 2015](https://www.animalbehaviorandcognition.org/uploads/journals/5/02.Herzing_FINAL.pdf)
- A *specific* whistle type preceded by a burst: the Eilat team (section 1).

**Recording limits**
- Burst pulses of spinner and Atlantic spotted dolphins are predominantly ultrasonic, often with little or no energy below 20 kHz. [ABS] — [Lammers et al. 2003, JASA](https://doi.org/10.1121/1.1596173)

### Inferences
- Defensible novelty: "first large-scale, automated test of whether bottlenose burst pulses and click packets fall into discrete *within-burst* timing types, against shuffled and smooth-ICI nulls". Not defensible: "first timing-based classification" or "first coda-like patterns in a dolphin".
- A finder that requires smooth gaps would miss exactly the 2+1 and 3+1 patterns seen in the franciscana. A search for short packets (2-10 clicks, 2-120 ms gaps) is the direct next step, with echolocation and surface echoes as the main alternatives. Echoes can fake regular doublets.
- Audio sampled at 96 kHz holds energy only to 48 kHz, so many ultrasonic bursts will be faint or missing. Whistle-free audio was also removed, so any burst rate is "near whistles" only.
- For the burst-first whistle, open questions are timing stability, whether the burst is a fixed part of the call, whether burst type predicts anything about the following whistle, and replication across years and hydrophones.

### Gaps
- I found no paper reporting rhythm-type tests within bottlenose burst pulses. One search pass per topic, so treat as "not found", not proven absent. Not opened: "Dolphin self-talk" (2024, a solitary Baltic dolphin with rhythmic burst bouts), which is a must-check ([link](https://www.tandfonline.com/doi/full/10.1080/09524622.2024.2422092)).

## 4. Combinatoriality, syntax, turn-taking and overlap; criticism of "language" claims

### Takeaway
Non-random order in dolphin whistles has been published since at least 2012, so order effects alone are not new. Overlap was tested experimentally in 2026 with five captive dolphins. I found no evidence in dolphins that a combination means something different from its parts.

### Cited Findings
- Correlations reach back 2 whistles (global randomisation) or 4 (local randomisation); the paper itself describes "intense debate" over Zipf's law, with the die-rolling objection central. [ABS] — [Ferrer-i-Cancho & McCowan 2012](https://arxiv.org/abs/1205.0321)
- **Overlap (Sept 2026):** playbacks of a separated dolphin's signature to its group-mates (five captive dolphins in the study); overlap exceeded chance and did not differ between regular and irregular playback timing, which points to fast reaction, not prediction. [SNIP] — [Terada et al. 2026, Animal Behaviour 239](https://doi.org/10.1016/j.anbehav.2026.123680)
- Captive exchanges: replies with a different whistle mostly come within 1 s; the same animal rarely repeats within 1 s. [ABS] — [Nakahara & Miyazaki 2011](https://doi.org/10.1007/s10164-010-0259-4)
- Allied males match tempo and sometimes synchronise threat "pops". [ABS] — [Moore et al. 2020, Proc B](https://doi.org/10.1098/rspb.2019.2944)
- Denser social clustering goes with *lower* whistle repertoire diversity in wild groups. [ABS] — [Austin & May-Collado 2026, iScience](https://doi.org/10.1016/j.isci.2026.117954)
- In an Aegean study of 986 whistles, social clusters were no more modular than chance, yet whistle structure differed between the two largest. [FULL, machine-summarised] — [Tintore et al. 2026, Frontiers](https://www.frontiersin.org/journals/mammal-science/articles/10.3389/fmamm.2026.1966731/full)
- Linguists' criticism: a Zipf-like distribution also appears in processes carrying no information, so it is weak evidence of language. [SNIP] — [Language Log](https://languagelog.ldc.upenn.edu/nll/?p=73012)

### Inferences
- The 1 s rule (Nakahara & Miyazaki) gives a caller-free proxy: fast switches between types are probably different animals, slow repeats the same one. The known Nana-to-Yosefa gap (0.21 s) fits a reply or overlap, but the two types' similarity makes mislabelling a serious rival explanation.
- Still open with this data: overlap rate against within-recording time-shift nulls in free-moving animals; whether the gain from two whistles back survives session effects; whether a whistle's *variant* predicts the next whistle after controlling for recording. The last directly tests the team's main claim.
- Combinatorial *meaning* cannot be tested without behaviour or playback.

### Gaps
- Full papers on overlap and on Zipf criticism were not read; a separate peer-reviewed critique of Sayigh et al. 2025 was not found.

## 5. DolphinGemma, Wild Dolphin Project and other AI efforts

### Takeaway
DolphinGemma's launch showed generated spectrograms but no metrics, and I found no later paper evaluating it. Other AI work shows better detection and classification, not meaning.

### Cited Findings
- DolphinGemma: ~400M-parameter audio-in/audio-out model with SoundStream tokens, trained on Atlantic spotted dolphins only. **The announcement gives no quantitative result.** An open release was planned for summer 2025. [WEB] — [Google](https://blog.google/innovation-and-ai/products/dolphingemma/)
- CHAT is meant to build a small shared vocabulary of synthetic whistles, not to decode natural signals. [WEB] — [Google](https://blog.google/innovation-and-ai/products/dolphingemma/)
- A "74% accuracy" figure circulates on a company blog; I found no primary source. Do not cite it as fact. [SEC] — [Smallest.ai](https://smallest.ai/blog/dolphingemma-googles-ai-tries-to-understand-the-language-of-dolphins)
- Wild Dolphin Project and Georgia Tech, Sept 2026: multiple sequence alignment on 58 adult-aggression and 96 juvenile-play snippets, showing shared motifs such as synchronised burst pulses. Juvenile calls align less tightly. The authors say their metrics **do not measure biological meaning**; compositional rules and bottlenose data are named as future work. The adult set comes from 2 sessions, so session effects are possible. [FULL] — [Kohlsdorf et al., arXiv 2609.08795](https://arxiv.org/abs/2609.08795)
- TRIDENT (Oct 2026): one detector for clicks, buzzes and burst pulses in snapping-shrimp noise, beating baselines. Possibly useful in place of a home-made click finder. [ABS] — [arXiv 2610.35641](https://arxiv.org/abs/2610.35641)
- Unsupervised separation of whistles by *source direction* in a pod of ~10 (Nov 2026), using bearing and arrival-time differences. [ABS] — [arXiv 2611.38815](https://arxiv.org/abs/2611.38815)

### Inferences
- Caller separation by arrival time is now practical, but needs synchronised hydrophones. OpenWhistle has three at the site yet releases mostly single-channel clips; the few 2023-24 moments on two hydrophones could serve as a small pilot. Asking the authors for synchronised multichannel audio may be the most valuable single request.

### Gaps
- No Hugging Face model card for DolphinGemma found (one API search); release status unverified.

## Summary map: new or not?

| Idea | Status |
|---|---|
| Signature sub-types exist; transitions non-random; turn-taking variants | Claimed by the team. A re-test with within-recording nulls looks new |
| Deceased mother's whistle present | Claimed. Copy vs similar signature vs chance is open |
| A whistle type preceded by a burst | Claimed. Internal structure, stability and replication open |
| Whistle order is non-random | Published 2012 |
| Overlap above chance | Shown with playback, 5 captive dolphins, 2026. Untested here as far as I found |
| Burst pulses grouped by click rate | Published 2016 |
| Discrete rhythm patterns in pulsed sounds | Published in right whale dolphin, Heaviside's, franciscana. Not found for bottlenose |
| Long-term drift | Published over 15 years in *T. aduncus*. Dense 5-year series of known animals looks new; hydrophone confound |
| Shared types between Eilat and Sarasota | No comparison found |
| Meaning, reference, syntax with meaning | Cannot be shown with this data alone |
