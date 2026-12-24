> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** **1.23/1.23/1.11** **NOISY** (> 1.0) · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 632.25 ± 38.81 ms | 593.44 .. 923.23 ms | 723.82 ± 154.67 ms | 612.04–858.13 ms | 910.21 ms | 21.4% | 593.44 … 923.23 ms | — | 9.88 MiB | 1.97 / 1.97 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 1.116 ± 0.037 s | 1.001 .. 1.249 s | 1.121 ± 0.091 s | 1.088–1.153 s | 1.230 s | 8.1% | 1.001 … 1.249 s | < 0.01 | 62.13 MiB | 43.09 / 66.01 ms | 57.14 MiB (static) | `PASS` | **0.61x** (0.51..0.77x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `7476` bytes (`7.3 KiB`), BLAKE3 `bb2fcc94c96dfd3b…`
- **Note:** high host load: peak 1-minute load average was 1.23 (> 1.0); timings may be noisy

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
