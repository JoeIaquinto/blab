> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.31/0.34/0.34 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 436.94 ± 76.09 ms | 358.55 .. 574.61 ms | 451.29 ± 92.07 ms | 373.31–513.03 ms | 562.29 ms | 20.4% | 358.55 … 574.61 ms | — | 9.13 MiB | 2.50 / 0.00 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 721.02 ± 2.09 ms | 665.49 .. 753.95 ms | 716.30 ± 31.87 ms | 718.94–722.10 ms | 747.58 ms | 4.4% | 665.49 … 753.95 ms | < 0.01 | 64.63 MiB | 46.24 / 61.66 ms | 57.14 MiB (static) | `PASS` | **0.66x** (0.50..0.76x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `842` bytes (`842 B`), BLAKE3 `30be8f741bb5b291…`
- **Outliers (`glab`):** 2 of 5 runs (1 slow, 1 fast)

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
