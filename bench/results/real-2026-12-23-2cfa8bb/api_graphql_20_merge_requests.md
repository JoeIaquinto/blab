> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** **1.03/1.19/1.19** **NOISY** (> 1.0) · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 200.81 ± 17.47 ms | 134.86 .. 218.28 ms | 182.70 ± 35.65 ms | 155.46–204.12 ms | 215.44 ms | 19.5% | 134.86 … 218.28 ms | — | 7.25 MiB | 0.90 / 1.80 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 606.20 ± 29.92 ms | 576.28 .. 691.79 ms | 619.31 ± 49.00 ms | 578.01–644.25 ms | 682.28 ms | 7.9% | 576.28 … 691.79 ms | < 0.001 | 58.38 MiB | 39.89 / 68.65 ms | 57.14 MiB (static) | `PASS` | **0.31x** (0.19..0.38x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `4128` bytes (`4.0 KiB`), BLAKE3 `43028779a22551f5…`
- **Note:** high host load: peak 1-minute load average was 1.19 (> 1.0); timings may be noisy

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
