#!/bin/bash
# real_report.sh DIR: turn per-row bbench JSON results into docs/numbers-real.md and print a summary.
set -u
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/.." && pwd)
dir=${1:-}
[ -d "$dir" ] || { echo "real_report.sh: usage: real_report.sh RESULTS_DIR" >&2; exit 2; }
command -v jq >/dev/null || { echo "real_report.sh: needs jq" >&2; exit 2; }
out="$root/docs/numbers-real.md"
first=$(awk -F'\t' 'NR==1{print $1}' "$dir/manifest.tsv")
info=$(jq -r '[.host.cpu, .host.kernel, (.host.cores|tostring), .config.runs, .config.warmup, .version] | @tsv' "$dir/$first.json")
IFS=$'\t' read -r cpu kernel cores runs warmup bver <<< "$info"
commit=$(basename "$dir" | sed -E 's/^real-[0-9-]+-//')
sum="$dir/summary.tsv"
: > "$sum"
{
  echo "# Real GitLab.com benchmark: gitlab-org/gitlab"
  echo
  echo "Measured with [bbench](https://github.com/anomalyco/blood) ($bver) against the live public API of"
  echo "\`gitlab-org/gitlab\` (the large monorepo) and \`gitlab-org/cli\` for release rows, unauthenticated."
  echo "Host: $cpu, $cores cores, $kernel. Runs: $runs timed runs per command after $warmup warmup; parity"
  echo "is checked by bbench (BLAKE3 of stdout + exit code) before timing. Commit: \`$commit\`."
  echo
  echo "| Command | blab median (ms) | blab 95% CI (ms) | glab median (ms) | glab 95% CI (ms) | Speedup glab/blab | blab CPU (ms) | glab CPU (ms) | blab RSS (MB) | glab RSS (MB) | Parity |"
  echo "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|"
  while IFS=$'\t' read -r slug name args; do
    f="$dir/$slug.json"
    [ -f "$f" ] || continue
    jq -r --arg name "$name" '
      def ms: ((.*1000*100|round)/100);
      (.results[0]) as $b | (.results[1]) as $g |
      "| \($name) | \($b.stats.median_s|ms) | \($b.stats.ci95_low_s|ms)-\($b.stats.ci95_high_s|ms) | \($g.stats.median_s|ms) | \($g.stats.ci95_low_s|ms)-\($g.stats.ci95_high_s|ms) | \((($g.stats.median_s / $b.stats.median_s)*100|round)/100)x | \((($b.resources.user_median_ms + $b.resources.sys_median_ms)*10|round)/10) | \((($g.resources.user_median_ms + $g.resources.sys_median_ms)*10|round)/10) | \(($b.resources.peak_rss_mib*10|round)/10) | \(($g.resources.peak_rss_mib*10|round)/10) | \($g.parity.status) |"
    ' "$f"
    jq -r --arg name "$name" '
      (.results[0]) as $b | (.results[1]) as $g |
      [$name, ($b.stats.median_s*1000), ($g.stats.median_s*1000),
       ($b.resources.peak_rss_mib), ($g.resources.peak_rss_mib)] | @tsv
    ' "$f" >> "$sum"
  done < "$dir/manifest.tsv"
  echo
  echo "### Summary"
  echo
  echo "Speedup is glab's median divided by blab's median (higher means blab is faster); ratios within"
  echo "0.91-1.10 count as level because live network jitter dominates small rows."
  echo
  echo '```'
  awk -F'\t' '
    { name=$1; b=$2+0; g=$3+0; br=$4+0; gr=$5+0; sp=(b>0?g/b:0); n++; sumlog+=log(sp);
      if (sp>1.10) fast++; else if (sp<0.91) slow++; else level++;
      if (br<gr) lmem++; else if (br>gr) moremem++; else emem++;
      line[n]=sprintf("%-44s %8.1f ms -> %8.1f ms  %5.2fx  (RSS %.1f MB vs %.1f MB)", name, b, g, sp, br, gr); }
    END {
      for (i=1;i<=n;i++) print line[i];
      if (n>0) printf "\n%d rows; blab faster in %d, level in %d, slower in %d; geometric mean speedup %.2fx; memory lower in %d, higher in %d, tied in %d\n",
        n, fast, level, slow, exp(sumlog/n), lmem, moremem, emem;
    }
  ' <(sort -t$'\t' -k3,3nr "$sum")
  echo '```'
  echo
  echo "The raw bbench JSON, Markdown and logs for every row are in \`bench/results/$(basename "$dir")/\`."
  echo "Re-run with:"
  echo
  echo '```sh'
  echo "BBENCH=/path/to/bbench wsl -e bash bench/real.sh"
  echo '```'
} > "$out"
echo "wrote $out"
sed -n '/^```$/,/^```$/p' "$out" | head -25
