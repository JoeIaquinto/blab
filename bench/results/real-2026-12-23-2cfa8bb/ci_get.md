> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** **1.05/1.05/0.97** **NOISY** (> 1.0) · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 372.07 ± 10.13 ms | 361.94 .. 639.68 ms | 426.82 ± 119.48 ms | 369.15–391.24 ms | 589.99 ms | 28.0% | 361.94 … 639.68 ms | — | 7.00 MiB | 0.00 / 1.97 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 786.50 ± 45.75 ms | 682.85 .. 871.72 ms | 786.32 ± 72.28 ms | 758.27–832.24 ms | 863.83 ms | 9.2% | 682.85 … 871.72 ms | < 0.001 | 58.00 MiB | 34.11 / 64.92 ms | 57.14 MiB (static) | `PASS` | **0.50x** (0.42..0.84x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `363` bytes (`363 B`), BLAKE3 `f20d0d4f0e743bf2…`
- **Outliers (`blab`):** 1 of 5 runs (1 slow, 0 fast)
- **Note:** high host load: peak 1-minute load average was 1.05 (> 1.0); timings may be noisy

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
