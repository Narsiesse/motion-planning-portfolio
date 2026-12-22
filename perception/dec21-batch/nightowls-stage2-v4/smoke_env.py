#!/usr/bin/env python3
"""Fresh-venv smoke: exact pins + real nms call + CUDA. Exit 1 = BLOCKED."""
import sys
print("[LAP smoke] importing torch/torchvision...", flush=True)
try:
    import torch, torchvision
    print(f"[LAP smoke] torch={torch.__version__} torchvision={torchvision.__version__}", flush=True)
    assert torch.__version__.split("+")[0] == "2.7.1", torch.__version__
    assert torchvision.__version__.split("+")[0] == "0.22.1", torchvision.__version__
    boxes = torch.tensor([[0., 0., 10., 10.], [1., 1., 11., 11.], [50., 50., 60., 60.]])
    keep = torch.ops.torchvision.nms(boxes, torch.tensor([0.9, 0.8, 0.7]), 0.5)
    assert keep.tolist() == [0, 2], keep.tolist()
    print(f"[LAP smoke] nms PASS cuda={torch.cuda.is_available()} "
          f"gpu={torch.cuda.get_device_name(0) if torch.cuda.is_available() else None}", flush=True)
    assert torch.cuda.is_available(), "BLOCKED_NO_CUDA"
    from PIL import Image  # noqa: F401
    print("[LAP smoke] PASS - env healthy, training can start", flush=True)
except Exception as e:
    print(f"BLOCKED_SMOKE {type(e).__name__}: {e}", flush=True)
    sys.exit(1)
