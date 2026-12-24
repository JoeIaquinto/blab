> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.38/0.38/0.30 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 463.42 ± 98.81 ms | 0.365 .. 1.083 s | 670.68 ± 370.13 ms | 0.377–1.065 s | 1.079 s | 55.2% | 0.365 … 1.083 s | — | 7.63 MiB | 1.57 / 0.00 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 795.51 ± 48.25 ms | 0.747 .. 1.271 s | 900.50 ± 215.37 ms | 781.98–907.17 ms | 1.198 s | 23.9% | 0.747 … 1.271 s | = 0.27 | 60.00 MiB | 35.24 / 53.22 ms | 57.14 MiB (static) | `PASS` | **0.62x** (0.47..1.19x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `3686` bytes (`3.6 KiB`), BLAKE3 `bf8e25ee3711364a…`
- **Outliers (`glab`):** 1 of 5 runs (1 slow, 0 fast)

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
