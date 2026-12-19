# Pre-stated before any audio was examined (19 Dec 2026)
PRIMARY 1 (proportion): among same-type label overlaps > 300 ms, the share whose overlap span holds two simultaneous
separate pitch tracks for >= 80 ms, from the blind rating (Wilson 95% CI); the automatic count corrected for
measured sensitivity/false positives is the cross-check.
PRIMARY 2 (excess): number of automatically confirmed same-type overlaps > 300 ms against a within-recording
type-mix null that applies the same confirmation step (per-pair chance of a type match, reweighted by synthetic
same/different detection rates). One-sided p < 0.05 and ratio CI above 1 = "still exceeds chance".
SECONDARY: same at 100 ms; timing-jitter null (10, 30 s, whole recording) with mixed audio through the detector.
Close copies (lag < 150 ms, contour match) are kept as a separate class "possible echo", never counted as confirmed.
Rating categories: 1 one track, 2 two simultaneous tracks, L loop series / successive whistles with windows running across them
(no simultaneous separate tracks), U unclear. Rater is an AI model reading spectrogram images.
