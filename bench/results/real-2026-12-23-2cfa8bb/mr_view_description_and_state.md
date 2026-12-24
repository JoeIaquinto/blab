> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** **1.19/1.33/1.23** **NOISY** (> 1.0) · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 284.54 ± 38.99 ms | 239.42 .. 568.51 ms | 324.83 ± 137.92 ms | 245.54–286.12 ms | 512.03 ms | 42.5% | 239.42 … 568.51 ms | — | 7.13 MiB | 1.51 / 0.00 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 680.59 ± 26.16 ms | 644.50 .. 730.04 ms | 685.38 ± 33.77 ms | 665.01–706.75 ms | 725.38 ms | 4.9% | 644.50 … 730.04 ms | < 0.01 | 57.13 MiB | 40.73 / 59.17 ms | 57.14 MiB (static) | `PASS` | **0.39x** (0.35..0.88x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `2673` bytes (`2.6 KiB`), BLAKE3 `1ad7c113ff5150b0…`
- **Outliers (`blab`):** 1 of 5 runs (1 slow, 0 fast)
- **Note:** high host load: peak 1-minute load average was 1.33 (> 1.0); timings may be noisy

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
