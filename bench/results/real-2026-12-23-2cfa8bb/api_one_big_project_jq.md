> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** **1.17/1.71/1.71** **NOISY** (> 1.0) · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 166.56 ± 21.67 ms | 139.40 .. 232.90 ms | 176.23 ± 36.39 ms | 154.06–188.23 ms | 223.97 ms | 20.6% | 139.40 … 232.90 ms | — | 7.25 MiB | 2.17 / 0.00 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 606.61 ± 15.83 ms | 567.04 .. 681.72 ms | 611.67 ± 42.90 ms | 590.78–612.21 ms | 667.82 ms | 7.0% | 567.04 … 681.72 ms | < 0.001 | 58.38 MiB | 39.40 / 58.06 ms | 57.14 MiB (static) | `PASS` | **0.27x** (0.23..0.38x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `29` bytes (`29 B`), BLAKE3 `1254cac297b4442d…`
- **Outliers (`glab`):** 1 of 5 runs (1 slow, 0 fast)
- **Note:** high host load: peak 1-minute load average was 1.71 (> 1.0); timings may be noisy

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
