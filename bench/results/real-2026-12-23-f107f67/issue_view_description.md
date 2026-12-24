> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.30/0.30/0.25 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 200.65 ± 25.38 ms | 164.91 .. 303.66 ms | 211.31 ± 54.99 ms | 175.27–212.04 ms | 285.34 ms | 26.0% | 164.91 … 303.66 ms | — | 7.25 MiB | 1.35 / 0.00 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 531.46 ± 8.81 ms | 522.65 .. 632.66 ms | 554.27 ± 46.56 ms | 523.31–561.29 ms | 618.38 ms | 8.4% | 522.65 … 632.66 ms | < 0.001 | 57.63 MiB | 39.61 / 45.84 ms | 57.14 MiB (static) | `PASS` | **0.33x** (0.29..0.58x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `3366` bytes (`3.3 KiB`), BLAKE3 `031b0341d15a37d1…`
- **Outliers (`blab`):** 1 of 5 runs (1 slow, 0 fast)
- **Outliers (`glab`):** 1 of 5 runs (1 slow, 0 fast)

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
