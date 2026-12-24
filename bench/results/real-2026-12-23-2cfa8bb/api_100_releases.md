> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** **1.22/1.22/1.19** **NOISY** (> 1.0) · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 424.87 ± 12.54 ms | 358.53 .. 446.37 ms | 414.88 ± 33.83 ms | 412.33–432.33 ms | 443.56 ms | 8.2% | 358.53 … 446.37 ms | — | 11.75 MiB | 3.33 / 3.65 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 778.60 ± 39.50 ms | 738.46 .. 853.67 ms | 790.15 ± 45.88 ms | 761.91–818.10 ms | 846.56 ms | 5.8% | 738.46 … 853.67 ms | < 0.001 | 57.50 MiB | 34.69 / 66.71 ms | 57.14 MiB (static) | `PASS` | **0.51x** (0.47..0.58x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `1698892` bytes (`1.62 MiB`), BLAKE3 `13ac6f3b1fcaf5c5…`
- **Outliers (`blab`):** 1 of 5 runs (0 slow, 1 fast)
- **Note:** high host load: peak 1-minute load average was 1.22 (> 1.0); timings may be noisy

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
