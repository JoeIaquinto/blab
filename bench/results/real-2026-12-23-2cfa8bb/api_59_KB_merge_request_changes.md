> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** **1.24/1.24/1.22** **NOISY** (> 1.0) · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 314.90 ± 25.23 ms | 253.10 .. 363.21 ms | 313.30 ± 42.33 ms | 295.17–340.14 ms | 358.60 ms | 13.5% | 253.10 … 363.21 ms | — | 7.25 MiB | 1.97 / 0.00 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 699.34 ± 39.99 ms | 646.53 .. 943.69 ms | 733.27 ± 121.11 ms | 659.35–717.47 ms | 898.45 ms | 16.5% | 646.53 … 943.69 ms | < 0.001 | 57.25 MiB | 31.73 / 63.73 ms | 57.14 MiB (static) | `PASS` | **0.48x** (0.27..0.51x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `59551` bytes (`58.2 KiB`), BLAKE3 `9156fde8ab8e24cd…`
- **Outliers (`glab`):** 1 of 5 runs (1 slow, 0 fast)
- **Note:** high host load: peak 1-minute load average was 1.24 (> 1.0); timings may be noisy

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
