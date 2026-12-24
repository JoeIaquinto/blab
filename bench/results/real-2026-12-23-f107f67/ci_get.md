> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.21/0.21/0.18 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 401.22 ± 30.21 ms | 331.83 .. 464.34 ms | 394.29 ± 48.67 ms | 371.01–403.07 ms | 452.08 ms | 12.3% | 331.83 … 464.34 ms | — | 7.25 MiB | 0.72 / 1.44 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 656.84 ± 36.65 ms | 615.23 .. 704.54 ms | 663.32 ± 36.22 ms | 646.47–693.50 ms | 702.33 ms | 5.5% | 615.23 … 704.54 ms | < 0.001 | 57.88 MiB | 30.51 / 57.73 ms | 57.14 MiB (static) | `PASS` | **0.58x** (0.51..0.71x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `363` bytes (`363 B`), BLAKE3 `f20d0d4f0e743bf2…`
- **Outliers (`blab`):** 1 of 5 runs (1 slow, 0 fast)

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
