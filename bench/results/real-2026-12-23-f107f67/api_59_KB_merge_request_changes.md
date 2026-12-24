> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.29/0.29/0.27 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 310.95 ± 25.13 ms | 247.17 .. 344.57 ms | 308.48 ± 38.25 ms | 303.66–336.08 ms | 342.87 ms | 12.4% | 247.17 … 344.57 ms | — | 6.88 MiB | 1.70 / 0.00 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 666.93 ± 19.99 ms | 0.601 .. 1.728 s | 864.27 ± 483.98 ms | 646.95–677.53 ms | 1.518 s | 56.0% | 0.601 … 1.728 s | = 0.06 | 57.38 MiB | 33.69 / 55.26 ms | 57.14 MiB (static) | `PASS` | **0.46x** (0.20..0.50x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `59551` bytes (`58.2 KiB`), BLAKE3 `62f39ec913977765…`
- **Outliers (`blab`):** 1 of 5 runs (0 slow, 1 fast)
- **Outliers (`glab`):** 1 of 5 runs (1 slow, 0 fast)

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
