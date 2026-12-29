
import sys

import torch

sys.path.insert(0, "/content/auto_e2e/Model")
SHARD_DIRS = ['/content/ae2e_data/shard_part-0328a63a33c52218', '/content/ae2e_data/shard_part-04fd06281b35eb62']
# Windows local-port shim (finding F5): the vendor loader joins the
# shard dirs into native "C:\..." paths and hands them to webdataset
# as URLs; urlparse reads the drive letter as a URL scheme and
# webdataset has no handler for it ("no gopen handler defined").
# Register the plain local-file opener under the drive scheme.
# Data, protocol and metrics are untouched.
import os as _os
from webdataset.gopen import gopen_schemes as _gopen_schemes
_drive_scheme = _os.path.splitdrive(
    _os.path.abspath("/content"))[0].rstrip(":").lower()
if _drive_scheme and _drive_scheme not in _gopen_schemes:
    _gopen_schemes[_drive_scheme] = (
        lambda url, mode="rb", bufsize=8192, **kw:
        open(url, mode, buffering=bufsize))

from data_parsing.pre_extracted import make_multi_dataset_loader

loader = make_multi_dataset_loader(
    SHARD_DIRS,
    batch_size=5,
    num_workers=0,
    split="all",
    val_fraction=0.0,
    shuffle=0,
    pin_memory=False,
    prefetch_factor=1,
    max_active_loaders=1,
    decode_future_frames=False,
    decode_front_camera_fpn=True,
)
item = next(iter(loader))
if isinstance(item, tuple):
    batch, projection, geometry_type = item
else:
    batch, projection, geometry_type = item, None, "pseudo"
print("geometry:", geometry_type)
for key in sorted(batch):
    value = batch[key]
    print(key, tuple(value.shape) if torch.is_tensor(value) else type(value).__name__)

# The stateful batch contract, mirrored from their runner
# (reactive_stage_runner.py) - the same checks, on batch one.
raw_uids = batch.get("split_group_uid")
if isinstance(raw_uids, str):
    uids = [raw_uids]
else:
    uids = [str(v) for v in raw_uids]
batch_size = len(batch["sample_uid"]) if "sample_uid" in batch else len(uids)
print("batch size:", batch_size, "| scene uids in batch:", sorted(set(uids)))
assert len(uids) == batch_size, "stream ID count differs from batch size"
assert len(set(uids)) == 1, "stateful requires ONE scene per batch"

frame_index = batch["source_frame_index"].reshape(-1)
interval = batch["source_frame_interval_us"].reshape(-1)
indices = [int(v) for v in frame_index.tolist()]
intervals = {int(v) for v in interval.tolist()}
print("source frame indices:", indices)
print("source frame intervals (us):", intervals)
assert all(b == a + 1 for a, b in zip(indices, indices[1:])), \
    "stateful requires consecutive source frames in a batch"
assert len(intervals) == 1, "stateful requires a single source cadence"
interval_us = intervals.pop()
assert 500000 % interval_us == 0, "source cadence is off the T8 grid"
lane_stride = 500000 // interval_us
print("lane stride at this cadence:", lane_stride)
assert batch_size <= lane_stride, "batch exceeds the cache lane stride"

fpn_tile = batch.get("front_camera_fpn_tile")
fpn_avail = batch.get("front_camera_fpn_available")
print("front_camera_fpn_tile:", None if fpn_tile is None else tuple(fpn_tile.shape))
assert fpn_tile is not None, "no front FPN tile decoded - decode flag or data fault"
assert fpn_avail is not None and bool(
    torch.as_tensor(fpn_avail, dtype=torch.bool).all()
), "stateful requires an exact Front companion for every sample"
print("STATEFUL BATCH PROBE OK")
