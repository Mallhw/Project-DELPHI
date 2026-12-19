# Pre-stated plan (written 19 Dec 2026, before any transition matrix or null was computed here)

Already seen: earlier notes (Nana->Yosefa, Neo/Dana excess; x1.59 cross-type follow-on at 0.5-1 s), type counts per date, gap distribution, share of
same-type neighbours by gap. So the named pairs are confirmatory of earlier notes on the SAME data, not independent evidence.

**Units.** Same-type pieces < 0.25 s apart (per recording) joined. Sub-type of a joined whistle = that of its longest piece.
**Transition.** Whistle i -> next whistle by onset, same recording, onset-to-onset < 5.94 s (public code's window), no overlap. Variants: overlaps kept; offset-to-onset gap <=2, <=10, <=30 s.
**Family.** 90 directed cross-type links (10 types). Excess only, p = (1+#null>=obs)/(1+n), Benjamini-Hochberg q<0.05. Statistic: count.

**PRIMARY 1 (false-positive rate).** Synthetic data: real times and recordings, labels drawn independently from the real type mix of each DATE (no interaction,
no self-repetition). Test with a GLOBAL label shuffle. Report mean number and share of the 90 links declared, and share of datasets with >=1.
**PRIMARY 2 (survival).** Of the links declared by the global shuffle in real data, how many are still declared under the within-recording shuffle that keeps runs; and the total number declared under that null.

**Nulls.** global; within date; within recording; within bout (new bout after a >10 s gap; 5 and 30 s as checks); within recording keeping runs (types of same-type runs
permuted, no two neighbouring runs equal, so number and timing of type changes is fixed); rotation of each type's timeline in a recording.
Extra: runs kept at global/date/bout level; +-5 s jitter of runs; permuting each type's own intervals; each whistle moved separately (public code's other option).
**Addition requested mid-task, before any result:** false-positive rate of EVERY null, in several no-interaction worlds. Time-shift nulls are read only in light of that.
**Secondary.** Sub-type network incl. a replica of the public code's rule (uncorrected p<0.05, ties not counted) ; network summaries; direction (sign-flip by recording, 45 pairs);
label-noise simulation; power with injected links; bootstrap by recording and date; leave-one-date-out; date-disjoint halves (alternate dates, plus random splits).
**Reading rule.** If links survive the run-keeping within-recording null, replicate in date-disjoint halves, and are not explained by Nana/Yosefa/Shy confusion, the statement "types follow each other non-randomly" holds for those links.
