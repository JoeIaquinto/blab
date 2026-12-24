> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.25/0.25/0.21 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 606.53 ± 84.82 ms | 386.28 .. 691.35 ms | 561.88 ± 128.80 ms | 471.07–654.20 ms | 683.92 ms | 22.9% | 386.28 … 691.35 ms | — | 7.50 MiB | 1.66 / 0.00 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 715.96 ± 76.50 ms | 0.632 .. 1.058 s | 753.55 ± 175.34 ms | 639.46–721.93 ms | 990.96 ms | 23.3% | 0.632 … 1.058 s | = 0.09 | 59.00 MiB | 34.11 / 59.17 ms | 57.14 MiB (static) | `PASS` | **0.75x** (0.54..1.08x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `8255` bytes (`8.1 KiB`), BLAKE3 `ad2a81d86d53b5a0…`
- **Outliers (`glab`):** 1 of 5 runs (1 slow, 0 fast)

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
