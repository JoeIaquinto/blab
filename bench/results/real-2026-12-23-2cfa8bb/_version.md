> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** **1.12/1.12/1.12** **NOISY** (> 1.0) · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 549.4 ± 2.2 µs | 504.4 .. 709.6 µs | 572.8 ± 79.0 µs | 549.3–551.5 µs | 678.0 µs | 13.8% | 504.4 … 709.6 µs | — | 4.00 MiB | 0.00 / 0.00 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 317.35 ± 1.94 ms | 314.51 .. 321.20 ms | 317.27 ± 2.59 ms | 315.42–317.86 ms | 320.53 ms | 0.8% | 314.51 … 321.20 ms | < 0.001 | 51.63 MiB | 31.47 / 47.21 ms | 57.14 MiB (static) | `PASS` | **0.00x** (0.00..0.00x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `25` bytes (`25 B`), BLAKE3 `0e6e176c15ee6657…`
- **Outliers (`blab`):** 2 of 5 runs (1 slow, 1 fast)
- **Note:** high host load: peak 1-minute load average was 1.12 (> 1.0); timings may be noisy

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
