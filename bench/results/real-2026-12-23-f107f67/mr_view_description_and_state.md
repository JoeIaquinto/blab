> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.24/0.38/0.38 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 272.37 ± 28.37 ms | 228.17 .. 302.16 ms | 265.11 ± 29.26 ms | 244.00–278.85 ms | 297.50 ms | 11.0% | 228.17 … 302.16 ms | — | 7.25 MiB | 1.39 / 0.00 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 656.85 ± 17.94 ms | 622.52 .. 675.90 ms | 652.77 ± 22.05 ms | 638.91–669.66 ms | 674.65 ms | 3.4% | 622.52 … 675.90 ms | < 0.001 | 58.13 MiB | 34.92 / 53.96 ms | 57.14 MiB (static) | `PASS` | **0.41x** (0.34..0.45x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `2673` bytes (`2.6 KiB`), BLAKE3 `1ad7c113ff5150b0…`

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
