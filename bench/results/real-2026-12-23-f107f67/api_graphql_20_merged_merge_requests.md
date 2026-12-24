> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.26/0.26/0.24 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 145.56 ± 13.85 ms | 129.50 .. 177.25 ms | 146.77 ± 19.14 ms | 131.71–149.83 ms | 171.77 ms | 13.0% | 129.50 … 177.25 ms | — | 7.13 MiB | 1.28 / 0.00 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 540.87 ± 14.23 ms | 491.94 .. 558.00 ms | 533.56 ± 26.04 ms | 526.64–550.35 ms | 556.47 ms | 4.9% | 491.94 … 558.00 ms | < 0.001 | 57.38 MiB | 31.49 / 56.38 ms | 57.14 MiB (static) | `PASS` | **0.26x** (0.23..0.36x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `3816` bytes (`3.7 KiB`), BLAKE3 `470b220cbcda8a16…`
- **Outliers (`blab`):** 1 of 5 runs (1 slow, 0 fast)

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
