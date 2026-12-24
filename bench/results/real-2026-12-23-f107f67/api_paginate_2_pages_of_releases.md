> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.34/0.34/0.26 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 618.69 ± 71.86 ms | 532.38 .. 874.22 ms | 649.23 ± 138.12 ms | 546.83–674.04 ms | 834.19 ms | 21.3% | 532.38 … 874.22 ms | — | 11.75 MiB | 3.81 / 0.00 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 1.002 ± 0.043 s | 0.939 .. 1.111 s | 1.017 ± 0.065 s | 0.989–1.045 s | 1.098 s | 6.4% | 0.939 … 1.111 s | < 0.01 | 57.88 MiB | 37.97 / 62.89 ms | 57.14 MiB (static) | `PASS` | **0.62x** (0.51..0.79x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `2359827` bytes (`2.25 MiB`), BLAKE3 `cb134ba896daa50d…`
- **Outliers (`blab`):** 1 of 5 runs (1 slow, 0 fast)

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
