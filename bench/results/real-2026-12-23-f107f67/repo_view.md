> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.18/0.25/0.25 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 309.14 ± 11.60 ms | 293.39 .. 329.50 ms | 310.62 ± 14.70 ms | 300.31–320.75 ms | 327.75 ms | 4.7% | 293.39 … 329.50 ms | — | 7.00 MiB | 1.90 / 0.00 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 631.04 ± 36.40 ms | 586.36 .. 708.12 ms | 638.56 ± 49.88 ms | 599.86–667.43 ms | 699.98 ms | 7.8% | 586.36 … 708.12 ms | < 0.001 | 58.25 MiB | 32.79 / 51.66 ms | 57.14 MiB (static) | `PASS` | **0.51x** (0.41..0.53x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `6284` bytes (`6.1 KiB`), BLAKE3 `8106aeb797136258…`

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
