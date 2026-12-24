> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.12/0.27/0.25 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 417.67 ± 41.51 ms | 0.340 .. 1.329 s | 584.56 ± 418.45 ms | 376.97–459.18 ms | 1.155 s | 71.6% | 0.340 … 1.329 s | — | 7.63 MiB | 1.26 / 0.82 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 742.18 ± 37.09 ms | 0.705 .. 1.515 s | 925.21 ± 342.01 ms | 730.91–932.64 ms | 1.399 s | 37.0% | 0.705 … 1.515 s | = 0.20 | 59.38 MiB | 42.28 / 55.98 ms | 57.14 MiB (static) | `PASS` | **0.59x** (0.25..1.79x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `5307` bytes (`5.2 KiB`), BLAKE3 `cf1af16f07d7acf2…`
- **Outliers (`blab`):** 1 of 5 runs (1 slow, 0 fast)
- **Outliers (`glab`):** 1 of 5 runs (1 slow, 0 fast)

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
