
import json
import sys
import time

import torch

sys.path.insert(0, "/content/auto_e2e/Model")
SHARD_DIRS = ['/content/ae2e_data/shard_part-0328a63a33c52218', '/content/ae2e_data/shard_part-04fd06281b35eb62']
CKPT = "C:/Users/Pixxi/.cache/huggingface/hub/models--AutowareFoundation--auto_e2e/snapshots/881e6a8367746da1eaae044a68077d0e7ce6fc1b/models/kitscenes-epoch-5/checkpoint.pt"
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
OUT = "/content/metrics_kitscenes_stateful_bf16.json"
RUN_LABEL = "kitscenes stateful batch-5 BF16 run (their val protocol, 110 samples)"

from data_parsing.pre_extracted import make_multi_dataset_loader
from model_components.auto_e2e import AutoE2E
from model_components.trajectory_planning.gru_planner import GRUPlanner
from training.reactive_multitask import ReactiveTrainingStage, reactive_model_kwargs
from training.reactive_stage_runner import (
    evaluate_reactive_multitask,
    inspect_reactive_checkpoint_identity,
)

device = torch.device("cuda")
print("GPU:", torch.cuda.get_device_name(0),
      "| capability:", torch.cuda.get_device_capability(0))
print("run:", RUN_LABEL)
print("checkpoint:", CKPT)

identity = inspect_reactive_checkpoint_identity(CKPT)
print("checkpoint identity OK:", identity["checkpoint_sha256"][:16], "...")
payload = torch.load(CKPT, map_location="cpu", weights_only=False)
config = payload["config"]
stage = ReactiveTrainingStage(config["training_stage"])
model = AutoE2E(
    backbone=str(config["backbone"]),
    embed_dim=int(config["embed_dim"]),
    is_pretrained=False,
    **reactive_model_kwargs(stage, num_views=int(config["num_views"])),
)
model.load_state_dict(payload["model_state_dict"])
params = sum(p.numel() for p in model.parameters())
print("stage:", stage.value, "| parameters:", params)
assert stage is ReactiveTrainingStage.KITSCENES_FINETUNE, stage
assert params == 79906522, params
assert isinstance(model.Reactive_E2E.TrajectoryPlanner, GRUPlanner)
model.to(device).eval()

# Their order (their evaluation task): the model goes to the
# device first, then the stateful cache is created from it.
cache = model.create_stateful_camera_fpn_cache()
print("stateful camera FPN cache created:", type(cache).__name__)

loader = make_multi_dataset_loader(
    SHARD_DIRS,
    batch_size=5,
    num_workers=0,
    split="all",
    val_fraction=0.0,
    shuffle=0,
    pin_memory=True,
    prefetch_factor=1,
    max_active_loaders=1,
    decode_future_frames=False,
    decode_front_camera_fpn=True,
)
start = time.time()
metrics = evaluate_reactive_multitask(
    model,
    loader,
    stage=stage,
    device=device,
    include_counterfactuals=True,
    include_route_swap_counterfactual=False,
    reuse_precomputed_image_bev=True,
    include_route_gradient=False,
    camera_fpn_cache=cache,
    inference_autocast_dtype=torch.bfloat16,
)
wall = round(time.time() - start, 1)
print("eval wall time (s):", wall)
print("inference_precision:", metrics.get("inference_precision"))
print("metrics top-level keys:", sorted(metrics.keys()))

traj = metrics["trajectory"]
print(f"--- {RUN_LABEL}: sample_count {metrics['sample_count']}")
for horizon in ("1s", "2s", "3s", "5s"):
    print(horizon,
          "ADE", traj.get(f"ade_{horizon}_m"),
          "FDE", traj.get(f"fde_{horizon}_m"),
          "n", traj.get(f"ade_{horizon}_sample_count"))
print("mean_abs_longitudinal_error_m:", traj.get("mean_abs_longitudinal_error_m"))
print("mean_abs_lateral_error_m:", traj.get("mean_abs_lateral_error_m"))
print("valid_horizon_coverage:", traj.get("valid_horizon_coverage"))
print("nonfinite_prediction_count:", traj.get("nonfinite_prediction_count"))

with open(OUT, "w") as handle:
    json.dump(metrics, handle, indent=2, default=str)
print("metrics written:", OUT)
info = {
    "run_label": RUN_LABEL,
    "gpu": torch.cuda.get_device_name(0),
    "capability": list(torch.cuda.get_device_capability(0)),
    "torch": torch.__version__,
    "eval_wall_time_s": wall,
    "config": {
        "include_counterfactuals": True,
        "include_route_swap_counterfactual": False,
        "reuse_precomputed_image_bev": True,
        "include_route_gradient": False,
        "camera_fpn_cache": "stateful (model.create_stateful_camera_fpn_cache())",
        "inference_autocast_dtype": "bfloat16",
        "batch_size": 5,
        "decode_front_camera_fpn": True,
    },
}
with open("/content/stateful_run_info.json", "w") as handle:
    json.dump(info, handle, indent=2)
print("STATEFUL EVAL DONE")
