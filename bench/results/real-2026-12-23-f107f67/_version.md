> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.01/0.01/0.01 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 461.6 ± 6.4 µs | 433.5 .. 467.9 µs | 455.6 ± 13.8 µs | 451.2–463.8 µs | 467.1 µs | 3.0% | 433.5 … 467.9 µs | — | 2.50 MiB | 0.00 / 0.00 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 307.08 ± 2.55 ms | 304.28 .. 310.52 ms | 307.70 ± 2.46 ms | 307.01–309.63 ms | 310.34 ms | 0.8% | 304.28 … 310.52 ms | < 0.001 | 51.75 MiB | 20.96 / 51.90 ms | 57.14 MiB (static) | `PASS` | **0.00x** (0.00..0.00x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `25` bytes (`25 B`), BLAKE3 `0e6e176c15ee6657…`

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
