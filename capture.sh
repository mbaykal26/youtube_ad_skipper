#!/bin/bash
# Helper script to capture templates with correct display settings

export DISPLAY=:0
cd "$(dirname "$0")"

echo "Starting Template Capture Tool..."
echo "Make sure YouTube ad is visible on screen!"
python3 capture_template.py
