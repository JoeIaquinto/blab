> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** **1.11/1.26/1.24** **NOISY** (> 1.0) · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 161.35 ± 6.11 ms | 148.22 .. 179.32 ms | 163.13 ± 11.42 ms | 159.26–167.47 ms | 176.95 ms | 7.0% | 148.22 … 179.32 ms | — | 7.38 MiB | 1.13 / 1.13 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 523.19 ± 19.86 ms | 503.33 .. 606.49 ms | 539.80 ± 41.17 ms | 515.20–550.80 ms | 595.35 ms | 7.6% | 503.33 … 606.49 ms | < 0.001 | 57.38 MiB | 37.08 / 59.28 ms | 57.14 MiB (static) | `PASS` | **0.30x** (0.26..0.34x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `102403` bytes (`100.0 KiB`), BLAKE3 `148ee6f8b65ee8b2…`
- **Outliers (`glab`):** 1 of 5 runs (1 slow, 0 fast)
- **Note:** high host load: peak 1-minute load average was 1.26 (> 1.0); timings may be noisy

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
