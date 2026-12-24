> **Host:** AMD Ryzen 7 9800X3D 8-Core Processor · Linux 6.6.87.2-microsoft-standard-WSL2 (`x86_64`, 8 cores) · **Load (before/peak/after):** 0.25/0.29/0.29 · **Tier:** `strict-1to1` · **Order:** `ABBA` · **Runs:** 5 (warmup 1) · **Parity:** `PASS` (BLAKE3 stdout + exit verified)

| Command | Median ± MAD | 95% Bootstrap CI | Mean ± σ | IQR (p25–p75) | p95 | CV | Min … Max | Welch p | Peak RSS | User / Sys CPU | Stripped Bin | Parity | Relative |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: |
| `blab` | 132.28 ± 7.16 ms | 125.11 .. 141.20 ms | 133.30 ± 7.25 ms | 127.67–140.25 ms | 141.01 ms | 5.4% | 125.11 … 141.20 ms | — | 6.88 MiB | 1.30 / 0.00 ms | 6.01 MiB (dyn:1) | `BASELINE` | 1.00x (baseline) |
| `glab` | 463.69 ± 6.54 ms | 456.75 .. 476.56 ms | 464.69 ± 8.41 ms | 457.15–469.30 ms | 475.11 ms | 1.8% | 456.75 … 476.56 ms | < 0.001 | 57.75 MiB | 18.93 / 69.55 ms | 57.14 MiB (static) | `PASS` | **0.29x** (0.26..0.31x) · inconclusive (too few pairs) |

- **Baseline output:** exit `0`, `101619` bytes (`99.2 KiB`), BLAKE3 `36edb61a32c70b19…`

**Caveats:**

- live gitlab.com public API (unauthenticated); network latency included; 5 timed runs
- project gitlab-org/gitlab, releases gitlab-org/cli
