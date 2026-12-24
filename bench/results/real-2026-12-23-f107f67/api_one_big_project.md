> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.01/0.09/0.09 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 142.01 ± 5.29 ms | 135.90 .. 195.85 ms | 151.81 ± 25.00 ms | 137.97–147.30 ms | 186.14 ms | 16.5% | 135.90 … 195.85 ms | — | 6.88 MiB | 1.47 / 0.00 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 553.72 ± 34.07 ms | 508.26 .. 656.76 ms | 564.76 ± 59.67 ms | 519.65–585.42 ms | 642.49 ms | 10.6% | 508.26 … 656.76 ms | < 0.001 | 57.88 MiB | 33.47 / 56.74 ms | 57.14 MiB (static) | `PASS` | **0.25x** (0.22..0.38x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `1246` bytes (`1.2 KiB`), BLAKE3 `d3f7eb5f5f5cd1d9…`
- **Outliers (`blab`):** 1 of 5 runs (1 slow, 0 fast)

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
