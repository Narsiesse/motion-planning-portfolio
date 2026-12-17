# AutoE2E Capstone Desk Check

This folder contains the desk machinery check for `autoe2e-capstone.ipynb`: it verifies the notebook format, embedded repair script, aggregator, and census without a GPU, and tests the aggregator's pooling, validation, and resumability checks.

Result: `all_ok` is true in the check summary. The notebook has 34 cells, 22 code, and the embedded census matches 117 partitions, 11035 samples. The identity check returns ADE@3s 0.41203834197737954 for the real 110-sample metrics.

Entry point: `capstone_desk_check.py` (with `capstone_aggregate.py` and `build_capstone.py`).
