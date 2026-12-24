> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** **1.12/1.27/1.17** **NOISY** (> 1.0) · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 165.60 ± 15.84 ms | 149.76 .. 201.71 ms | 173.24 ± 23.78 ms | 154.10–195.03 ms | 200.38 ms | 13.7% | 149.76 … 201.71 ms | — | 7.13 MiB | 1.98 / 0.00 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 625.45 ± 12.58 ms | 594.64 .. 693.40 ms | 635.07 ± 36.28 ms | 623.85–638.03 ms | 682.32 ms | 5.7% | 594.64 … 693.40 ms | < 0.001 | 58.13 MiB | 37.91 / 53.57 ms | 57.14 MiB (static) | `PASS` | **0.26x** (0.25..0.32x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `1246` bytes (`1.2 KiB`), BLAKE3 `c5b77584ec6ad52a…`
- **Outliers (`glab`):** 2 of 5 runs (1 slow, 1 fast)
- **Note:** high host load: peak 1-minute load average was 1.27 (> 1.0); timings may be noisy

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
