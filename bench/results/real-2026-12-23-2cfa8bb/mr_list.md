> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** **1.23/1.29/1.18** **NOISY** (> 1.0) · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 436.95 ± 38.17 ms | 0.381 .. 1.431 s | 619.19 ± 454.39 ms | 398.77–449.16 ms | 1.234 s | 73.4% | 0.381 … 1.431 s | — | 8.25 MiB | 2.54 / 0.00 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 875.55 ± 12.24 ms | 0.863 .. 1.009 s | 907.30 ± 61.37 ms | 867.23–921.57 ms | 991.39 ms | 6.8% | 0.863 … 1.009 s | = 0.23 | 61.25 MiB | 36.47 / 61.04 ms | 57.14 MiB (static) | `PASS` | **0.46x** (0.44..1.55x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `4329` bytes (`4.2 KiB`), BLAKE3 `349f1ea3be969a79…`
- **Outliers (`blab`):** 1 of 5 runs (1 slow, 0 fast)
- **Outliers (`glab`):** 1 of 5 runs (1 slow, 0 fast)
- **Note:** high host load: peak 1-minute load average was 1.29 (> 1.0); timings may be noisy

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
