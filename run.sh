#!/bin/bash
# Helper script to run ad skipper with correct display settings

export DISPLAY=:0
cd "$(dirname "$0")"

echo "Starting YouTube Ad Skipper..."
python3 ad_skipper.py "$@"
