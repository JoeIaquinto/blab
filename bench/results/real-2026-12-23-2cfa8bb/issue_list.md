> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** **1.16/1.16/1.05** **NOISY** (> 1.0) · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 478.92 ± 33.97 ms | 391.25 .. 512.89 ms | 459.25 ± 52.21 ms | 417.86–495.33 ms | 509.38 ms | 11.4% | 391.25 … 512.89 ms | — | 7.75 MiB | 2.07 / 0.00 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 755.86 ± 24.20 ms | 649.33 .. 959.72 ms | 776.89 ± 113.53 ms | 739.47–780.05 ms | 923.79 ms | 14.6% | 649.33 … 959.72 ms | < 0.01 | 59.13 MiB | 30.86 / 64.33 ms | 57.14 MiB (static) | `PASS` | **0.61x** (0.52..0.69x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `7780` bytes (`7.6 KiB`), BLAKE3 `f47220caf7659e83…`
- **Outliers (`glab`):** 2 of 5 runs (1 slow, 1 fast)
- **Note:** high host load: peak 1-minute load average was 1.16 (> 1.0); timings may be noisy

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
