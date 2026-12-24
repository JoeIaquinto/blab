> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.25/0.36/0.36 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 249.50 ± 13.40 ms | 220.16 .. 293.75 ms | 253.43 ± 27.37 ms | 240.87–262.90 ms | 287.58 ms | 10.8% | 220.16 … 293.75 ms | — | 8.88 MiB | 1.69 / 0.00 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 569.52 ± 16.77 ms | 548.37 .. 674.34 ms | 588.06 ± 50.14 ms | 561.78–586.29 ms | 656.73 ms | 8.5% | 548.37 … 674.34 ms | < 0.001 | 60.75 MiB | 34.35 / 56.42 ms | 57.14 MiB (static) | `PASS` | **0.44x** (0.38..0.48x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `1156` bytes (`1.1 KiB`), BLAKE3 `fbe0b43157f94efa…`
- **Outliers (`glab`):** 1 of 5 runs (1 slow, 0 fast)

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
