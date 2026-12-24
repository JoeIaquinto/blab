# Sourced from the repository root by test/all.sh, bench/run.sh and other scripts.
# W is the work directory. BLAB is the binary under test (default: work/bin/glab, built from src/).
# REAL_GLAB is the upstream glab 1.141.0 the tests compare with (default: work/real/glab).
# Both can be overridden from the environment: BLAB=/path/to/blab, REAL_GLAB=/path/to/glab.
W=${W:-$PWD/work}
export W
export BLAB=${BLAB:-$W/bin/glab}
export REAL_GLAB=${REAL_GLAB:-${GLAB:-$W/real/glab}}
export PATH=$HOME/.blood/bin:$PATH
