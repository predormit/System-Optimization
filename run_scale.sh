#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
src="$PWD"
shasum -a 256 -c SHA256SUMS
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
python3 -c 'import numpy,faiss; print(numpy.__version__,faiss.__version__)'
out=$(mktemp -d "$PWD/scale.XXXXXX")
printf 'Results: %s\n' "$out"
clang++ -std=c++17 -O3 -Wall -Wextra -framework Accelerate -dynamiclib scale.cpp -o "$out/scale.dylib"
cd "$out"
python3 "$src/scale.py" | tee scale_env.txt
python3 "$src/scale_stats.py"
cat scale_summary.csv
