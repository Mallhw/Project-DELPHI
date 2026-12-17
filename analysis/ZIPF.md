# Do OpenWhistle sounds follow Zipf's law?

Dec 17, 2026. **Not strictly.** Sub-type counts look Zipf-like (exponent 1.00), but other curves fit better, and random noise sorted the same way looks Zipf-like too.

![](figures/zipf.png)

| Sounds | Categories | Zipf exponent | Straight-line R² | Misfit | Best curve |
|---|---|---|---|---|---|
| Expert types (7,376 joined calls) | 10 | 1.21 (95% range 1.15-1.30) | 0.79 | 0.077 | exponential |
| Expert types, once per bout | 10 | 1.00 | 0.75 | 0.082 | exponential |
| English, 10 commonest words | 10 | 0.76 | 0.97 | 0.017 | Zipf |
| Expert sub-types | 90 | 1.00 | 0.91 | 0.043 | lognormal |
| Expert sub-types, once per bout | 90 | 0.85 | 0.89 | 0.062 | Zipf-Mandelbrot |
| English, 90 commonest words | 90 | 0.83 | 0.92 | 0.027 | lognormal |

Misfit = largest gap between the data and its best Zipf curve (0 = perfect). English is *Moby Dick* cut to a similar sample size.

## What it shows

1. **Ten types are too few, and they miss anyway.** Two types make up 60% of calls, then counts drop off a cliff. Type counts mostly reflect which signature whistles are used most in a pod of five.
2. **Sub-types come closest, but do not trust them.** Exact Zipf is rejected, but it is rejected for English too at these sample sizes, so compare misfit: whistles miss by more. Sub-types also partly record where a looping whistle was cut (see FINDINGS.md).
3. **The sorting method sets the slope.** Same 10,000 whistles, all years: log-log slope from -0.5 to -2.6 depending on method and number of clusters.
4. **Random noise passes the eye test.** Featureless noise cut into 1,000 groups by average linkage gives slope -1.16, R² 0.93; whistles give -1.24, R² 0.96. Whistles are more uneven than noise and sit closer to Zipf (misfit 0.049 vs 0.101), but a slope near -1 is not evidence of language.
5. **Are common sounds shorter (law of brevity)?** Not for expert types (tau 0.20, p 0.80) or sub-types (0.04, p 0.74). Automatic clusters mostly say yes, but short whistles look more alike and so clump into bigger clusters, which could produce this by itself.

## Limits

- Bursts and clicks were not tested: they have no types, and audio without whistles was removed from the dataset.
- Whistles repeat and are not independent, so p-values overstate certainty. The once-per-bout rows are the safer ones.
- Clusters use 10,000 sampled whistles per set, 30 components keeping 71% of picture variance. Looping whistles count as pieces there. For 2023-24 only hydrophone 1 is used, to avoid counting sounds twice.

## Rerun

    mkdir -p DATA/derived/zipf
    curl -L -o DATA/derived/zipf/moby_dick.txt https://www.gutenberg.org/cache/epub/2701/pg2701.txt
    python analysis/zipf.py DATA && python analysis/zipf_figure.py DATA      # about 2 min
