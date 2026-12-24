# Real GitLab.com benchmark: gitlab-org/gitlab

Measured with [bbench](https://github.com/anomalyco/blood) (bbench 0.1.0) against the live public API of
`gitlab-org/gitlab` (the large monorepo) and `gitlab-org/cli` for release rows, unauthenticated.
Host: AMD Ryzen 7 9800X3D 8-Core Processor, 8 cores, 6.6.87.2-microsoft-standard-WSL2. Runs: 5 timed runs per command after 1 warmup; parity
is checked by bbench (BLAKE3 of stdout + exit code) before timing. Commit: `2cfa8bb`.

| Command | blab median (ms) | blab 95% CI (ms) | glab median (ms) | glab 95% CI (ms) | Speedup glab/blab | blab CPU (ms) | glab CPU (ms) | blab RSS (MB) | glab RSS (MB) | Parity |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| --version | 0.55 | 0.5-0.71 | 317.35 | 314.51-321.2 | 577.67x | 0 | 78.7 | 4 | 51.6 | PASS |
| api, one big project | 165.6 | 149.76-201.71 | 625.45 | 594.64-693.4 | 3.78x | 2 | 91.5 | 7.1 | 58.1 | PASS |
| api, one big project, --jq | 166.56 | 139.4-232.9 | 606.61 | 567.04-681.72 | 3.64x | 2.2 | 97.5 | 7.3 | 58.4 | PASS |
| api, 100 merge requests | 697.61 | 603.32-810.29 | 1339.84 | 1177.93-1412.77 | 1.92x | 3.7 | 105.9 | 9.4 | 57.6 | PASS |
| api, 100 merge requests, --jq | 632.25 | 593.44-923.23 | 1115.8 | 1000.6-1249.48 | 1.76x | 3.9 | 109.1 | 9.9 | 62.1 | PASS |
| api, 100 branches | 161.35 | 148.22-179.32 | 523.19 | 503.33-606.49 | 3.24x | 2.3 | 96.4 | 7.4 | 57.4 | PASS |
| api, 59 KB merge request changes | 314.9 | 253.1-363.21 | 699.34 | 646.53-943.69 | 2.22x | 2 | 95.5 | 7.3 | 57.3 | PASS |
| api, 100 releases | 424.87 | 358.53-446.37 | 778.6 | 738.46-853.67 | 1.83x | 7 | 101.4 | 11.8 | 57.5 | PASS |
| api, 100 releases, --jq | 372.81 | 299.72-423.03 | 778.3 | 705.9-1615.2 | 2.09x | 5.7 | 117.3 | 12.1 | 65.1 | PASS |
| api --paginate, 2 pages of releases | 696.17 | 624.56-796.31 | 964.77 | 895.05-1102.07 | 1.39x | 8.7 | 100.4 | 15.3 | 57.1 | PASS |
| api graphql, 20 merge requests | 200.81 | 134.86-218.28 | 606.2 | 576.28-691.79 | 3.02x | 2.7 | 108.5 | 7.3 | 58.4 | PASS |
| mr view, description and state | 284.54 | 239.42-568.51 | 680.59 | 644.5-730.04 | 2.39x | 1.5 | 99.9 | 7.1 | 57.1 | PASS |
| mr list | 436.95 | 380.54-1430.51 | 875.55 | 863.31-1008.84 | 2x | 2.5 | 97.5 | 8.3 | 61.3 | PASS |
| issue view, description | 185.36 | 170.13-195.92 | 557.6 | 546.69-596.55 | 3.01x | 1.8 | 93.4 | 6.9 | 57.5 | PASS |
| issue list | 478.92 | 391.25-512.89 | 755.86 | 649.33-959.72 | 1.58x | 2.1 | 95.2 | 7.8 | 59.1 | PASS |
| ci get | 372.07 | 361.94-639.68 | 786.5 | 682.85-871.72 | 2.11x | 2 | 99 | 7 | 58 | PASS |
| repo view | 361.8 | 317.46-418.59 | 690.68 | 663.95-727.43 | 1.91x | 2.1 | 103.2 | 7.3 | 58 | PASS |
| release list | 353.58 | 219.46-452.13 | 620.05 | 576.14-747.32 | 1.75x | 2.7 | 96.3 | 9.1 | 59.8 | PASS |

### Summary

Speedup is glab's median divided by blab's median (higher means blab is faster); ratios within
0.91-1.10 count as level because live network jitter dominates small rows.

```
api, 100 merge requests                         697.6 ms ->   1339.8 ms   1.92x  (RSS 9.4 MB vs 57.6 MB)
api, 100 merge requests, --jq                   632.2 ms ->   1115.8 ms   1.76x  (RSS 9.9 MB vs 62.1 MB)
api --paginate, 2 pages of releases             696.2 ms ->    964.8 ms   1.39x  (RSS 15.2 MB vs 57.1 MB)
mr list                                         436.9 ms ->    875.6 ms   2.00x  (RSS 8.2 MB vs 61.2 MB)
ci get                                          372.1 ms ->    786.5 ms   2.11x  (RSS 7.0 MB vs 58.0 MB)
api, 100 releases                               424.9 ms ->    778.6 ms   1.83x  (RSS 11.8 MB vs 57.5 MB)
api, 100 releases, --jq                         372.8 ms ->    778.3 ms   2.09x  (RSS 12.1 MB vs 65.1 MB)
issue list                                      478.9 ms ->    755.9 ms   1.58x  (RSS 7.8 MB vs 59.1 MB)
api, 59 KB merge request changes                314.9 ms ->    699.3 ms   2.22x  (RSS 7.2 MB vs 57.2 MB)
repo view                                       361.8 ms ->    690.7 ms   1.91x  (RSS 7.2 MB vs 58.0 MB)
mr view, description and state                  284.5 ms ->    680.6 ms   2.39x  (RSS 7.1 MB vs 57.1 MB)
api, one big project                            165.6 ms ->    625.5 ms   3.78x  (RSS 7.1 MB vs 58.1 MB)
release list                                    353.6 ms ->    620.1 ms   1.75x  (RSS 9.1 MB vs 59.8 MB)
api, one big project, --jq                      166.6 ms ->    606.6 ms   3.64x  (RSS 7.2 MB vs 58.4 MB)
api graphql, 20 merge requests                  200.8 ms ->    606.2 ms   3.02x  (RSS 7.2 MB vs 58.4 MB)
issue view, description                         185.4 ms ->    557.6 ms   3.01x  (RSS 6.9 MB vs 57.5 MB)
api, 100 branches                               161.4 ms ->    523.2 ms   3.24x  (RSS 7.4 MB vs 57.4 MB)
--version                                         0.5 ms ->    317.4 ms  577.67x  (RSS 4.0 MB vs 51.6 MB)

18 rows; blab faster in 18, level in 0, slower in 0; geometric mean speedup 3.04x; memory lower in 18, higher in 0, tied in 0
```

The raw bbench JSON, Markdown and logs for every row are in `bench/results/real-2026-12-23-2cfa8bb/`.
Re-run with:

```sh
BBENCH=/path/to/bbench wsl -e bash bench/real.sh
```
