> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.27/0.31/0.31 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 409.99 ± 39.25 ms | 355.51 .. 470.28 ms | 405.87 ± 45.34 ms | 370.74–422.84 ms | 460.79 ms | 11.2% | 355.51 … 470.28 ms | — | 8.88 MiB | 1.30 / 1.30 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 750.02 ± 64.20 ms | 683.66 .. 879.89 ms | 757.01 ± 81.27 ms | 685.82–785.68 ms | 861.05 ms | 10.7% | 683.66 … 879.89 ms | < 0.001 | 57.50 MiB | 37.95 / 55.55 ms | 57.14 MiB (static) | `PASS` | **0.52x** (0.48..0.63x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `1698892` bytes (`1.62 MiB`), BLAKE3 `13ac6f3b1fcaf5c5…`

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
