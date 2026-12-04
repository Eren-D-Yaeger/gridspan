#!/usr/bin/env bash
set -euo pipefail
g++ -O3 -std=c++17 -Wall -Wextra core/beam_bench.cpp -o /tmp/beam_bench && /tmp/beam_bench
cd api && python -m pytest -v
