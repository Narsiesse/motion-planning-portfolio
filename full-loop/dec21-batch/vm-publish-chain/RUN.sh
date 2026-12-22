#!/bin/bash
set -e
cd "$(dirname "$0")"
export PYTHONUTF8=1
python3 run_publish_chain.py
