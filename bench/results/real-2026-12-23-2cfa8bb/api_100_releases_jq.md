> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** **1.19/1.26/1.24** **NOISY** (> 1.0) · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 372.81 ± 22.37 ms | 299.72 .. 423.03 ms | 371.35 ± 45.83 ms | 366.00–395.18 ms | 417.46 ms | 12.3% | 299.72 … 423.03 ms | — | 12.13 MiB | 0.00 / 5.74 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 778.30 ± 38.19 ms | 0.706 .. 1.615 s | 924.38 ± 387.43 ms | 740.11–782.41 ms | 1.449 s | 41.9% | 0.706 … 1.615 s | = 0.03 | 65.13 MiB | 57.98 / 59.28 ms | 57.14 MiB (static) | `PASS` | **0.50x** (0.23..0.54x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `842` bytes (`842 B`), BLAKE3 `30be8f741bb5b291…`
- **Outliers (`blab`):** 1 of 5 runs (0 slow, 1 fast)
- **Outliers (`glab`):** 1 of 5 runs (1 slow, 0 fast)
- **Note:** high host load: peak 1-minute load average was 1.26 (> 1.0); timings may be noisy

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
