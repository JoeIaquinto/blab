> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.09/0.16/0.15 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 156.79 ± 11.79 ms | 145.00 .. 185.91 ms | 163.85 ± 18.14 ms | 151.34–180.20 ms | 184.77 ms | 11.1% | 145.00 … 185.91 ms | — | 7.13 MiB | 0.00 / 1.37 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 515.79 ± 17.04 ms | 498.75 .. 568.39 ms | 526.76 ± 27.09 ms | 513.31–537.58 ms | 562.23 ms | 5.1% | 498.75 … 568.39 ms | < 0.001 | 57.50 MiB | 29.33 / 62.80 ms | 57.14 MiB (static) | `PASS` | **0.29x** (0.28..0.37x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `32` bytes (`32 B`), BLAKE3 `6ca4dd4e88264afe…`

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
