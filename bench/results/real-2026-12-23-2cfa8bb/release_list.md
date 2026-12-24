> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.97/0.97/0.97 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 353.58 ± 81.85 ms | 219.46 .. 452.13 ms | 331.22 ± 89.34 ms | 271.74–359.17 ms | 433.54 ms | 27.0% | 219.46 … 452.13 ms | — | 9.13 MiB | 2.69 / 0.00 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 620.05 ± 37.25 ms | 576.14 .. 747.32 ms | 640.57 ± 66.58 ms | 602.04–657.31 ms | 729.31 ms | 10.4% | 576.14 … 747.32 ms | < 0.001 | 59.75 MiB | 43.09 / 53.25 ms | 57.14 MiB (static) | `PASS` | **0.58x** (0.36..0.69x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `1155` bytes (`1.1 KiB`), BLAKE3 `6c2fd77c915bf374…`
- **Outliers (`glab`):** 1 of 5 runs (1 slow, 0 fast)

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
