#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -c 'import numpy, faiss; print("NumPy",numpy.__version__,"Faiss",faiss.__version__)'
bash run.sh
bash run_scale.sh
