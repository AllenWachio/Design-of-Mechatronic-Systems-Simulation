#!/bin/bash
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONPATH="$DIR"
cd "$DIR"

echo "Running full simulation..."
/home/allen-wachio/.pyenv/versions/3.13.3/bin/python scripts/run_simulation.py
echo "Simulation outputs saved to results/results.png."
echo "Starting live animation..."
/home/allen-wachio/.pyenv/versions/3.13.3/bin/python scripts/run_live_simulation.py
