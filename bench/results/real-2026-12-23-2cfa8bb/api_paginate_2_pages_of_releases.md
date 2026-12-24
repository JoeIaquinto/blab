> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** **1.24/1.24/1.03** **NOISY** (> 1.0) · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 696.17 ± 45.04 ms | 624.56 .. 796.31 ms | 698.21 ± 66.85 ms | 651.13–722.85 ms | 781.62 ms | 9.6% | 624.56 … 796.31 ms | — | 15.25 MiB | 4.36 / 4.37 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 964.77 ± 62.96 ms | 0.895 .. 1.102 s | 975.69 ± 85.99 ms | 0.902–1.015 s | 1.085 s | 8.8% | 0.895 … 1.102 s | < 0.001 | 57.13 MiB | 49.77 / 50.65 ms | 57.14 MiB (static) | `PASS` | **0.72x** (0.64..0.81x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `2359827` bytes (`2.25 MiB`), BLAKE3 `7d56f267707f70ab…`
- **Note:** high host load: peak 1-minute load average was 1.24 (> 1.0); timings may be noisy

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
