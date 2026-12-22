#!/usr/bin/env bash
set -u
cd "$(dirname "$0")"
export PYTHONUTF8=1
rm -f carla-sensor-slice-results-dec22-v5.json
python3 run_carla_sensor_slice.py --self-test
