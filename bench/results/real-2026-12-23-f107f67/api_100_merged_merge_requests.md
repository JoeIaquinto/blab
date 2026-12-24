> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.15/0.15/0.12 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 360.63 ± 32.78 ms | 312.60 .. 428.82 ms | 365.61 ± 46.62 ms | 332.58–393.41 ms | 421.73 ms | 12.8% | 312.60 … 428.82 ms | — | 7.25 MiB | 1.98 / 0.00 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 839.44 ± 29.30 ms | 0.758 .. 1.436 s | 941.23 ± 279.41 ms | 810.13–862.35 ms | 1.321 s | 29.7% | 0.758 … 1.436 s | < 0.01 | 57.50 MiB | 38.59 / 53.63 ms | 57.14 MiB (static) | `PASS` | **0.44x** (0.22..0.53x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `257591` bytes (`251.6 KiB`), BLAKE3 `a965ca20f0c4546b…`
- **Outliers (`glab`):** 1 of 5 runs (1 slow, 0 fast)

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
