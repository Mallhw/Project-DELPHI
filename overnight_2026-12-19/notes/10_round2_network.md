# Round 2: do whistle types follow one another in a non-random "network"?

2026-12-19. Scripts, plan and outputs: `round2_network/`. Types are whistle shapes, not callers, so nothing here shows who is answering whom, or social structure.

## Bottom line

- **The suspicion was mostly wrong at the level of the 10 types.** With the real day-to-day mix of types and no interaction, a global shuffle declared at least one false link in **2.4% of 1,000 simulated datasets** (95% CI 1.6-3.5%), or 0.03 of 90 links on average.
- **All 3 links found by the global shuffle survive** the within-recording shuffle that keeps runs: Neo to Dana, Dana to Neo, Nana to Yosefa. That null declares 4 links in total, or 5 depending on the random seed.
- **So the general statement "types do not follow each other at random" holds, but for very few pairs**, about 3-5 of 90. Most of it is whistles that tend to share the same 10 seconds, not a fixed order.
- **The sub-type network is a different story.** A rule like the public code's (uncorrected p < 0.05, ties not counted) drew 479 edges in the real data, but also 264-396 in data with no interaction.
- **Do not use time-shift nulls to declare links here.** They gave false links in 100% of most no-interaction simulations.

![False alarms by null, and the three links under each null](round2_network/network_nulls.png)

## What the public code does

[fmustun/Whistle-MarkovModel](https://github.com/fmustun/Whistle-MarkovModel), commit `a032316` (26 May 2026). Read, not run. It may differ from what any paper used.

| Point | Where | Code |
|---|---|---|
| Default null is a shuffle | `R/config.R:18` | `NULL_MODEL <- "shuffle"` |
| Labels are shuffled over the whole dataset, before the loop over recordings | `R/markov_whistle.R:93-94` | `data_copy$whistle_type <- sample(data_copy$whistle_type, replace = FALSE)` |
| Other option: `"shift"` moves **each whistle separately** by a random time, wrapped at the recording length | `R/markov_whistle.R:99-108` | `shi <- runif(1, min_shift, max_shift)` |
| Window: next onset within 5.94 s | `R/config.R:17` | `TIME_WINDOW <- c(0, 5.94)` |
| If the next whistle overlaps, the one after is used | `R/markov_whistle.R:52-54` | `next_wh <- following_whistles[2]` |
| Only shuffles strictly above the real value count against an edge | `R/markov_whistle.R:182-188` | `p_values <- b_mat / iterations` |
| Edges kept below 0.05 | `R/config.R:19`, `R/graph_utils.R:135-137` | `p_value_matrix >= p_value` set to 0 |

- **The claim is confirmed.** The function's own default is `"shift"` (`R/markov_whistle.R:4`), but script 01 passes the config value, so the pipeline uses the shuffle.
- **Options that change the null:** `NULL_MODEL`, `MIN_SHIFT`, `MAX_SHIFT` (1,500 s), `ITERATIONS`. There is no within-date, within-recording or run-keeping option, and I found no multiple-test correction.
- **Ties matter for rare sub-types.** A pair seen once is kept if fewer than 5% of shuffles exceed it, even if many equal it.
- The shift option indexes `recording_duration` by recording number (line 103), though it is taken from a per-whistle column (line 14). That may pick the wrong duration.

## Method

- 8,354 labels became **7,048 whistles** (same-type pieces under 0.25 s apart joined), in 261 recordings on 72 dates.
- A transition is the next whistle in the same recording, starting within 5.94 s, with no overlap: **3,330 transitions, 1,074 between different types**.
- **Primary family:** 90 directed links between different types, excess only, Benjamini-Hochberg q < 0.05. The two primary results were written down first (`00_prestated_plan.md`). The pairs themselves were already known from earlier work on this same data, so this is not independent confirmation.
- The run-keeping null holds the number and timing of type changes fixed and permutes which type fills each run.

## Primary 2: which links survive

| Null | Links of 90 | Neo to Dana (89 seen) | Dana to Neo (66) | Nana to Yosefa (45) |
|---|---|---|---|---|
| Global shuffle | 3 | x2.21 | x1.64 | x2.56 |
| Within date | 3 | x2.21 | x1.65 | x2.56 |
| Within recording | 3 | x1.92 | x1.42 | x2.01 |
| Within 10 s bout | 1 | x1.43 | x1.06, no | x1.25, no |
| **Within recording, runs kept** | **4** | **x1.95** | **x1.55** | **x2.27** |
| Within bout, runs kept | 1 | x1.12, no | x0.85, no | x1.49 |

"No" means not declared. The fourth link is Nikita to Luna (82 seen, x1.39). Luna to NSW_1 (41, x1.51) sits on the line: q = 0.040-0.045 with 100,000 permutations.

**Network summary (types).** The 3-link network is two separate pairs: Neo-Dana and Nana-Yosefa. Keeping runs adds Luna-Nikita. Rotation instead gives 36 links joining nine types, which the next section shows is an artefact. With 1-5 links, modularity says nothing useful.

**Windows and overlaps.** Neo to Dana and Nana to Yosefa pass the global, date, recording and run-keeping nulls at every window tried (gaps up to 2, 5, 10 and 30 s, with or without overlaps). Dana to Neo fails 2 of those 24 tests.

## Primary 1 and the added check: false alarms for every null

Share of simulated datasets with at least one false link. 120 datasets per cell, 60 for the four time-moving nulls; 1,000 for the primary cell.

| Null | Daily mix | Recording mix + repeats | 10 s bout mix + repeats | Independent timelines |
|---|---|---|---|---|
| **Global shuffle** | **2.4%** | 0% | 91% | 0% |
| Within date | 2% | 0% | 98% | 0% |
| Within recording | 2% | 0% | 61% | 0% |
| Within bout | 2% | 0% | 68% | 0% |
| Global, runs kept | 9% | 98% | 100% | 49% |
| Within date, runs kept | 2% | 66% | 100% | 25% |
| Within recording, runs kept | 2% | 2% | 100% | 8% |
| **Within bout, runs kept** | 2% | 2% | **1%** | 1% |
| Rotate each type | 100% | 100% | 100% | 0% |
| Jitter runs by up to 5 s | 100% | 27% | 100% | 0% |
| Permute each type's intervals | 100% | 100% | 100% | 2% |
| Move each whistle (like the public option) | 100% | 100% | 100% | 0% |

All seven worlds are in the figure; full numbers in `fpr_summary.txt`. With 120 datasets, 2% has a 95% CI of roughly 0.5-6%.

- **Why the global shuffle is safe here: it is insensitive, not well matched.** Whistles repeat their own type heavily, which uses up transitions and pushes every cross-type count below the null. When I planted a threefold preference, it found Luna to Neo 0% of the time and Neo to Dana 40%. The run-keeping null found them 100% and 97%.
- **Composition does matter once repeats are removed.** With runs kept, shuffling across dates or the whole dataset gives false links in 66-98% of recording-mix simulations.
- **Time-moving nulls fail for a simple reason.** They break up the shared busy periods, so any two types active at the same time look linked. They are correct only if types keep fully independent timelines. Unlike the Cordivari preprint, **permuting intervals is not safe here either**, since it also breaks shared busy periods.
- **The 91-100% column needs care.** It keeps which types really share a 10 s bout and randomises order within it. Such sharing could itself be interaction. The point is that only "within bout, runs kept" tests order alone.

## What each surviving pair supports

**Neo and Dana: real association, weak order.**
- Neo to Dana passed within recording, runs kept, in 98.5% of random half-splits by date. It was confirmed in the other half in nearly all of those.
- Ratio x1.95 (95% CI 1.62-2.34 by recording, 1.60-2.32 by date). 89 cases in 44 recordings and 32 dates.
- Many cases are a single Dana inside a Neo series, or the reverse. Dropping those 58 whistles leaves Neo to Dana at 37 against 21 (q = 0.005) but **removes Dana to Neo** (19 against 19). Dropping is harsh, since it targets neighbours by design.
- Random Neo/Dana mix-ups would need a rate near 10% to give counts this high; at 5% the largest of 60 simulations was 75, against 89 seen.

**Nana to Yosefa: not safe as a finding.**
- It is the only link that survives within bouts with runs kept (45 against 30; x1.49, CI 1.26-1.77), though not when bouts are cut at 5 s gaps.
- It rests on short gaps (median 0.44 s). Counting only gaps of 0.5 s or more, it disappears (19 against 13.6, p = 0.14).
- **Label confusion alone can create it.** Adding 10% random mix-ups among Nana, Yosefa and Shy to data with no interaction made the run-keeping null declare it in 93% of simulations, at x1.7.
- Random mix-ups work equally in both directions, yet the data show 45 against 24. A gap of 21 was not reached in 100 simulations at 10% confusion, but is within the 95% range at 20-30%. One looping whistle given two labels would also fit.

**Nikita to Luna: weak.** It passed discovery in 30% of half-splits and was almost never confirmed. A 10% Luna/Nikita mix-up produces such a link in 93% of simulations.

**Merging confusable types.** With Nana, Yosefa and Shy merged, both Neo-Dana links and Nikita to Luna remain.

## Direction (A to B against B to A)

39 pairs tested by flipping whole recordings. **None passes correction.**

| Pair | Counts | Share in first direction (95% CI) | p | q |
|---|---|---|---|---|
| Neo to Dana / Dana to Neo | 89 / 66 | 57% (53-62%) | 0.006 | 0.18 |
| Nana to Yosefa / Yosefa to Nana | 45 / 24 | 65% (54-78%) | 0.009 | 0.18 |

Both lean the way earlier notes said. They would pass if only these two were tested, but they were picked from this same data.

## Other robustness checks (within recording, runs kept)

- **Leave one date out:** the two Neo-Dana links, Nana to Yosefa and Nikita to Luna are declared in all 72 runs; Luna to NSW_1 in 38.
- **Date-disjoint halves, 200 random splits:** 2.9 links found per half on average, 2.3 confirmed in the other half. Found and confirmed: Neo to Dana 98%, Nana to Yosefa 80%, Dana to Neo 55%, Nikita to Luna 0.2%. With alternate dates, 3 of 4 and 2 of 2 were confirmed.
- **Extra label noise on the real data:** Neo to Dana still declared in 100% of simulations with 20% of labels changed.

## Sub-types

**Public-style rule, re-implemented** (90 sub-types, raw labels, 4,590 transitions, 1,000 shuffles):

| Data, global shuffle | Edges | Between different types | Modularity | Edges seen only once |
|---|---|---|---|---|
| Real | 479 | 203 | 0.58 | 242 |
| No interaction, daily mix | 367 | 288 | 0.47 | 213 |
| No interaction, recording mix + repeats | 309 | 203 | 0.52 | 167 |

- **Edges between different types are no more numerous than with no interaction.** What exceeds chance is edges between sub-types of the same type (58% of real edges, against 22-34%).
- High modularity alone is not evidence: no-interaction networks reach 0.47-0.54.
- The real network does group by type far better than chance (agreement 0.55 against 0.00-0.18). One animal repeating variants of one whistle would do this, as would one whistle sorted into neighbouring variants.

**Stricter test** (joined whistles, corrected, 504 cross-type and 82 within-type pairs with enough data):

| Null | Cross-type links | Within-type links |
|---|---|---|
| Global | 4 | 38 |
| Within date | 3 | 32 |
| Within recording | 2 | 15 |
| Within recording, runs kept | 2 | 29 |
| Within bout | 0 | 0 |
| Variants shuffled within type and recording | 0 | 0 |

The two cross-type links are Neo sub-types 2 and 3 to Dana sub-type 66. No sign that the *variant* matters beyond its type, though counts are small.

## Limits

- **Low power for modest effects.** The run-keeping null finds a twofold planted preference 82% of the time for Luna to Neo, but 32% for Neo to Dana and 20% for Nana to Yosefa. Absent links are not proof of no link.
- Bouts are defined by a 10 s gap, which is a choice. Results within bouts shift with it: at 30 s, Neo to Dana also passes with runs kept.
- No two labelled onsets are under 0.4 s apart and label ends are unreliable, so fast replies are partly invisible.
- Rotation used the span between first and last whistle, as true recording lengths are not in the table.
- My sub-types may not match those in the authors' file.
- **Tests:** about 9,500 link and direction tests on real data, each family corrected separately, plus 40,050 edge checks in the public-style replica and the resampling runs. The sandwich and Neo/Dana swap checks were added after seeing results. Simulations were cut from 200 to 120 per cell (60 for time-moving nulls) because of shared memory limits.

## Suggested wording

> "A few whistle types occur next to each other more often than recording composition and self-repetition predict, mainly Neo and Dana. Most of this is co-occurrence within seconds; evidence for a fixed order is weak."

**Next step:** listen blind to the 45 Nana-Yosefa transitions and to the 58 Neo/Dana whistles that sit inside the other type's series. That settles more than any further statistics.

## Files

`core.py`, `worlds.py` (nulls and simulated worlds), `a_real.py` (links), `b_fpr.py` (false alarms), `c_sub.py` (sub-types), `d_robust.py` (robustness, noise, power), `e_final.py` (seed check, summaries), `f_neo_dana.py` (exploratory), `fig.py`. Each `.txt` holds that script's output.
