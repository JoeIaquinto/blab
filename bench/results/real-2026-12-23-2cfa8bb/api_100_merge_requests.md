> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** **1.71/1.71/1.23** **NOISY** (> 1.0) · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 697.61 ± 73.36 ms | 603.32 .. 810.29 ms | 714.54 ± 79.98 ms | 690.49–770.97 ms | 802.43 ms | 11.2% | 603.32 … 810.29 ms | — | 9.38 MiB | 3.71 / 0.00 ms | 5.97 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 1.340 ± 0.073 s | 1.178 .. 1.413 s | 1.301 ± 0.115 s | 1.179–1.393 s | 1.409 s | 8.8% | 1.178 … 1.413 s | < 0.001 | 57.63 MiB | 49.73 / 56.21 ms | 57.14 MiB (static) | `PASS` | **0.55x** (0.45..0.69x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `798158` bytes (`779.5 KiB`), BLAKE3 `b19d14ebb953e738…`
- **Note:** high host load: peak 1-minute load average was 1.71 (> 1.0); timings may be noisy

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
