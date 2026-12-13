#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
shasum -a 256 -c SHA256SUMS
src="$PWD"
out=$(mktemp -d "$PWD/run.XXXXXX")
printf 'Results: %s\n' "$out"
{
    sw_vers
    sysctl machdep.cpu.brand_string hw.memsize hw.physicalcpu 2>/dev/null || echo 'CPU metadata unavailable'
    clang++ --version
    python3 --version
} > "$out/environment.txt"
for name in search extended certificate; do
    clang++ -std=c++17 -O3 -Wall -Wextra -framework Accelerate "$name.cpp" -o "$out/$name"
done
cd "$out"
ln -s ../data data
/usr/bin/otool -tvV search | awk '/^__Z5plain/ {keep=1} /^__Z5apple/ {keep=0} keep' > kernels.txt
./search > raw.csv 2>check.log || { cat check.log; exit 1; }
./extended > extended.csv
python3 "$src/summarize.py"
python3 "$src/analyze.py"
python3 "$src/verify.py" > proof.txt
./certificate >> proof.txt
cat check.log summary.csv proof.txt
