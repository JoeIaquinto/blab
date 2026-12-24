> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.74/0.76/0.76 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 361.80 ± 43.54 ms | 317.46 .. 418.59 ms | 369.52 ± 42.10 ms | 344.40–405.33 ms | 415.94 ms | 11.4% | 317.46 … 418.59 ms | — | 7.25 MiB | 2.15 / 0.00 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 690.68 ± 11.52 ms | 663.95 .. 727.43 ms | 694.54 ± 23.07 ms | 688.44–702.21 ms | 722.39 ms | 3.3% | 663.95 … 727.43 ms | < 0.001 | 58.00 MiB | 42.42 / 60.77 ms | 57.14 MiB (static) | `PASS` | **0.53x** (0.45..0.63x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `6284` bytes (`6.1 KiB`), BLAKE3 `8106aeb797136258…`
- **Outliers (`glab`):** 2 of 5 runs (1 slow, 1 fast)

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
