#!/usr/bin/env python3
"""Builder for autoe2e-capstone.ipynb. Assembles the notebook
from reviewed parts: setup cells carried from the proven
stateful notebook, the census table and aggregator module
from capstone-desk-check/, and the Fix A repair script from
the staged file (embedded verbatim)."""
import json
from pathlib import Path

STAGE = Path("/home/hatch/workspace/goals/motion-planning-learning-portfolio"
             "/files/showpiece-staging/autoe2e")
CENSUS = json.loads((STAGE / "capstone-desk-check" / "capstone_census.json").read_text())
AGGREGATOR_SRC = (STAGE / "capstone-desk-check" / "capstone_aggregate.py").read_text()
REPAIR_SRC = (STAGE / "repair_nuplan_checkpoint.py").read_text()

cells = []

def md(text):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": text})

def code(text):
    cells.append({"cell_type": "code", "execution_count": None,
                  "metadata": {}, "outputs": [], "source": text})

# ---------------------------------------------------------------- §0
md(r"""# AutoE2E CAPSTONE — the full official protocol: both checkpoints, all 11,035 samples

**What this session is.** The capstone of the AutoE2E exhibit:
the vendor's official KITScenes val evaluation, in full, on
the public release — **both** published checkpoints
(`kitscenes-epoch-5` and `nuplan-epoch-5`), **all 11,035
samples** (the 117 official val partitions, every frame of
the 117 validation scenes), under their exact evaluator
protocol at the pinned revision
`40a75cf8a26b60f6b094125e3924fe0bdb427b02`:

- batch size **5**, **stateful camera FPN cache** ON,
  **BF16** autocast (their precision policy),
- their val route-usage policy: counterfactuals **ON**,
  route swap OFF, route gradient OFF, precomputed image
  BEV reused,
- the evaluator is their `evaluate_reactive_multitask`,
  called exactly as their evaluation task calls it.

**Why it is built per-partition.** Their Flyte task makes
one monolithic call spanning all 117 partitions. No Colab
session lives long enough for that, so this notebook
decomposes the run into 234 units (117 partitions × 2
checkpoints), each one a full vendor-evaluator run over a
single partition, each writing its own metrics file the
moment it finishes. A restart — kernel, session, or
machine — skips every finished unit, prints a SKIP line
for each, and continues where the record stops. The
aggregation (§8) pools the per-partition metrics with the
evaluator's own sum-over-count arithmetic: exact for the
full trajectory block and the sample identity; the one
labelled exception (route IoU family) is fenced in §8 and
in the build note.

**Claim fences — read before quoting any number.**

- The like-for-like references are the vendor's published
  full-set figures: kitscenes ADE @ 3 s
  **0.744916487594762** (its report.json table, 11,035
  samples) and nuplan ADE @ 3 s **0.915** (11,035
  samples). They live in their own fields in §8's summary.
  The capstone's numbers are measured here; the delta is
  the result.
- The scoped numbers from the earlier sessions
  (0.4136 / 0.41204 kitscenes, 0.7634 nuplan — all at
  **110 samples**) are different measurements of subsets
  under partly different protocols. Never quote them
  against the capstone, or the reverse.
- The nuplan arm runs on the **Fix A repaired artifact**
  (§4): the published file carries no `metrics_sha256`,
  so their own inspector rejects it; the repair inserts
  the digest their method computes from the payload —
  no weights touched — and their **unmodified** inspector
  then accepts it. No vendor code is patched anywhere in
  this notebook.
- The Flyte/S3 orchestration and MLflow publication do
  not run here (his Nov 18 ruling: the claim is the
  number under their exact evaluator protocol; the
  orchestrator produces no part of the number).
- Ground truth in the shards carries the upstream
  issue-#210 caveat (older coordinate conversion), and
  the evaluation is open-loop only.

**How a session runs.**

1. Set the runtime first: **Runtime > Change runtime type
   > GPU**, L4 or A100 class (compute capability ≥ 8.0 —
   the BF16 gate in §3 stops the run on anything less).
2. **Resuming?** Upload the previous session's
   `capstone_outputs.zip` to `/content` before Run all —
   §1 restores it and the driver skips those units.
3. **Run all.** Setup and gates run first (revision,
   BF16, checkpoint SHA-256, Fix A, census); the driver
   (§7) then works through the missing units. Its knobs
   (arms, max partitions, time budget) sit at the top of
   the driver cell — set them before running if this
   session takes a bounded bite.
4. **Before closing the tab:** §9 packs
   `capstone_outputs.zip` — download it from the Files
   panel. It is small (metrics only) and it is the ONLY
   carry-over between sessions: Colab wipes `/content`
   when the runtime dies.

Built with AI assistance (Beulah), directed, run, and
reviewed by Narsiesse — assistance labelled openly, per
his standing rule. Build record and predictions:
`autoe2e-capstone-build-note.md` beside this notebook.
""")

# ---------------------------------------------------------------- §1
md(r"""## 1. Environment: a Python 3.12 venv

The pinned PyTorch (torch==2.7.1 in requirements.txt) has **no
wheels for Python 3.13+** — the repo README's own warning. So
nothing installs into the notebook's default kernel. Everything
real runs under a Python 3.12 virtual environment at
`/content/e2e-env`, exactly the route TRIAL.md documents
(Step 4: `python3 -m venv`, then `make setup` inside it).

The restore cell after the venv runs is the resumability
front door: if a previous session's `capstone_outputs.zip`
was uploaded to `/content`, it is unpacked here and every
finished unit inside it will be skipped — and named — by
the driver in section 7.
""")

code(r"""import sys
print("notebook kernel python:", sys.version.split()[0], "(report only - nothing installs here)")
!which python3.12 || study "NO python3.12 on PATH"
!nvidia-smi -L || study "NO GPU VISIBLE - stop and set Runtime > Change runtime type > GPU first"
""")

code(r"""import subprocess

try:
    result = subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True)
    gpu_list = result.stdout.strip()
    gpu_ok = result.returncode == 0 and "GPU 0" in result.stdout
except FileNotFoundError:
    # CPU-only runtime: nvidia-smi does not exist at all.
    gpu_list = ""
    gpu_ok = False
print(gpu_list)
assert gpu_ok, (
    "NO GPU on this machine - stop here. Runtime > Disconnect and "
    "delete runtime, reconnect, and check this cell again before "
    "running the rest."
)
print("GPU GATE PASSED")
""")

code(r"""# Create the venv. If the venv module is missing, install it and retry (the || branch).
!python3.12 -m venv /content/e2e-env || (sudo apt-get update -qq && sudo apt-get install -y -qq python3.12-venv && python3.12 -m venv /content/e2e-env)
!/content/e2e-env/bin/python --version
""")

code(r"""# RESTORE - unpack a previous session's outputs, if present.
# The pack cell (section 9) stores the results tree as
# capstone_results/... inside the zip, so extracting at
# /content restores it in place. The driver in section 7
# validates and skips every finished unit it finds.
import zipfile
from pathlib import Path

zip_path = Path("/content/capstone_outputs.zip")
results_dir = Path("/content/capstone_results")
if zip_path.exists():
    with zipfile.ZipFile(zip_path) as archive:
        archive.extractall("/content")
    restored = []
    if results_dir.exists():
        restored = sorted(
            str(p.relative_to(results_dir))
            for p in results_dir.rglob("metrics_*.json"))
    print(f"RESTORED {len(restored)} finished units from {zip_path.name}:")
    for name in restored:
        print("  ", name)
    print("the driver will verify and SKIP each of these - watch for its SKIP lines")
else:
    print("no /content/capstone_outputs.zip found - fresh start, nothing to restore")
""")

# ---------------------------------------------------------------- §2
md(r"""## 2. Clone the repo at the pinned revision

The checkpoint was trained against this exact revision (the model
card's quick start names it). Any other revision is a different
experiment.
""")

code(r"""!test -d /content/auto_e2e || git clone https://github.com/autowarefoundation/auto_e2e /content/auto_e2e
!git -C /content/auto_e2e fetch origin 40a75cf8a26b60f6b094125e3924fe0bdb427b02
!git -C /content/auto_e2e checkout 40a75cf8a26b60f6b094125e3924fe0bdb427b02
!git -C /content/auto_e2e rev-parse HEAD
""")

code(r"""import subprocess

head = subprocess.run(
    ["git", "-C", "/content/auto_e2e", "rev-parse", "HEAD"],
    capture_output=True, text=True,
).stdout.strip()
print("HEAD:", head)
assert head == "40a75cf8a26b60f6b094125e3924fe0bdb427b02", (
    "PINNED REVISION NOT CHECKED OUT - stop and report"
)
print("PINNED REVISION GATE PASSED")
""")

# ---------------------------------------------------------------- §3
md(r"""## 3. Install the pinned dependencies (the Makefile's own setup command)

The Makefile's `setup` target is one line:
`pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/$(TORCH_CHANNEL)`.
We run that line directly with the venv's pip — same command, no
`make` dependency. Channel **cu126** for Colab's current CUDA
drivers; if the torch download fails, cu118 is the repo's
documented example channel — change cu126 to cu118 and re-run
this cell only.
""")

code(r"""!/content/e2e-env/bin/pip install -r /content/auto_e2e/requirements.txt --extra-index-url https://download.pytorch.org/whl/cu126
!/content/e2e-env/bin/python -c "import torch; print('torch', torch.__version__, '| CUDA available:', torch.cuda.is_available())"
""")

md(r"""### Extra gate — this session requires native BF16 (an L4-class GPU)

Their runner raises unless the GPU's compute capability is at
least 8.0, because BF16 autocast requires native hardware
support. A T4 is 7.5 and **cannot** run this session. This cell
checks with torch and stops loudly on the wrong GPU — better
here, before the checkpoint download, than at the eval.
""")

code(r"""import torch

assert torch.cuda.is_available(), (
    "NO GPU - stop here. Runtime > Change runtime type > GPU (L4) first"
)
name = torch.cuda.get_device_name(0)
cap = torch.cuda.get_device_capability(0)
print("GPU:", name, "| capability:", cap)
assert cap[0] >= 8, (
    f"THIS SESSION NEEDS AN L4-CLASS GPU (compute capability >= 8.0); "
    f"this is {name} at {cap[0]}.{cap[1]} - their stateful/BF16 path "
    "cannot run here. Disconnect and reconnect with an L4 runtime."
)
assert torch.cuda.is_bf16_supported(), "torch reports no BF16 support on this GPU"
print("BF16 GATE PASSED - native bfloat16 available")
""")

# ---------------------------------------------------------------- §4
md(r"""## 4. Both checkpoints, SHA-256 verified before use (hard gate)

Downloads `models/kitscenes-epoch-5/checkpoint.pt` and
`models/nuplan-epoch-5/checkpoint.pt`, each compared against
the release's own `SHA256SUMS` — the card's instruction is
`sha256sum -c SHA256SUMS`; this is the same check, scoped to
the two files we fetched — and then against the hashes on
record from the earlier sessions. A mismatch stops the
session: do not load an unverified checkpoint.

**Then Fix A.** The published nuplan file was saved in an
older format with no embedded `metrics_sha256`, so their
evaluation inspector rejects it (the Nov 17 finding; their
training loader accepts the same file through a legacy
path). The repair — proven Nov 21, where the repaired
artifact and the legacy path produced the identical number
(delta 0.0) — computes the missing digest from the payload
by their own method and inserts it. No tensor, config
value, or metrics value is touched; the script proves the
config and model-state digests are unchanged. The cells
below embed that script verbatim, run it on a fresh copy,
assert the repaired file's SHA-256 equals the value on
record (`485d4b88…a574d`), and then prove the point with
their **unmodified** inspector: the original file must
still raise the Nov 17 error (the control), and the
repaired file must pass with no warning. The nuplan arm
therefore runs through pristine vendor code end to end;
only the artifact copy carries the inserted digest.
""")

code(r"""!pip install -q huggingface_hub
import hashlib
from huggingface_hub import hf_hub_download

HF_REPO = "AutowareFoundation/auto_e2e"

sums = {}
sums_path = hf_hub_download(HF_REPO, "SHA256SUMS")
for line in open(sums_path):
    parts = line.split()
    if len(parts) == 2:
        sums[parts[1].lstrip("*")] = parts[0]

def sha256_of_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def download_verified(rel, on_record):
    expected = sums.get(rel)
    print(rel)
    print("  expected sha256 (SHA256SUMS):", expected)
    assert expected, f"{rel} not found in SHA256SUMS - stop and report"
    path = hf_hub_download(HF_REPO, rel)
    actual = sha256_of_file(path)
    print("  actual sha256:               ", actual)
    assert actual == expected, "SHA-256 MISMATCH - do not use this checkpoint"
    assert actual == on_record, "SHA-256 differs from the value on record - stop and report"
    print("  SHA-256 VERIFIED - matches the release sums and the record")
    return path

CKPT_KIT = download_verified(
    "models/kitscenes-epoch-5/checkpoint.pt",
    "120a21639d9767d512eea645be0a83b01476c9e0366a8b957ac51b7ead1bd762")
CKPT_NUP = download_verified(
    "models/nuplan-epoch-5/checkpoint.pt",
    "ca8b43d7a777d6fd9195bb253d1452f3cd645f7aab3bd0e36b1f74ffb31df29b")
print("both checkpoints downloaded and verified")
""")

code("REPAIR_SCRIPT = " + repr(REPAIR_SRC) + r"""

# Fix A, step 1: write the repair script (embedded verbatim;
# byte-compared against the staged deliverable at build time)
# and stage its input - a fresh copy of the verified download.
# The script re-verifies the input pin itself before touching
# anything, and never overwrites the original.
import hashlib
import shutil
from pathlib import Path
from huggingface_hub import hf_hub_download

Path("/content/repair_nuplan_checkpoint.py").write_text(REPAIR_SCRIPT)
print("repair script written:", len(REPAIR_SCRIPT), "chars")

CKPT_NUP_DL = hf_hub_download(
    "AutowareFoundation/auto_e2e",
    "models/nuplan-epoch-5/checkpoint.pt",
)
INPUT = Path("/content/nuplan_repair_input.pt")
shutil.copyfile(CKPT_NUP_DL, INPUT)
digest = hashlib.sha256(INPUT.read_bytes()).hexdigest()
print("repair input:", INPUT)
print("repair input sha256:", digest)
assert digest == "ca8b43d7a777d6fd9195bb253d1452f3cd645f7aab3bd0e36b1f74ffb31df29b", (
    "the repair input is not the pinned published artifact - stop and report"
)
print("input is the pinned artifact; the repair script re-verifies this itself")
""")

code(r"""!/content/e2e-env/bin/python /content/repair_nuplan_checkpoint.py /content/nuplan_repair_input.pt --output /content/nuplan_repaired.pt
""")

code(r"""# Fix A, step 2: the repaired file must hash to the value on
# record from the Nov 21 proof run, and the result is filed
# into the capstone results tree.
import hashlib
import json
from pathlib import Path

repaired = Path("/content/nuplan_repaired.pt")
assert repaired.exists(), (
    "the repair script did not produce /content/nuplan_repaired.pt - "
    "read its output above before going on"
)
digest = hashlib.sha256(repaired.read_bytes()).hexdigest()
print("repaired file sha256:  ", digest)
print("pinned original sha256: ca8b43d7a777d6fd9195bb253d1452f3cd645f7aab3bd0e36b1f74ffb31df29b")
print("on record (Nov 21):     485d4b88f24f358b2995e021b0b91235f46d8b55ab90c17fd0e828d5d35a574d")
assert digest == "485d4b88f24f358b2995e021b0b91235f46d8b55ab90c17fd0e828d5d35a574d", (
    "the repaired file does not match the Nov 21 record - stop and report"
)
print("REPAIRED FILE MATCHES THE RECORD - the same repaired artifact the fix proof graded")
Path("/content/capstone_results").mkdir(parents=True, exist_ok=True)
json.dump(
    {"repaired_path": str(repaired), "repaired_sha256": digest},
    open("/content/capstone_results/fix_a_repair_result.json", "w"),
    indent=2,
)
print("REPAIR OUTPUT RECORDED")
""")

code(r"""# Fix A, step 3: write the pristine-inspector proof script.
# Control first (the original must still raise), then the
# repaired file (must pass on its digests, no warning).
import textwrap
from pathlib import Path
from huggingface_hub import hf_hub_download

CKPT_NUP_DL = hf_hub_download(
    "AutowareFoundation/auto_e2e",
    "models/nuplan-epoch-5/checkpoint.pt",
)
script = r'''
import io
import json
import sys
from contextlib import redirect_stdout

sys.path.insert(0, "/content/auto_e2e/Model")
from training.reactive_stage_runner import inspect_reactive_checkpoint_identity

ORIGINAL = "__CKPT_NUP__"
REPAIRED = "/content/nuplan_repaired.pt"

def run(path, label):
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            identity = inspect_reactive_checkpoint_identity(path)
    except Exception as error:
        print(f"--- {label}: RAISED {type(error).__name__}: {error}")
        out = buf.getvalue()
        if out.strip():
            print(out.strip())
        return False, out, f"{type(error).__name__}: {error}", None
    out = buf.getvalue()
    print(f"--- {label}: ACCEPTED")
    print(out.strip() if out.strip() else "(nothing printed - no warning)")
    for key in sorted(identity):
        print(" ", key, identity[key])
    return True, out, None, identity

ok_orig, out_orig, err_orig, _ = run(ORIGINAL, "nuplan-epoch-5 ORIGINAL, PRISTINE inspector")
assert not ok_orig, "control failed: the pristine inspector must still reject the original file"
assert err_orig is not None and "metrics_sha256 does not match" in err_orig, \
    f"control failed: expected the Nov 17 metrics error, got: {err_orig}"
print("control holds: pristine inspector rejects the original - the Nov 17 failure, reproduced")

ok_rep, out_rep, _, _ = run(REPAIRED, "nuplan REPAIRED, PRISTINE inspector")
assert ok_rep, "the repaired file must pass the unmodified inspector"
assert "WARNING" not in out_rep, \
    "the repaired file must pass on its digests - no legacy path, no warning"
print("repaired file: all three digests pass the UNMODIFIED inspector - as designed")

json.dump(
    {
        "nuplan_original_pristine_inspector": {"accepted": False, "error": err_orig},
        "nuplan_repaired_pristine_inspector": {"accepted": True, "legacy_warning": False},
    },
    open("/content/capstone_results/fix_a_inspector_results.json", "w"),
    indent=2,
)
print("FIX A INSPECTOR PROOF DONE")
'''
Path("/content/fix_a_inspector_test.py").write_text(
    textwrap.dedent(script).replace("__CKPT_NUP__", CKPT_NUP_DL))
print("pristine inspector test script written")
""")

code(r"""!/content/e2e-env/bin/python /content/fix_a_inspector_test.py
""")

# ---------------------------------------------------------------- §5
md(r"""## 5. The census — the official 117 partitions, verified in-session

The release's global manifest lists **140 partitions /
13,525 samples** — more than the official val set. The
official set is the 117 scenes of the pinned KITScenes SDK
val split. The table embedded in the next cell was built at
the desk (Nov 26): every partition was mapped to its scene
from its shard's own first sample UID, and the partitions
whose scene is in the SDK val split were selected —
**117 partitions, 11,035 samples, exact**, with the scene
set's digest equal to their pinned constant
`KITSCENES_STANDARD_VAL_SCENE_UID_SHA256` and zero overlap
with their train split (the two checks their official-val
gate performs). Each partition's shard and frame-pool
SHA-256 in the table is the hub's own LFS hash for that
file; for the two scoped partitions these equal the hard
pins the earlier notebooks verified at download.

The cell re-verifies the table in-session, against the
live manifest (sample counts), the vendored split files
(their SHA-pinned digests, read from the pinned checkout),
and the split identity — and assembly (further down)
re-probes each downloaded shard's scene from its own
bytes and asserts it against the table before use.

Assembly is per-partition and resumable in the same way:
a partition whose directory already carries a manifest
matching the table (counts, pool hash, file sizes) is
reused; otherwise the shard and pool are downloaded,
SHA-256-gated against the table, and given the same
synthesized manifest the scoped notebooks used — labelled
inside the directory as our assembly of the unmodified
release files.
""")

code("import hashlib, json\nfrom pathlib import Path\nfrom huggingface_hub import hf_hub_download\n\n"
     "CENSUS = json.loads(" + repr(json.dumps(CENSUS)) + ")\n"
     "CENSUS_PARTITIONS = CENSUS[\"partitions\"]\n"
     "CENSUS_BY_ID = {e[\"partition\"]: e for e in CENSUS_PARTITIONS}\n"
     r"""
DL = Path("/content/ae2e_data/dl")
DL.mkdir(parents=True, exist_ok=True)

def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def fetch(filename):
    return Path(hf_hub_download(
        repo_id="AutowareFoundation/auto_e2e",
        filename=filename,
        local_dir=str(DL),
    ))

# 1) the live global manifest agrees with the table's counts
manifest_src = fetch("datasets/kitscenes-val/v3.5/shards/manifest.json")
global_manifest = json.loads(manifest_src.read_text())
GLOBAL_BY_ID = {p["partition_id"]: p for p in global_manifest["partitions"]}
print("global manifest partitions:", len(global_manifest["partitions"]),
      "| census partitions:", len(CENSUS_PARTITIONS))
for entry in CENSUS_PARTITIONS:
    live = GLOBAL_BY_ID.get(entry["partition"])
    assert live is not None, f"{entry['partition']} absent from the live manifest"
    assert live["sample_count"] == entry["samples"], (
        f"{entry['partition']}: live manifest count {live['sample_count']} "
        f"!= census {entry['samples']}")
print("sample counts: census == live global manifest, all 117")

# 2) the vendored split files are the pinned ones, and the
# census scene set IS the SDK val split (their gate's checks)
SPLIT_DIR = Path("/content/auto_e2e/Model/data_parsing/kit_scenes/"
                 "pinned_splits/default_geo_split_v1_0")
val_bytes = (SPLIT_DIR / "validation.txt").read_bytes()
train_bytes = (SPLIT_DIR / "train.txt").read_bytes()
assert hashlib.sha256(val_bytes).hexdigest() == \
    "4a78dd31f4340e0e7953b7c117e83f80d1cd99f22a0ca127c4eb5c60cad70a21", \
    "vendored validation split differs from their pin"
assert hashlib.sha256(train_bytes).hexdigest() == \
    "e50314410398b67f9960a0c5f0449e7aea271037706bad08e6898862574f2bf6", \
    "vendored train split differs from their pin"
val_scenes = {"kitscenes-" + line.strip()
              for line in val_bytes.decode("ascii").splitlines() if line.strip()}
train_scenes = {"kitscenes-" + line.strip()
                for line in train_bytes.decode("ascii").splitlines() if line.strip()}
census_scenes = {e["scene"] for e in CENSUS_PARTITIONS}
assert census_scenes == val_scenes, "census scenes != SDK val split"
scene_digest = hashlib.sha256(
    "\n".join(sorted(census_scenes)).encode("utf-8")).hexdigest()
assert scene_digest == "421858c6c6767deb6b486cc8d64628a7dd5eded25858e4d2a8354af15f4c369a", \
    "scene set digest != their pinned KITSCENES_STANDARD_VAL_SCENE_UID_SHA256"
assert not (census_scenes & train_scenes), "val selection overlaps the train split"
total = sum(e["samples"] for e in CENSUS_PARTITIONS)
assert len(CENSUS_PARTITIONS) == 117 and total == 11035, (len(CENSUS_PARTITIONS), total)
print("scene identity: census == SDK val split; digest matches their pinned constant;")
print("zero train overlap; 117 partitions / 11,035 samples - CENSUS VERIFIED")

Path("/content/capstone_results").mkdir(parents=True, exist_ok=True)
Path("/content/capstone_results/census.json").write_text(json.dumps(CENSUS, indent=1))
print("census written to the results tree")
""")

md(r"""### Common code — validation and pooled aggregation

The cell below is the capstone's shared machinery: what
counts as a finished unit, and how per-partition metrics
pool into an arm's result. It is embedded verbatim from
the file the desk machinery check tested
(`capstone-desk-check/capstone_aggregate.py` in the build
record) — the shipped code is the tested code. The driver
(§7) uses its validation; the grading cell (§8) uses its
aggregation.
""")

code(AGGREGATOR_SRC)

code(r"""# Assembly - one partition at a time, on demand, verified.
# Reuses the scoped notebooks' assembly exactly (same
# synthesized manifest, same gates), parameterized by the
# census entry; the scene is re-probed from the downloaded
# shard's own first meta record and asserted against the
# census - the bytes must agree with the table.
import json, shutil, tarfile
from pathlib import Path

def assemble_partition(entry):
    partition = entry["partition"]
    shard_dir = Path(f"/content/ae2e_data/shard_{partition}")
    shard_dst = shard_dir / entry["shard"]
    pool_dst = shard_dir / "frame_pool.tar"
    manifest_path = shard_dir / "manifest.json"
    if manifest_path.exists() and shard_dst.exists() and pool_dst.exists():
        try:
            man = json.loads(manifest_path.read_text())
            if (man.get("total_samples") == entry["samples"]
                    and man.get("frame_pool_archive_sha256") == entry["pool_sha256"]
                    and shard_dst.stat().st_size == entry["shard_bytes"]
                    and pool_dst.stat().st_size == entry["pool_bytes"]):
                print(partition, ": already assembled (manifest + sizes verified)",
                      flush=True)
                return str(shard_dir)
        except Exception:
            pass  # fall through and assemble fresh
    shard_dir.mkdir(parents=True, exist_ok=True)
    shard_src = fetch(f"datasets/kitscenes-val/v3.5/shards/{entry['shard']}")
    pool_src = fetch(f"datasets/kitscenes-val/v3.5/pool/{partition}/frame_pool.tar")
    shutil.copyfile(shard_src, shard_dst)
    shutil.copyfile(pool_src, pool_dst)
    assert sha256_of(shard_dst) == entry["shard_sha256"], f"{partition} shard SHA mismatch"
    assert sha256_of(pool_dst) == entry["pool_sha256"], f"{partition} pool SHA mismatch"
    print(partition, ": download SHA-256 verified", flush=True)

    with tarfile.open(pool_dst, "r:") as archive:
        members = [m for m in archive.getmembers() if m.isfile()]
    assert all(m.name.endswith(".jpg") for m in members)
    print(partition, ": frame pool frames:", len(members), flush=True)

    live = GLOBAL_BY_ID[partition]
    assert live["sample_count"] == entry["samples"]
    manifest = {
        "adapter_synthesized": "Assembled by the AutoE2E capstone "
            "notebook from the public HF release layout. Data bytes "
            "are the unmodified release files, SHA-256-verified at "
            "download.",
        "dataset": "kitscenes-val",
        "dataset_version": "v3.5",
        "source_split": "val",
        "data_role": "benchmark",
        "partition_id": partition,
        "total_samples": entry["samples"],
        "geometry_type": "pinhole",
        "has_map": True,
        "has_navigation": True,
        "has_reactive_navigation": True,
        "has_route_reconstruction": True,
        "has_trajectory_xy": True,
        "shard_names": [entry["shard"]],
        "frame_pool_archive": "frame_pool.tar",
        "frame_pool_archive_sha256": sha256_of(pool_dst),
        "frame_pool_frame_count": len(members),
        "global_manifest_partition": live,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2))

    scene_found = None
    with tarfile.open(shard_dst, "r:") as archive:
        for member in archive:
            if member.name.endswith(".meta.json"):
                meta = json.load(archive.extractfile(member))
                scene_found = meta.get("split_group_uid")
                break
    assert scene_found == entry["scene"], (
        f"{partition}: shard scene {scene_found} != census {entry['scene']}")
    print(partition, ": scene probe matches the census:", scene_found, flush=True)
    return str(shard_dir)

print("assembly function ready")
""")

# ---------------------------------------------------------------- §6
md(r"""## 6 — Probe one batch through the stateful loader

Their runner asserts a strict contract on **every** stateful
batch (`reactive_stage_runner.py`, read at the pinned
revision): all samples from **one scene** (`split_group_uid`),
source frame indices **consecutive**, a **single source
cadence** that divides the T8 grid (500,000 µs), batch size no
larger than the lane stride that cadence implies, and an
**exact front-camera FPN companion** for every sample.

The probe below (the stateful notebook's, unchanged) builds
the loader exactly as the eval will — batch 5,
`decode_front_camera_fpn=True` — over ONE partition, takes
the first batch, and checks it against the contract. The
driver (§7) runs it once per session, on the first pending
partition, before the first eval spends real time. Seconds,
instead of a failure deep into an eval. If it fails, that is
a finding about our data assembly: stop and report the
printed values.
""")

code(r"""import subprocess
import textwrap
from pathlib import Path

PROBE_TEMPLATE = r'''
import sys

import torch

sys.path.insert(0, "/content/auto_e2e/Model")
SHARD_DIRS = __SHARD_DIRS__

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
'''

def run_probe(shard_dir):
    Path("/content/probe_stateful_batch.py").write_text(
        textwrap.dedent(PROBE_TEMPLATE).replace(
            "__SHARD_DIRS__", repr([shard_dir])))
    print("stateful probe script written for", shard_dir, flush=True)
    result = subprocess.run(
        ["/content/e2e-env/bin/python", "-u",
         "/content/probe_stateful_batch.py"])
    assert result.returncode == 0, (
        "STATEFUL BATCH PROBE FAILED on this partition - stop and "
        "report the printed values; do not start the eval")
    print("probe passed for", shard_dir, flush=True)

print("probe function ready")
""")

# ---------------------------------------------------------------- §7
md(r"""## 7 — The resumable driver: per-partition evals, both checkpoints

Each unit of work is one partition under one checkpoint.
The generated eval script is their evaluation task's
construction (the stateful notebook's, adapted per unit):
checkpoint identity check first; the model built from the
payload's own config; the GRU-planner assert; the model
moved to the device, **then** the stateful cache created
from it; the loader at batch 5 with front-FPN decode on;
`evaluate_reactive_multitask` with their val policy —
counterfactuals ON, route swap OFF, precomputed image BEV
reused, route gradient OFF, BF16 autocast. Two arm
differences, both fenced in the build note: the kitscenes
arm also asserts the stage and the verified parameter
count (79,906,522), as every scoped run did; the nuplan
arm takes its stage from the payload config (their
official task refuses non-KITSCENES_FINETUNE checkpoints
outright) and runs on the Fix A repaired artifact.

Before a unit's outputs are kept, the script cross-checks
them against the data side with the vendor's own inventory
function: the inventory's sample count and sample-UID
digest must equal the metrics' own values — the same
cross-check their official task performs monolithically.
Outputs are written to temporary names and renamed, so a
unit killed mid-write never looks finished.

The driver validates every existing unit before skipping
it and prints a SKIP line for each — a restart says what
it is skipping and why it trusts it. A unit that fails
stops the loop loudly. Knobs at the top of the driver
cell: which arms, how many partitions this session, a
time budget. Progress prints carry the measured pace and
an ETA recomputed from it.
""")

code(r"""import textwrap
from pathlib import Path

EVAL_TEMPLATE = r'''
import json
import os
import sys
import time

import torch

sys.path.insert(0, "/content/auto_e2e/Model")
SHARD_DIRS = __SHARD_DIRS__
CKPT = "__CKPT__"
OUT = "__OUT__"
INV_OUT = "__INV_OUT__"
RUN_LABEL = "__RUN_LABEL__"
PARTITION = "__PARTITION__"
EXPECTED_SAMPLES = __EXPECTED_SAMPLES__
STAGE_MODE = "__STAGE_MODE__"
CKPT_LABEL = "__CKPT_LABEL__"

from data_parsing.pre_extracted import (
    discover_split_inventory,
    make_multi_dataset_loader,
)
from model_components.auto_e2e import AutoE2E
from model_components.trajectory_planning.gru_planner import GRUPlanner
from training.reactive_multitask import ReactiveTrainingStage, reactive_model_kwargs
from training.reactive_stage_runner import (
    evaluate_reactive_multitask,
    inspect_reactive_checkpoint_identity,
)

def write_atomic(path, payload):
    tmp = path + ".tmp"
    with open(tmp, "w") as handle:
        json.dump(payload, handle, indent=2, default=str)
    os.replace(tmp, path)

device = torch.device("cuda")
print("GPU:", torch.cuda.get_device_name(0),
      "| capability:", torch.cuda.get_device_capability(0), flush=True)
print("run:", RUN_LABEL, flush=True)
print("checkpoint:", CKPT, flush=True)

identity = inspect_reactive_checkpoint_identity(CKPT)
print("checkpoint identity OK:", identity["checkpoint_sha256"][:16], "...", flush=True)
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
print("stage:", stage.value, "| parameters:", params, flush=True)
if STAGE_MODE == "kitscenes":
    assert stage is ReactiveTrainingStage.KITSCENES_FINETUNE, stage
    assert params == 79906522, params
assert isinstance(model.Reactive_E2E.TrajectoryPlanner, GRUPlanner)
model.to(device).eval()

# Their order (their evaluation task): the model goes to the
# device first, then the stateful cache is created from it.
cache = model.create_stateful_camera_fpn_cache()
print("stateful camera FPN cache created:", type(cache).__name__, flush=True)

loader = make_multi_dataset_loader(
    SHARD_DIRS,
    batch_size=5,
    num_workers=2,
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
print("eval wall time (s):", wall, flush=True)
print("inference_precision:", metrics.get("inference_precision"), flush=True)

traj = metrics["trajectory"]
print(f"--- {RUN_LABEL}: sample_count {metrics['sample_count']}", flush=True)
for horizon in ("1s", "2s", "3s", "5s"):
    print(horizon,
          "ADE", traj.get(f"ade_{horizon}_m"),
          "FDE", traj.get(f"fde_{horizon}_m"),
          "n", traj.get(f"ade_{horizon}_sample_count"), flush=True)
print("valid_horizon_coverage:", traj.get("valid_horizon_coverage"), flush=True)
print("nonfinite_prediction_count:", traj.get("nonfinite_prediction_count"), flush=True)

# Their own cross-check, decomposed: the packed inventory of
# the data side must agree with the measurement side on the
# exact set measured - same count, same UID digest.
inventory = discover_split_inventory(SHARD_DIRS, allow_single_group=True)
assert inventory.sample_count == metrics["sample_count"] == EXPECTED_SAMPLES, (
    inventory.sample_count, metrics["sample_count"], EXPECTED_SAMPLES)
assert inventory.sample_uid_digest == metrics["sample_uid_sha256"], (
    "inventory digest != metrics digest - the measured set is "
    "not the packed set; nothing is kept")
assert len(inventory.group_uids) == 1, inventory.group_uids
sample_uids = sorted(
    uid for _group, group_uids in inventory.sample_uids_by_group
    for uid in group_uids)
assert len(sample_uids) == EXPECTED_SAMPLES
print("inventory cross-check OK:", inventory.sample_count,
      "samples, digest", inventory.sample_uid_digest[:16], "...", flush=True)

write_atomic(OUT, metrics)
fragment = {
    "partition": PARTITION,
    "scene": inventory.group_uids[0],
    "sample_count": inventory.sample_count,
    "sample_uid_digest": inventory.sample_uid_digest,
    "sample_uids": sample_uids,
    "checkpoint_label": CKPT_LABEL,
    "checkpoint_path": CKPT,
    "checkpoint_sha256": identity["checkpoint_sha256"],
    "stage": stage.value,
    "parameters": params,
    "gpu": torch.cuda.get_device_name(0),
    "capability": list(torch.cuda.get_device_capability(0)),
    "torch": torch.__version__,
    "eval_wall_time_s": wall,
    "protocol": {
        "batch_size": 5,
        "num_workers": 2,
        "stateful_camera_fpn_cache": True,
        "inference_autocast_dtype": "bfloat16",
        "include_counterfactuals": True,
        "include_route_swap_counterfactual": False,
        "reuse_precomputed_image_bev": True,
        "include_route_gradient": False,
        "decode_front_camera_fpn": True,
    },
}
write_atomic(INV_OUT, fragment)
print("metrics + inventory fragment written:", OUT, flush=True)
print("PARTITION EVAL DONE", flush=True)
'''

def write_partition_eval(arm_label, ckpt_path, stage_mode, entry, shard_dir):
    results_arm = Path(f"/content/capstone_results/{arm_label}")
    results_arm.mkdir(parents=True, exist_ok=True)
    out = results_arm / f"metrics_{entry['partition']}.json"
    inv = results_arm / f"inventory_{entry['partition']}.json"
    label = (f"{arm_label} capstone unit - partition "
             f"{entry['partition']} ({entry['samples']} samples, "
             f"their val protocol, stateful batch-5 BF16)")
    script = (
        textwrap.dedent(EVAL_TEMPLATE)
        .replace("__SHARD_DIRS__", repr([shard_dir]))
        .replace("__CKPT__", ckpt_path)
        .replace("__OUT__", str(out))
        .replace("__INV_OUT__", str(inv))
        .replace("__RUN_LABEL__", label)
        .replace("__PARTITION__", entry["partition"])
        .replace("__EXPECTED_SAMPLES__", str(entry["samples"]))
        .replace("__STAGE_MODE__", stage_mode)
        .replace("__CKPT_LABEL__", arm_label))
    path = Path("/content/capstone_partition_eval.py")
    path.write_text(script)
    return path

print("eval template ready")
""")

code(r"""import subprocess
import time
from pathlib import Path

RESULTS = Path("/content/capstone_results")
ARMS = {
    "kitscenes": {
        "ckpt": CKPT_KIT,
        "stage_mode": "kitscenes",
        "expected_ckpt_sha256":
            "120a21639d9767d512eea645be0a83b01476c9e0366a8b957ac51b7ead1bd762",
    },
    "nuplan": {
        "ckpt": "/content/nuplan_repaired.pt",
        "stage_mode": "from_config",
        "expected_ckpt_sha256":
            "485d4b88f24f358b2995e021b0b91235f46d8b55ab90c17fd0e828d5d35a574d",
    },
}

# ---- session knobs (set before running; defaults: everything)
ARMS_THIS_SESSION = ["kitscenes", "nuplan"]
MAX_PARTITIONS_THIS_SESSION = None   # None = no per-session cap
TIME_BUDGET_MIN = None               # None = no time budget

session_start = time.time()
units_done_session = 0
samples_done_session = 0
probe_done = False
stopped = None

for arm_label in ARMS_THIS_SESSION:
    if stopped:
        break
    arm = ARMS[arm_label]
    for entry in CENSUS_PARTITIONS:
        partition = entry["partition"]
        done, _reason = validate_partition(
            RESULTS, arm_label, partition, entry["samples"],
            arm["expected_ckpt_sha256"])
        if done:
            print(f"SKIP {arm_label} {partition} "
                  f"(finished unit on disk, verified)", flush=True)
            continue
        if (MAX_PARTITIONS_THIS_SESSION is not None
                and units_done_session >= MAX_PARTITIONS_THIS_SESSION):
            stopped = "session partition budget reached"
            break
        if (TIME_BUDGET_MIN is not None
                and (time.time() - session_start) / 60.0 >= TIME_BUDGET_MIN):
            stopped = "session time budget reached"
            break
        shard_dir = assemble_partition(entry)
        if not probe_done:
            run_probe(shard_dir)
            probe_done = True
        script = write_partition_eval(
            arm_label, arm["ckpt"], arm["stage_mode"], entry, shard_dir)
        print(f"=== RUN {arm_label} {partition} "
              f"({entry['samples']} samples) ===", flush=True)
        result = subprocess.run(
            ["/content/e2e-env/bin/python", "-u", str(script)])
        if result.returncode != 0:
            stopped = (f"eval FAILED for {arm_label} {partition} "
                       f"(exit {result.returncode}) - see its output above")
            break
        ok, reason = validate_partition(
            RESULTS, arm_label, partition, entry["samples"],
            arm["expected_ckpt_sha256"])
        if not ok:
            stopped = (f"unit {arm_label} {partition} ran but does "
                       f"not validate: {reason}")
            break
        units_done_session += 1
        samples_done_session += entry["samples"]
        elapsed = time.time() - session_start
        pace = (samples_done_session / elapsed) if elapsed > 0 else 0.0
        remaining = 0
        for lbl in ARMS_THIS_SESSION:
            a = ARMS[lbl]
            for e2 in CENSUS_PARTITIONS:
                d2, _ = validate_partition(
                    RESULTS, lbl, e2["partition"], e2["samples"],
                    a["expected_ckpt_sha256"])
                if not d2:
                    remaining += e2["samples"]
        eta = (remaining / pace / 3600.0) if pace > 0 else float("nan")
        print(f"PROGRESS: {units_done_session} units this session, "
              f"{samples_done_session} samples in "
              f"{elapsed / 60.0:.1f} min ({pace * 60:.1f} samples/min); "
              f"{remaining} samples remain in this session's arms; "
              f"ETA {eta:.1f} h at this pace", flush=True)

if stopped:
    print("DRIVER STOPPED:", stopped, flush=True)
    print("finished units are on disk and will be skipped next "
          "session - pack them (section 9) before closing.", flush=True)
else:
    print("DRIVER DONE: every unit in this session's arms is "
          "finished and verified.", flush=True)
""")

# ---------------------------------------------------------------- §8
md(r"""## 8 — Aggregation and grading

Pooling follows the evaluator's own arithmetic (it sums raw
error sums over counts and divides at the end), so the
trajectory block, the counts, the coverage, and the sample
identity pool **exactly** from the per-partition metrics.
The sample identity is recomputed over the union of the
per-partition UID lists with the vendor's formula — the
full-set digest exists only when the full set is present.

**The one labelled exception.** Route IoU / dice /
precision / recall pool raw corridor *cell* counts inside
the vendor function, and the metrics file does not carry
those counts. The summary pools them as
corridor-valid-sample-weighted means of the per-partition
values, labelled as such in the summary itself, with the
per-partition range beside them. The monolithic pooled-cell
value could differ in later decimals; the headline
trajectory numbers are unaffected.

A partial arm is labelled PARTIAL with its finished counts
and its pooled figures are interim only — never the
capstone result. COMPLETE requires all 117 units, 11,035
samples, per arm.

The published references below are the vendor's numbers
from the vendor's run, in their own fields. The scoped
110-sample numbers are printed for provenance only,
labelled as the different measurements they are.
""")

code(r"""import json
from pathlib import Path

RESULTS = Path("/content/capstone_results")
ARMS_EXPECTED = {
    "kitscenes":
        "120a21639d9767d512eea645be0a83b01476c9e0366a8b957ac51b7ead1bd762",
    "nuplan":
        "485d4b88f24f358b2995e021b0b91235f46d8b55ab90c17fd0e828d5d35a574d",
}
PUBLISHED_FULL_SET = {
    "kitscenes": {"ade_3s": 0.744916487594762, "samples": 11035,
                  "source": "the checkpoint's report.json validation "
                            "table (vendor's run, full set)"},
    "nuplan": {"ade_3s": 0.915, "samples": 11035,
               "source": "the vendor's published full-set figure "
                         "for the zero-shot checkpoint"},
}
SCOPED_110 = {
    "kitscenes": {"stateful_bf16_ade_3s": 0.41203834197737954,
                  "fp32_stateless_ade_3s": 0.4135657543485815},
    "nuplan": {"fp32_stateless_ade_3s": 0.7634046316146851},
}
# Both scoped runs measured the same 110-sample set; its
# identity, on record across all five scoped metrics files:
SCOPED_SAMPLE_UID_SHA256 = \
    "9029620bd62b0cb6656adc718ccb621d41308fed37d12fa043c13616b6bbdbbb"

def ade_set(pooled):
    if pooled is None:
        return None
    traj = pooled["trajectory"]
    return {
        "sample_count": pooled["sample_count"],
        "sample_uid_sha256": pooled.get("sample_uid_sha256"),
        "ade_1s": traj["ade_1s_m"], "ade_2s": traj["ade_2s_m"],
        "ade_3s": traj["ade_3s_m"], "ade_5s": traj["ade_5s_m"],
        "fde_3s": traj["fde_3s_m"],
        "coverage": traj["valid_horizon_coverage"],
        "nonfinite_prediction_count": traj["nonfinite_prediction_count"],
    }

summary = {
    "session": "AutoE2E capstone - full official protocol, "
               "both checkpoints, 117 partitions / 11,035 samples",
    "pinned_revision": "40a75cf8a26b60f6b094125e3924fe0bdb427b02",
    "protocol": "their val protocol: batch 5, stateful camera "
                "FPN cache, BF16 autocast, counterfactuals ON, "
                "route swap OFF, route gradient OFF, "
                "precomputed image BEV reused; per-partition "
                "decomposition with exact pooled aggregation "
                "(route IoU family: labelled weighted means)",
    "arms": {},
}
for arm_label, expected_sha in ARMS_EXPECTED.items():
    arm_summary = aggregate_arm(
        RESULTS, arm_label, CENSUS_PARTITIONS, expected_sha)
    arm_summary["pooled_ade_set"] = ade_set(arm_summary["pooled_metrics"])
    arm_summary["published_full_set_reference"] = PUBLISHED_FULL_SET[arm_label]
    arm_summary["scoped_110_sample_numbers"] = {
        "values": SCOPED_110[arm_label],
        "sample_uid_sha256": SCOPED_SAMPLE_UID_SHA256,
        "role": "DIFFERENT MEASUREMENTS - 110-sample subsets "
                "under partly different protocols; provenance "
                "only, never compared against the capstone",
    }
    pooled_ade = arm_summary["pooled_ade_set"]
    if pooled_ade is not None:
        arm_summary["ade_3s_delta_vs_published"] = (
            pooled_ade["ade_3s"] - PUBLISHED_FULL_SET[arm_label]["ade_3s"])
    summary["arms"][arm_label] = arm_summary
    print(f"=== {arm_label}: {arm_summary['status']} - "
          f"{arm_summary['partitions_finished']}/117 partitions, "
          f"{arm_summary['samples_finished']}/11035 samples")
    print("    pooled:", pooled_ade)
    print("    published full-set reference (vendor's run):",
          PUBLISHED_FULL_SET[arm_label])
    if pooled_ade is not None:
        print("    ADE @ 3 s delta vs published:",
              arm_summary["ade_3s_delta_vs_published"],
              "(meaningful as the capstone result only when "
              "the arm is COMPLETE)")

Path("/content/capstone_summary.json").write_text(
    json.dumps(summary, indent=2, default=str))
print("capstone_summary.json written")
""")

# ---------------------------------------------------------------- §9
md(r"""## 9 — Pack the outputs — ONE download, EVERY session

The zip below is the capstone's only carry-over between
sessions: the whole results tree (per-partition metrics +
inventory fragments, the census, the Fix A records), the
summary, and the generated scripts. It is small — metrics,
not data. **Download `capstone_outputs.zip` from the file
drawer (folder icon, left side) BEFORE closing the tab**,
and upload it back to `/content` at the start of the next
session; section 1 restores it and the driver resumes
where this session stopped.
""")

code(r"""import json
import os
import zipfile
from pathlib import Path

wanted = []
results_root = Path("/content/capstone_results")
if results_root.exists():
    for path in sorted(results_root.rglob("*")):
        if path.is_file():
            wanted.append((str(path), str(path.relative_to("/content"))))
for extra in ("capstone_summary.json", "capstone_partition_eval.py",
              "probe_stateful_batch.py", "repair_nuplan_checkpoint.py",
              "fix_a_inspector_test.py"):
    wanted.append(("/content/" + extra, extra))

zpath = "/content/capstone_outputs.zip"
with zipfile.ZipFile(zpath, "w") as archive:
    for full, arc in wanted:
        if os.path.exists(full):
            archive.write(full, arc)
            print("packed:", arc)
        else:
            print("MISSING:", arc)
print("ZIP READY:", zpath, os.path.getsize(zpath), "bytes")
print("Now download capstone_outputs.zip from the file drawer - "
      "it is the only carry-over between sessions.")
""")

# ---------------------------------------------------------------- write
notebook = {
    "cells": [
        {**cell,
         "source": cell["source"].splitlines(keepends=True)}
        for cell in cells
    ],
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python",
                       "name": "python3"},
        "language_info": {"name": "python", "version": "3.12"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}
out = STAGE / "autoe2e-capstone.ipynb"
out.write_text(json.dumps(notebook, indent=1))
print("notebook written:", out, out.stat().st_size, "bytes,", len(cells), "cells")
