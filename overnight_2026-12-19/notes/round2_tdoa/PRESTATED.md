# Pre-stated plan (written before any delay was computed), 19 Dec 2026
Simultaneity: candidate = ch A / ch B clips of same year with nominal time overlap >= 1.2 s. Score from 3-20 kHz windowed cross-correlation. Threshold set from deliberately time-shifted (false) pairs.
PRIMARY MEASURE: among consecutive whistle pairs (next detected whistle, onset gap <= 10 s, both with accepted delays), the share whose delay difference exceeds what one swimming animal could do:
  |d tau| > 2*v*dt/c + margin, v = 10 m/s (above reported sustained and near burst speed), c = 1500 m/s, dt = time between the two delay-measurement centres, i.e. 13.3 ms per s; margin = 99th percentile of split-half error.
  (2v/c is the worst case for ANY hydrophone spacing: animal on the line between the hydrophones.)
FALSE ALARM: the same test on two halves of one continuous whistle (dt = centre separation), reported at the same SNR gates.
Evidence of >=2 places only if primary share's 95% CI (bootstrap over recordings/clips) exceeds the false-alarm rate's CI.
Exploratory (all counted): timing by same/different place; contour repeat from a different place; overlap separation; any other test.
