#!/bin/bash
# build.sh [linux] [OUT]   builds the glab-compatible binary (default: ./glab)
set -euo pipefail
cd "$(dirname "$0")"
export PATH="$HOME/.blood/bin:$PATH"
mode=${1:-linux}
out=${2:-glab}
case "$mode" in
  linux)
    blood pkg fetch >/dev/null
    blood build blab.main -o "$out"
    ;;
  mac*)
    blood build blab.main -o "$out" --target macos-arm64
    ;;
  *)
    echo "usage: ./build.sh [linux|mac-arm64] [OUT]" >&2
    exit 2
    ;;
esac
