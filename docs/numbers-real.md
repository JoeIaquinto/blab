# Real GitLab.com benchmark: gitlab-org/gitlab

Measured with [bbench](https://github.com/anomalyco/blood) (bbench 0.1.0) against the live public API of
`gitlab-org/gitlab` (the large monorepo) and `gitlab-org/cli` for release rows, unauthenticated.
Host: AMD Ryzen 7 9800X3D 8-Core Processor, 8 cores, 6.6.87.2-microsoft-standard-WSL2. Runs: 5 timed runs per command after 1 warmup; parity
is checked by bbench (BLAKE3 of stdout + exit code) before timing. Commit: `f107f67`.

| Command | blab median (ms) | blab 95% CI (ms) | glab median (ms) | glab 95% CI (ms) | Speedup glab/blab | blab CPU (ms) | glab CPU (ms) | blab RSS (MB) | glab RSS (MB) | Parity |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| --version | 0.46 | 0.43-0.47 | 307.08 | 304.28-310.52 | 665.3x | 0 | 72.9 | 2.5 | 51.8 | PASS |
| api, one big project | 142.01 | 135.9-195.85 | 553.72 | 508.26-656.76 | 3.9x | 1.5 | 90.2 | 6.9 | 57.9 | PASS |
| api, one big project, --jq | 156.79 | 145-185.91 | 515.79 | 498.75-568.39 | 3.29x | 1.4 | 92.1 | 7.1 | 57.5 | PASS |
| api, 100 merged merge requests | 360.63 | 312.6-428.82 | 839.44 | 758.06-1436.17 | 2.33x | 2 | 92.2 | 7.3 | 57.5 | PASS |
| api, 100 merged merge requests, --jq | 417.67 | 340.1-1328.86 | 742.18 | 705.09-1515.23 | 1.78x | 2.1 | 98.3 | 7.6 | 59.4 | PASS |
| api, 100 branches | 132.28 | 125.11-141.2 | 463.69 | 456.75-476.56 | 3.51x | 1.3 | 88.5 | 6.9 | 57.8 | PASS |
| api, 59 KB merge request changes | 310.95 | 247.17-344.57 | 666.93 | 601.47-1728.47 | 2.14x | 1.7 | 89 | 6.9 | 57.4 | PASS |
| api, 100 releases | 409.99 | 355.51-470.28 | 750.02 | 683.66-879.89 | 1.83x | 2.6 | 93.5 | 8.9 | 57.5 | PASS |
| api, 100 releases, --jq | 436.94 | 358.55-574.61 | 721.02 | 665.49-753.95 | 1.65x | 2.5 | 107.9 | 9.1 | 64.6 | PASS |
| api --paginate, 2 pages of releases | 618.69 | 532.38-874.22 | 1002.08 | 938.97-1111.1 | 1.62x | 3.8 | 100.9 | 11.8 | 57.9 | PASS |
| api graphql, 20 merged merge requests | 145.56 | 129.5-177.25 | 540.87 | 491.94-558 | 3.72x | 1.3 | 87.9 | 7.1 | 57.4 | PASS |
| mr view, description and state | 272.37 | 228.17-302.16 | 656.85 | 622.52-675.9 | 2.41x | 1.4 | 88.9 | 7.3 | 58.1 | PASS |
| mr list, historical | 463.42 | 364.62-1082.85 | 795.51 | 747.27-1270.57 | 1.72x | 1.6 | 88.5 | 7.6 | 60 | PASS |
| issue view, description | 200.65 | 164.91-303.66 | 531.46 | 522.65-632.66 | 2.65x | 1.3 | 85.5 | 7.3 | 57.6 | PASS |
| issue list, historical | 606.53 | 386.28-691.35 | 715.96 | 632.19-1058.21 | 1.18x | 1.7 | 93.3 | 7.5 | 59 | PASS |
| ci get | 401.22 | 331.83-464.34 | 656.84 | 615.23-704.54 | 1.64x | 2.2 | 88.2 | 7.3 | 57.9 | PASS |
| repo view | 309.14 | 293.39-329.5 | 631.04 | 586.36-708.12 | 2.04x | 1.9 | 84.4 | 7 | 58.3 | PASS |
| release list | 249.5 | 220.16-293.75 | 569.52 | 548.37-674.34 | 2.28x | 1.7 | 90.8 | 8.9 | 60.8 | PASS |

### Summary

Speedup is glab's median divided by blab's median (higher means blab is faster); ratios within
0.91-1.10 count as level because live network jitter dominates small rows.

```
api --paginate, 2 pages of releases             618.7 ms ->   1002.1 ms   1.62x  (RSS 11.8 MB vs 57.9 MB)
api, 100 merged merge requests                  360.6 ms ->    839.4 ms   2.33x  (RSS 7.2 MB vs 57.5 MB)
mr list, historical                             463.4 ms ->    795.5 ms   1.72x  (RSS 7.6 MB vs 60.0 MB)
api, 100 releases                               410.0 ms ->    750.0 ms   1.83x  (RSS 8.9 MB vs 57.5 MB)
api, 100 merged merge requests, --jq            417.7 ms ->    742.2 ms   1.78x  (RSS 7.6 MB vs 59.4 MB)
api, 100 releases, --jq                         436.9 ms ->    721.0 ms   1.65x  (RSS 9.1 MB vs 64.6 MB)
issue list, historical                          606.5 ms ->    716.0 ms   1.18x  (RSS 7.5 MB vs 59.0 MB)
api, 59 KB merge request changes                310.9 ms ->    666.9 ms   2.14x  (RSS 6.9 MB vs 57.4 MB)
mr view, description and state                  272.4 ms ->    656.8 ms   2.41x  (RSS 7.2 MB vs 58.1 MB)
ci get                                          401.2 ms ->    656.8 ms   1.64x  (RSS 7.2 MB vs 57.9 MB)
repo view                                       309.1 ms ->    631.0 ms   2.04x  (RSS 7.0 MB vs 58.2 MB)
release list                                    249.5 ms ->    569.5 ms   2.28x  (RSS 8.9 MB vs 60.8 MB)
api, one big project                            142.0 ms ->    553.7 ms   3.90x  (RSS 6.9 MB vs 57.9 MB)
api graphql, 20 merged merge requests           145.6 ms ->    540.9 ms   3.72x  (RSS 7.1 MB vs 57.4 MB)
issue view, description                         200.7 ms ->    531.5 ms   2.65x  (RSS 7.2 MB vs 57.6 MB)
api, one big project, --jq                      156.8 ms ->    515.8 ms   3.29x  (RSS 7.1 MB vs 57.5 MB)
api, 100 branches                               132.3 ms ->    463.7 ms   3.51x  (RSS 6.9 MB vs 57.8 MB)
--version                                         0.5 ms ->    307.1 ms  665.30x  (RSS 2.5 MB vs 51.8 MB)

18 rows; blab faster in 18, level in 0, slower in 0; geometric mean speedup 3.03x; memory lower in 18, higher in 0, tied in 0
```

The raw bbench JSON, Markdown and logs for every row are in `bench/results/real-2026-12-23-f107f67/`.
Re-run with:

```sh
BBENCH=/path/to/bbench wsl -e bash bench/real.sh
```
