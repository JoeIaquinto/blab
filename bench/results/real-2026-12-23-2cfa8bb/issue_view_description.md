> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** **1.18/1.18/1.16** **NOISY** (> 1.0) · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 185.36 ± 10.56 ms | 170.13 .. 195.92 ms | 183.44 ± 11.36 ms | 173.41–192.36 ms | 195.21 ms | 6.2% | 170.13 … 195.92 ms | — | 6.88 MiB | 0.00 / 1.80 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 557.60 ± 10.91 ms | 546.69 .. 596.55 ms | 567.45 ± 20.50 ms | 555.89–580.55 ms | 593.35 ms | 3.6% | 546.69 … 596.55 ms | < 0.001 | 57.50 MiB | 34.51 / 58.92 ms | 57.14 MiB (static) | `PASS` | **0.32x** (0.30..0.35x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `3366` bytes (`3.3 KiB`), BLAKE3 `031b0341d15a37d1…`
- **Note:** high host load: peak 1-minute load average was 1.18 (> 1.0); timings may be noisy

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
