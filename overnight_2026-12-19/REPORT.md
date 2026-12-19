# One repeated dolphin call is worth following up

**The best lead is a repeated burst-whistle call at Dolphin Reef, Eilat.** It looks like a whistle with two short bursts of rapid clicks on top, about a third of a second apart. In the labelled recordings, an AI reading pictures blind found the full form on **at least 29 dates, in 36 recordings**, from November 2019 to March 2020 (note 18). It also appears in unlabelled audio dated 2021 and 2023. **It is probably not a new call.** The dataset's own authors show what looks like the same double burst in a [2024 preprint figure](https://www.biorxiv.org/content/10.1101/2024.10.15.618471v1.full.pdf), though their text mentions only "a burst-pulse sound" (note 16). Its second half also resembles a [2005 play-fight signal](https://www.aquaticmammalsjournal.org/article/vol-31-iss-2-blomqvist/) *(abstract only)* from a captive group in Sweden. Who makes it, how many dolphins make it, and why are all unknown. **Next: have a dolphin acoustician rate the blind pictures, read the 2005 paper by hand, and send the OpenWhistle lab one short list of questions.** A careful, measured description of this call is a realistic student result. Decoding meaning is not possible with these data. Language models did not change that: a 27-billion-parameter model predicted whistles about as well as careful counting.

**Read this first.** All the local results below came from AI analysis in one night. The AI wrote the code, ran the tests and rated the pictures. No person has checked the ratings. Nothing local is peer reviewed. "Note 15" means a local research note, not a publication. Papers marked *(abstract only)* were not read in full.

**Words used here**
- **Whistle type:** a whistle shape. Some types carry a dolphin's name, such as "Neo type". That names the shape. It does not say who called.
- **NSW_1:** OpenWhistle's label for a falling whistle that is not a signature ("name-like") whistle.
- **Burst:** clicks so fast they sound like a buzz.
- **By chance:** what you would see with no real effect, usually found by shuffling the data.
- **p-value:** how often chance alone would give a result at least this strong.
- **Held-out data:** data set aside, then used to check a pattern found elsewhere.
- **Active spell:** a stretch of whistling with no pause over 10 seconds.
- **Ranges in brackets** are 95% intervals: plausible values given the sample.

## What a breakthrough can mean here

There are three levels (note 04). **Public data can support only the first.**

1. **Student result:** a pattern that survives recording checks and repeats in separate data, or a correction that changes how a dataset is used.
2. **Strong field result:** the same signal tied to known callers and repeated behaviour. This needs the lab's data.
3. **Prize level:** animals respond differently to controlled playback. This needs an authorised team and permits.

Three data limits decide most of this.

- **No caller or behaviour information in the release.** The labelled set has recording names. The unlabelled clips give only year, hydrophone, and start and end times, with no session ID.
- **The audio was pre-selected.** Whistle-free audio was removed, and the detector works in 0.4 s steps ([OpenWhistle paper](https://arxiv.org/abs/2609.34839)). Fast replies and quiet periods are partly invisible.
- **It is one site and one small group.** In 2019-20 there were five known dolphins: four residents and a visitor, Yosefa, who is a different species (*Tursiops aduncus*). The release does not say who was present in 2021-24. Nothing here describes dolphins in general.

## The lead: one call, on at least 29 dates

**How often it appears**

Most NSW_1 clips are cut too short to show what came before the fall. Only 128 of 547 separate whistles could be tested (note 18).

| What the pictures show | Testable NSW_1 (128 whistles, 41 dates, 62 recordings) | Other whistle types (117) |
|---|---|---|
| Both bursts | 100 (78%, range 68-86%) | 3 |
| Full form: both bursts, the dip between them, the fall | 64 (50%, range 38-61%) | 1 |

- **These shares are probably too high for all NSW_1 whistles.** Testable ones have longer labels, perhaps because the annotator saw the bursts. If no untestable whistle had the full form, its share would be 12%.
- **A search of the 114 unlabelled hours found 229 full calls in 103 clips.** About 10 to 23 would be expected by chance, depending on the shuffle. The 23 comes from a reviewer's rerun, saved in `round3_review/c.log`. The 229 often come several to a clip, so they are not independent events.
- **By audio date:** 9 calls in 2019, 51 in 2020, 145 in 2021 and 24 in 2023. The 2019 and 2020 audio may come from one winter, so this could be three periods, not four. The calls come from at least four recordings in 2021 and two in 2023 (note 18). None turned up in 5.4 hours from 2024 (note 15).
- **A harder blind picture test held up.** The AI knew what the call looks like, but not which picture was which. It rated 54 of 60 randomly drawn calls as clear. It also rated 22 of 60 burst pairs the search had rejected as clear calls. So 229 is an undercount (note 18).

**What it looks like** (note 15)
- The two bursts start about 327 ms apart (middle half 310-348 ms), in 198 cleanly measured calls.
- The order is burst, dip, second burst, then the falling NSW_1 whistle.
- **The best reading is one continuous whistle with bursts on top, but this is not proven.** The whistle is clearly traced through the second burst in 89 of 222 calls. Most others show only weak signs.
- It can repeat quickly. The middle gap between calls in one clip is 1.5 seconds. Of 126 gaps, 82 fall between 0.9 and 2 seconds, centred on 1.4.

**What weakens it**
- **The one pre-set test of the second search did not single out this timing.** Across all bursts, the strongest spacing was 120-160 ms. The 320-360 ms peak needed two later choices: keeping only bursts of 80 ms or more, and ignoring spacings under 150 ms.
- **The second search was not blind to the answer.** It knew the target timing, used whistle templates partly learned from half the data, and looked for parts in a set order. It also searched the same audio as the first.
- **The timing is regular but not special.** Its spread is 0.095 of the average. Loop timing is similar in Neo-type (0.08) and Luna-type (0.11) whistles, after removing outliers.
- **Echo and exact replay look unlikely, but the check was limited.** It compared burst waveforms in the 123 loudest calls only.
- **One caller is not shown.** In seven calls readable on two hydrophones, bursts and whistle arrived from the same direction to within about 5 ms. Several of those calls came close together in time. Two animals close together would look the same.
- **It was not found in a second group.** A search of 24 hours from [Oltremare, Italy](https://doi.org/10.17882/109081) found no match. That search caught only 18% of human-labelled bursts, so it could miss rare calls (note 09).

**What is already published** (notes 16, 17)

| Part | Status |
|---|---|
| A burst comes before this whistle | Reported by [Mustun et al. 2024](https://www.biorxiv.org/content/10.1101/2024.10.15.618471v1.full.pdf) as type NSW_9. That is very likely OpenWhistle's NSW_1, but the authors have not confirmed it |
| Two bursts come before it | Visible in their Supplementary Figure 4 (p. 32), not described. Two readings of the figure gave spacings of about 0.26-0.32 s and 0.29-0.34 s |
| A short burst then a whistle, in bottlenose dolphins | Reported by [Blomqvist et al. 2005](https://www.aquaticmammalsjournal.org/article/vol-31-iss-2-blomqvist/) *(abstract only)* |
| The full order, the timing, and the spread over dates and years | No earlier description found. Confidence is moderate at best |

The 2005 signal was a short burst followed by a 410 ms whistle, falling on average from 13.0 to 10.1 kHz. Its bursts came in two groups: about 59 pulses per second (average 154 ms long) and 502 per second (average 149 ms). Bursts in this call run at about 200-235 per second, between the two (note 09). The 2005 bursts did not differ significantly from matching bursts in adult fights, so a burst alone does not mark play. The abstract mentions no second burst.

If one of the five whistle shapes in that paper matches, the story becomes "a similar signal in two unrelated groups". That could be more interesting than a new call. It still would not show that this call means play.

**Safe wording today:** "We quantify a burst-associated whistle first reported by Mustun et al. (2024). By AI reading of spectrograms, the full form occurs on at least 29 dates in 2019-20, and also in audio dated 2021 and 2023. We did not find an earlier written description of the full form."

## Every experiment: one good lead, several modest results, many failures

Verdicts: **holds** (survived the checks run so far), **weakened**, **no effect**, **untestable**. "Pre-set" means the test was fixed before looking. Note 13 came from a separate analysis session on the same date.

| Question | Verdict | Main number | Biggest caveat | Note |
|---|---|---|---|---|
| **The burst-whistle call** | | | | |
| Does the full call occur more than chance? | **Holds** | 229 found, about 10 to 23 expected | Calls cluster together, so they are not independent; AI-built and AI-rated | 15 |
| Is it more than a few occasions? | **Holds** | At least 29 dates, 36 recordings | Says nothing about how many dolphins | 18 |
| How many NSW_1 whistles have it? | **Holds** for testable ones | Both bursts 78%; full form 50%; other types 3% and 1% | Only 23% could be tested; floor for the full form is 12% | 18 |
| Do the found calls look right? (harder blind test) | **Holds** | 54 of 60 clear | So were 22 of 60 rejected burst pairs: the search misses calls | 18 |
| Does the call repeat like a signature whistle? | **Untestable** | 21% of full calls have another confirmed one 1-10 s away | A floor: most neighbours could not be checked | 18 |
| Do all burst spacings single out 330 ms? (pre-set) | **Weakened; pre-set test failed** | Strongest peak 120-160 ms | The 320-360 ms peak needs two choices made later | 15 |
| Is NSW_1 linked to a burst in each year? | **Holds** for 2019, 2020, 2021, 2023 | 35-45% linked, against 9-14% at shifted times in the same clips | Missed the pre-set "5 times" mark (got 3.2-3.8). 2024 had one match, so untestable | 09 |
| Is the burst itself a distinct type? | **Weakened; one pre-set test failed** | Duration spread 0.35 of other bursts; pulse-rate spread 0.86 | Timing and length are steady, pulse rate is not | 09 |
| Is it in the Oltremare dolphins? | **No effect; pre-set test failed** | 7 of 86 similar whistles had a burst, 2.7 expected, p = 0.056 | A second test passed on numbers (12 against 3.0) but pictures showed pool echo | 09 |
| Does burst length or rate look like play or aggression? | **Untestable** | 180 ms; about 200-235 pulses/s | No behaviour data; 2005 paper read only as an abstract | 09, 16 |
| **Clicks and bursts** | | | | |
| Are there coda-like click rhythms? | **No effect** | Groups of 3-5 clicks match 1.00-1.09 times as often as chance | Types in under about 5% of groups could be missed | 05 |
| Do clicks come at distinct speeds? | **Holds**: two main speeds | Gaps near 4 ms and 55 ms | The range between is partly filled; a third speed is not supported | 05 |
| Are detected click series real clicks? | **Holds** | 30 of 30 looked real; 0 of 15 decoys did | One AI rater | 05 |
| Is the earlier click list clean? | **Weakened** | 1,574 of 9,874 series (16%) are likely electrical buzz | Corrected counts: 4,188 trains, 4,112 bursts | Plan |
| Do bursts start less often during whistles? | **Holds under one measure; sensitive to the whistle threshold** | 0.85 of chance (0.79-0.90); 0.99 for bursts we added at random times | The measure (a whistle present 60 ms before) was chosen after the first results. With a looser threshold the effect vanishes (0.99) | 05, 12 |
| Same question at Oltremare (pre-set) | **Untestable** | 19 overlaps, 16-17 expected | About 8% chance of seeing a true 17% drop | 12 |
| **Whistle timing, order and copying** | | | | |
| Does a different type follow at 0.5-1 s? (pre-set) | **Weakened; dropped as a lead** | 240 against 148 (1.62 times) | 1.38 without the Dana type, and no special time window | 06, 08 |
| Do whistles of one type overlap through copying? | **No effect; claim withdrawn** | 0 of 100 sampled overlaps had two whistles at once | A pre-set detector test still showed an excess (1.62 times), but blind rating showed false alarms. About 2% of all 460 pairs held two sounds. Dolphins may still match elsewhere | 13, 14 |
| Do different types avoid overlapping? | **Untestable** | 200 overlaps, 177 expected | Label ends are unreliable | 06 |
| Did shuffling across the whole dataset create false type-to-type links? (pre-set) | **No effect**: our suspicion was mostly wrong | False links in 2.4% of 1,000 simulated datasets | That shuffle is safe partly because it is insensitive | 10 |
| Do Neo and Dana types sit together? | **Holds** | Neo to Dana: 89 against about 46 (1.95 times) | They share active spells. Within spells, with repeats kept, it shrinks to 1.12. No fixed order | 10 |
| Does Yosefa type follow Nana type? | **Weakened** | 45 cases, 2.27 times chance | Label confusion alone can create it | 10 |
| Is there a sub-type network? | **Weakened** | 479 links; 264-396 with no interaction | Links between different types show no excess (203 against 203-298) | 10 |
| Is there a fixed direction between types? | **No effect** | 0 of 39 pairs passed | Neo to Dana leans 57% | 10 |
| How far back does order matter? | **Holds, small** | +0.13 bits one whistle back, +0.07 two back | Used raw labels, which count some sounds twice | 13, 07 |
| Do successive whistles come from different places? (pre-set) | **Not shown; pre-set test negative** | 2 of 397; about 1.5% (0-4%) after correcting for the strict limit | Same direction is not same animal | 11 |
| Can two hydrophones measure direction? | **Holds** | 894 pairs, 3.8 h; typical error 0.57 ms | Hydrophone positions are unknown | 11 |
| Two-hydrophone test of replies or overlaps | **Untestable** | About 12 convincing cases | Too few; rated without blinding | 11 |
| **Whistle shape** | | | | |
| Do whistles shift in pitch or length with context? | **No effect** | 0 of 160 tests repeated | End-pitch shifts under about 1 semitone could be missed | 06 |
| Does sub-type choice shift between repeats and switches? | **Weakened** | Combined p = 0.003 | Small, and not shown in held-out data | 13 |
| Do close neighbours of one type share the same sub-type? | **Holds, modestly** | 44% at 0.25-1 s, 11 points above shuffled | One animal repeating explains it. Contours were 15% closer but missed the strict held-out mark | 06 |
| Do some types get faster replies? | **No effect** shown | Luna to Yosefa: 0.75 s against 1.55 s, p = 0.012 | Many pairs were tested, so this could be luck | 13 |
| Do different types move toward each other? | **No effect** | 0.00 semitones (232 pairs) | One hint traced to the cut between whistles | 06 |
| Is there a musical rhythm? | **No effect** | 0 of 32 ratio tests repeated | Label ends are unreliable | 06 |
| Do whistles drift over four months? | **No effect** | 0 of 105 tests repeated | Slow drift is not excluded | 06 |
| Do types share building blocks? | **Weakened** | 17 shared pieces, 12.3 expected | Pieces are not discrete, so this is no alphabet | 13 |
| Does the whistle mix change after 2020? | **Holds; cause untestable** | Rising whistles: 27% in 2019-20, 87% in 2021 | Site, season, animals and equipment are mixed together | 13 |
| **Language models** | | | | |
| Do models predict the next whistle better than a trigram? (pre-set) | **Holds, very small** | Small transformer 0.024 bits; Qwen 27B 0.062 | The best counting model does about as well as Qwen | 07 |
| Has a GPT learned order from 114 hours? | **Weakened** | Beats a trigram by 0.217 bits, but scrambling order costs only 0.015 | Mostly learns what is around | 07 |
| Does it carry over to an unseen year? | **Weakened** | Beats counting in 2023 and 2024; loses by 0.23 bits in 2021 | Five time blocks per year | 07 |
| Does pretraining help on labelled data? | **Holds, but not through order** | 0.074 bits | Order-shuffled pretraining helps as much | 07 |
| Does model surprise flag hidden events? | **No effect** | Near chance after controls | Bursts tested on labelled whistles only | 07 |

The authors had already reported whistles of dead mothers ([preprint](https://www.biorxiv.org/content/10.1101/2024.10.15.618471v1) *(abstract only for this claim)*). Dana, Neo's mother, died in 2013 (note 00). So some other animal makes the Dana-type whistle, unless a recording was played. Which animal is not known.

**Pre-set tests or marks that failed:** singling out 330 ms across all bursts (15); the "5 times" mark, the pulse-rate spread test and the Oltremare shape test (09); different-place whistles (11); burst avoidance at Oltremare, which was too small to judge (12); and the shape, rhythm and drift families (06). Two pre-set tests passed but misled: the 0.5-1 s timing test (08) and the overlap detector (14).

Many hundreds of tests were run, and note 10 alone counts about 9,500 link and direction checks. Some small p-values will be luck. Trust the results that repeat, not single p-values.

## Language models do about as well as careful counting

Each model guessed the next whistle type among ten, on 6,787 whistles (note 07). **Bits** measure how surprised a model is by the next whistle.

| Model | Bits (lower is better) | Correct |
|---|---|---|
| How common each type is | 2.587 | 33.1% |
| Repeat the last type | 2.157 | 55.9% |
| Bigram (last type) | 2.035 | 57.2% |
| Trigram (last two types) | 1.970 | 58.4% |
| Small transformer | 1.946 | 58.6% |
| Hidden Markov model, about 130 parameters | 1.926 | 58.8% |
| **Counts plus "recently heard types"** | **1.916** | **59.2%** |
| **Qwen 27B, shown training examples** | **1.907** | **59.3%** |
| LSTM (small neural network) | 1.899 | 59.5% |
| Qwen 27B, no examples | 2.391 | 50.4% |

- **Qwen beats the trigram by 0.062 bits (0.046-0.079).** It is about as good as the best counting model: 0.009 bits better, with a range from 0.004 worse to 0.023 better.
- **One adjusted version does edge ahead.** After tuning how confident its guesses are, Qwen beats the counting model by 0.015 bits (0.003-0.029). That held for one of the two letter codes tried. With the other, the gap was 0.002 bits, which is no clear difference (log: `pilots_llm/out/an_b.txt`).
- **Much of Qwen's edge is not about order.** When whistles were shuffled within each recording, its lead over the trigram grew to 0.198 bits.
- **Useful memory is short,** about 3-5 whistles.
- **Silence helps more than size.** Adding gap lengths improved the small transformer by 0.103 bits.
- **Generated sequences copy simple statistics.** Shown one real and one generated sequence, a classifier would pick the real one about 62% of the time. Guessing gives 50%.

One modified Qwen at reduced precision and one prompt format were tried, so other models may differ. Good prediction is not evidence of meaning. Google's [DolphinGemma announcement](https://blog.google/innovation-and-ai/products/dolphingemma/) gave no performance numbers, and no released weights were found (notes 01, 03).

**The practical rule:** any claim of whistle "grammar" should first beat that counting model.

## What to do now: eleven methods worth the effort

The order weighs three things: the chance of a real finding, how well the data support it, and novelty. Ranks are judgements. "Nov." is novelty and "Feas." is feasibility. The other 38 methods, including those that need lab data, are in the appendix.

| # | Method | Nov. | Feas. | What it needs | What result would count | Status and notes |
|---|---|---|---|---|---|---|
| 1 | Expert check and measured description of the burst-whistle call | Med | High | A dolphin acoustician for the round 4 blind sheets; the 2005 paper read by hand | Ratings pass a mark set in advance; no earlier full description | Best lead. Date count and harder AI picture test are done (15, 16, 18) |
| 2 | Look for the call in other recordings | High | Med | A finder tested on calls we add ourselves. Try the [2021 Eilat recordings](https://pmc.ncbi.nlm.nih.gov/articles/PMC9909526/), then [DOLPHINFREE](https://doi.org/10.5194/essd-17-4495-2025) | Same shape and spacing above decoys, counted by day or encounter | The Eilat paper opens, but its separate data link failed twice. It is the same reef, so it tests equipment, not a new group. DOLPHINFREE is a different species (04, 17) |
| 3 | Use paired hydrophones as a "ruler" for recording effects | High | High | The 894 pairs already found | A list of features that stay the same on both hydrophones | Useful even if nothing else works (02, 03, 11) |
| 4 | Background-only and harder-split checks | Med | High | Whistle-free clip edges; splits by recording and year | Type or year can, or cannot, be guessed without any whistle | Do this before trusting any AI sound feature (02, 03) |
| 5 | Are sub-types separate groups or a smooth range? | Med | High | Joined labels; contours measured two ways | Groups repeat in held-out recordings and beat a smooth model | Independent check of a claim by the authors (01) |
| 6 | Where the burst call falls within an active spell | Med | Med | Dated full calls from the labelled set; several ways to cut spells | A start or end preference at every cut-off | Like whale "ornaments" (02) |
| 7 | Loop tests: is the last loop longer? | Med | Med | Cut pieces rejoined first | Same effect in separate files and after loudness checks | Best target is the 2021 upsweep (01, 02) |
| 8 | Trace contours, then cluster unnamed whistles | Med | Med | A signal-strength cut-off; a blind human check | A type appears in two years or on both hydrophones, and survives different tools | Partly done (03, 13) |
| 9 | Signature-style repeat test (SIGID) on unnamed types | Med | Med | Clusters from method 8; a simulation of the clip-cutting rule | Repeats 1-10 s apart, above that simulation | Clip cutting may hide long gaps (02, 07) |
| 10 | A small hand-labelled click and burst detector, like [TRIDENT](https://arxiv.org/abs/2610.35641) | Med | Med | A few hundred hand labels across years | Stable accuracy in each year and hydrophone | Would help methods 1, 2 and 6 (03) |
| 11 | Smooth drift between repeats ("rubato") | Med | Med | Joined labels; a loudness control | Drift beyond type and recording averages | Note 06 found short-lived similarity only |

## Sperm whales: good data, crowded field

**The main public files are small and heavily reused.** They include [8,719 Dominica codas](https://pmc.ncbi.nlm.nih.gov/articles/PMC11076547/) as click timings and [1,501 audio clips](https://huggingface.co/datasets/orrp/DSWP), about 45 minutes. The audio page lists the recorders used, but not which one made each clip. A coda is a short click pattern, and a bout is one stretch of codas. Several teams re-analysed the same Dominica material in 2026 (note 04).

**Obvious ideas are taken**
- "Vowels persist through a bout" has been reported twice, by [Munim](https://www.munimtech.com/research/sperm-whale-coda-vowels-persist-through-bouts) and in a [student repository](https://github.com/ariksal/sperm-whale-coda-analysis). Both are unreviewed and used AI help. They also use the same authors' public vowel labels, so they are not fully independent.
- [Cordivari's preprint](https://doi.org/10.32942/X2F100) already re-tested timing claims. Within-whale drift survived. Cross-whale matching was fully reproduced by a no-interaction model. It is not peer reviewed.
- [Rendell and colleagues in PNAS](https://pmc.ncbi.nlm.nih.gov/articles/PMC13798092/) accept that structure exists. They want much stronger evidence before anyone claims that subtle click differences have a function. It is an argued opinion, with no new data.

**What is still open**
1. **Coda length.** The [2026 vowel paper](https://doi.org/10.1098/rspb.2025.2994) reports longer a-codas, but its main test used four whales. Earlier local work found a gap of about 130 ms overall and only about 17 ms at fast switches. That rests on 34 switches (note 00). It can be a careful critique, not a discovery.
2. **Mediterranean codas.** There are 5,291 codas in a [2026 paper](https://doi.org/10.1098/rspb.2026.0165) *(abstract only)*. The [public file](https://osf.io/nu4m5/) has dates and click timings, but no caller and no time within the recording. It can support dialect questions, not questions about exchanges.
3. **A possible dataset correction.** One local finding says the clip numbers in the audio set do not match a common coda ID field. It is unpublished and unchecked by a person. Check it by hand before telling anyone (note 04).

Keep whales as a small side project.

## What to ask the OpenWhistle lab for

Send one short message with the first four items. Offer to share the timing results.

1. **Is OpenWhistle's NSW_1 the preprint's NSW_9? Is the double burst already described in the thesis or revised paper?** This settles the main novelty risk.
2. **Dates or session IDs for the 2021 and 2023 audio.** These would show how many separate occasions there are.
3. **Video or caller identity for about 30 blind-chosen calls and 30 matched controls.** Also ask whether video from before 2022 exists. The [paper](https://arxiv.org/abs/2609.34839) says video is available at the site. The lab's [public video project](https://www.zooniverse.org/projects/sumbredolphin/dolphin-spotting) uses video that starts in 2022.
4. **The audio around the cut-up NSW_1 whistles.** This would show the true share with bursts, because 419 of 547 could not be tested.

**Later, if they reply:** the 402 whistles labelled by caller, hydrophone positions, unreleased two-channel audio, and logs of equipment, feeding and any sounds played. The [preprint](https://www.biorxiv.org/content/10.1101/2024.10.15.618471v1.full) describes the 402. Of the Neo-type whistles in that set, 27 came from Neo and 21 from Yosefa, so type is not caller (note 04).

The lab states that it aims to link sound with video. Offer to help. Do not race them.

## What you must not claim

- **"We found a new call,"** or the first burst-plus-whistle call. Both bursts are visible in a 2024 figure.
- **"Stable from 2019 to 2023."** Say "found in audio dated 2019, 2020, 2021 and 2023". The first two may be one winter, and there is no 2022 audio.
- **"78% of NSW_1 whistles have two bursts."** That covers only the testable ones.
- **"229 occasions,"** or "32 occasions". Use the 29 labelled dates.
- **"The call vanished in 2024."** Only 5.4 hours were searched.
- **"One dolphin makes it,"** "several dolphins make it," or "Neo called Dana". Types are shapes, and callers are unknown.
- **"It is a play signal,"** or any other meaning. There is no behaviour data.
- **"Dolphins copied each other,"** or "answer within a second". The copying claim was withdrawn, and one animal switching type fits the timing just as well. Do not claim the opposite either.
- **"The authors' network is wrong."** At the level of ten types it mostly held up. The sub-type check used our own version of their public code, which may differ from their paper.
- **"Replicated"** or "checked by experts". Both searches used the same audio, and an AI rated the pictures.
- **The "13 of 3,451" Oltremare figure.** The burst labels stop partway through, so it is invalid (note 09).

## A plan for 2, 6 and 12 weeks

Deadlines come from the official pages read for note 04. Check each page again before relying on it.

| Deadline | Event | Fit |
|---|---|---|
| 8 Jan 2027 | [BioDCASE](https://biodcase.github.io/challenge2027/call) task proposals | Skip. Too soon without a data owner |
| 25 Jan 2027 | [Acoustics '27](https://acoustics27.com/index.php/important-information/) abstracts (Brussels, 21-25 June) | Only if the expert check is done |
| **14 Feb 2027** | **[DCLDE 2027](https://www.dclde.org/event-details) abstracts (Ithaca, NY, 1-6 Aug)** | **Main target.** Decisions 15 March |
| 1 May 2027 | [IBAC](https://www.ibac2027.com) abstracts (South Africa, 26 Sep-1 Oct) | Good second target |

**By 2 January (2 weeks)**
1. Read Blomqvist 2005 by hand, in a normal browser or through a library. Look at the five whistle drawings. Write down any second burst, the gap, and the number of callers.
2. Look at the 2024 preprint's Supplementary Figure 4 yourself. Do not republish it, because reuse needs permission.
3. Send the lab the four questions above. First remove any old copying claim from drafts.
4. Start looking for an adviser, and for a dolphin acoustician to rate the blind sheets in `round4_occasions/blind/`. Write the pass mark first. Do not open the answer keys in `work/`.

**By 30 January (6 weeks)**
1. **Have an adviser.** DCLDE travel support [needs an advisor letter](https://www.dclde.org/submit-abstracts).
2. Get the expert ratings, starting with the 28 "L" sheets. Report the agreement with the AI, whatever it is.
3. Freeze the call definition. Then test the finder on audio it has not seen (method 2).
4. Run the paired-hydrophone check on every feature you plan to report (method 3).
5. Draft the abstract. The limit is 250 words.

**By 13 March (12 weeks)**
1. Submit to DCLDE by 14 February. Present a tested method plus a measured call, and mark unfinished work as ongoing. Priority goes to people using the challenge data, so acceptance is not assured.
2. If video or caller labels arrive, write the analysis plan before opening them. Score behaviour without sound.
3. If nothing arrives, write a short methods paper: the call, the failed tests, the hydrophone check and the labelling errors.
4. Plan the IBAC abstract, then decide after the DCLDE decision on 15 March.

**Stop or change direction if:** the thesis or revised paper already describes the full call, the expert does not agree with the AI, or the call fails on new audio from the same reef. If it was already described, the dates and controls can still support that work.

The 2027 [Coller Dolittle prize](https://coller-dolittle-24.sites.tau.ac.il/) window has closed. It also needs a measured response to broadcast signals.

## Conclusion

The night's most useful lesson is how often a strong-looking pattern came from the recording or the labels. Copying was one sound labelled twice. A match in Italy was pool echo. A reply window leaned heavily on one whistle type. The burst-whistle call is the best lead because it appears on many separate dates. It is still an AI's reading of pictures.

That shows where a newcomer can add most. More computing will not answer the open questions. An expert eye, one old paper, session dates and a few minutes of matched video could.

## Appendix: the other 38 methods

Numbers continue from the main table. Groups come first, then rank within a group. The lab-data group holds the most valuable work of all, if the data exist. **W** marks sperm whale work.

| # | Method | Nov. | Feas. | What it needs | What result would count | Status and notes |
|---|---|---|---|---|---|---|
| | **DO NOW, LOWER VALUE** | | | | | |
| 12 | Is the Dana type altered next to the Neo type? | Med | Med | Dana-type whistles near and far from Neo type | A steady shift in held-out recordings | Suggestive only without callers (01) |
| 13 | W: does coda length follow the vowel or the bout? | Med | Med | Whale and tag grouping; hand labels | An effect within bouts, or a clear limit on its size | Only 34 fast switches (04) |
| 14 | W: recheck "coarticulation" (edge clicks matching a neighbour) | Med | Med | Blind labels; grouping by tag | Survives independent labels | Focused critique (04) |
| 15 | Multi-level (hierarchical Bayesian) models | Low | Med | Recording, day, type and hydrophone as groups | An effect that keeps its size | A tool, not a finding (02) |
| 16 | Sequence "style" models (variable-length Markov) on contour pieces | Med | Med | Reliable contour symbols | Better than counting on held-out recordings | Labels cover five months (02) |
| 17 | Find recurring sub-whistle pieces by transition dips | Med | Low | Good sound tokens | Pieces recur more than in simulated data | Zipf patterns do not count (02) |
| 18 | Align many calls side by side ([multiple alignment](https://arxiv.org/abs/2609.08795)) | Low | Med | Clean calls from method 1 | Shared fixed parts in held-out calls | A description tool (01) |
| 19 | Generative or feature-finding networks (fiwGAN, VAE, sparse autoencoder) | Med | Low | Follow-up measurement by hand | A measurable property that agrees on both hydrophones | Gives clues, not findings (03) |
| 20 | Hidden-state models of whistle spells | Low | Med | Held-out recordings | States predict better than counting | States are easy to over-read (02) |
| 21 | Event-trigger (Hawkes) models | Low | Low | Labelled set; a background rate per recording | Triggering beyond shared busy periods | Notes 08 and 10 show how shared activity misleads |
| 22 | Reduce hydrophone effects in AI sound features | Low | Med | Paired clips as a check | Better results on unseen years | Cannot separate year from equipment (03) |
| | **ALREADY DONE: USE AS A STANDARD CHECK** | | | | | |
| 23 | Within-recording shuffles that keep repeats | Med | High | Labelled recordings. For claims about order, also shuffle within active spells | A link survives, and simulations give few false alarms | Done (10). Right for "these types share active periods". Not enough for "this follows that" |
| | **DO AFTER GETTING ONE THING FROM A LAB** | | | | | |
| 24 | Link the call to behaviour | High | High if video exists | **Video** for about 30 blind-chosen calls and 30 matched controls | A context difference, scored without sound, across separate days | Highest-value request. Known project video starts in 2022, so it may cover only the 2023 calls (04, 17) |
| 25 | Who makes the call, and do animals exchange whistles? | High | Med | **Caller labels** | Several known callers; replies that cross animals | Settles the 0.5-1 s and Neo-Dana questions (04, 06, 10) |
| 26 | Separate callers by arrival time | High | Med | **Hydrophone positions and more two-channel audio** | More different-place pairs than false alarms | Method works; 3.8 h is too little (03, 11) |
| 27 | Burst avoidance, repertoire change and multi-year drift | Med | Med | **Recording IDs, dates and equipment logs** | Effects hold session by session | Burst avoidance depends on the whistle threshold (12, 13) |
| 28 | Compare the call with Sarasota's shared whistles | High | Med | **A blind check by the Sarasota team** | A blind match to a known type | Data are not public (01, 04) |
| 29 | Voice cues within one whistle type | Med | Low | **Caller labels** for the same type | Caller recognised across sessions | Weak prior: [a 2017 playback](https://pmc.ncbi.nlm.nih.gov/articles/PMC5640738/) found no difference between kin and non-kin for non-signature whistles (03) |
| 30 | W: do other whales receive the "vowel"? | High | Low | **Matched tag and distant audio** from the whale teams | The contrast survives at the listener | Most valuable whale question (04) |
| | **BLOCKED** | | | | | |
| 31 | W: overlap and reply tests on [Mediterranean codas](https://osf.io/nu4m5/) | Med | None | Caller and within-recording times; the file has neither | Same direction as the Dominica re-analysis | Not possible with the public file (17) |
| 32 | Playback experiments | High | None | An authorised team, permits, ethics approval | Blind-scored responses to matched sounds | Do not attempt alone (02, 04) |
| 33 | "Names" or addressee decoding | High | None | Known callers and receivers | Holds for caller-receiver pairs never seen in training | (02) |
| 34 | Combined meaning or distributional semantics | High | None | Behaviour for every call | Survives a full re-run on shuffled data | A bonobo pipeline gave false positives in [34.5-84.3% of simulations](https://pmc.ncbi.nlm.nih.gov/articles/PMC13505523/) (02) |
| 35 | Transfer entropy between animals | Med | None | Two long, identified sound streams | Survives a shared-cause check | (02) |
| 36 | Caller ID from click spectrum or click spacing | Med | None | Close recordings with known head direction | Works across sessions | Direction changes the sound (03) |
| | **NOT WORTH IT NOW** | | | | | |
| 37 | Coda-like click rhythm types | Low | Med | New audio above 48 kHz | Types that repeat in held-out files | Tested; no sign (05) |
| 38 | Musical ratios in whistles | Low | Low | Exact whistle start and end times | Ratios beat shuffles in held-out data | Tested; negative (06) |
| 39 | Whistles shifting with, or matching, their neighbours | Med | Low | Caller labels | A shift that crosses animals | Tested; negative for pitch (06) |
| 40 | Copying from overlapping labels | Med | Low | Two tracks found in raw audio first | More same-type pairs than chance | Labelling effect (14). Search the raw audio instead |
| 41 | Links claimed from time shifts; order claimed from shuffles that ignore active spells | Low | Low | The shuffles in method 23, matched to the claim | Few false links in simulations | Time shifts gave false links in up to 100% of simulations. For order, so did a within-recording shuffle (08, 10) |
| 42 | Zipf, brevity and entropy-rate claims | Low | High | Clear sound units | None: the pattern appears too cheaply | [Finches trained on shuffled songs](https://pmc.ncbi.nlm.nih.gov/articles/PMC13013388/) still produced Zipf-like word-frequency patterns; support for brevity was weak (02, 17) |
| 43 | Long-range information decay | Low | Low | Much longer sequences | A tail that beats within-recording shuffles | Sequences are too short (02, 13) |
| 44 | High-order Markov chains; bigger networks of ten types | Low | Low | Far more labelled recordings | Beats counting on held-out recordings | Too few examples; only 3-5 of 90 links hold (02, 10) |
| 45 | Bigger language models or retrained audio encoders | Low | Low | More labelled recordings, not more size | Beats counting on held-out recordings | No gain over counting (07); heavy computing (03) |
| 46 | Splitting overlapping callers from one channel | Med | Low | Real overlaps with known callers | Correct separation of real overlaps | The network can invent whistles (03) |
| 47 | Off-the-shelf few-shot or automatic new-category tools | Med | Low | Labels and a blind check | Types repeat across years and tools | Unreliable on animal sound, or untested (03) |
| 48 | Chat-style audio models, DolphinGemma, synthetic calls | Low | Low | A released, tested model | A property people can measure by hand | No sign of discovery; DolphinGemma not released (01, 03) |
| 49 | AI noise removal before measuring | Low | Med | Before-and-after checks | Measurements do not change | Can erase the signal of interest (03) |

Click "vowel" claims for dolphins also belong in the last group. A fixed hydrophone cannot tell which way the animal faced (notes 02, 03).
