#!/usr/bin/env python3
"""Desk machinery check for autoe2e-capstone.ipynb.

Verifies, without a GPU and without executing any vendor or
session code: the notebook's format and freshness; that every
code cell parses; that the embedded Fix A repair script is
byte-identical to the staged deliverable; that the embedded
common code is byte-identical to capstone_aggregate.py (this
folder); that the embedded census equals the desk census
file; and that the tested aggregator module passes the
identity, synthetic-split, and resumability checks D1-D3
from the build note, plus the template-generation check.
Generated eval/probe scripts are parsed, never run.
"""
import ast
import importlib.util
import json
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
STAGE = HERE.parent
NB_PATH = STAGE / "autoe2e-capstone.ipynb"
REAL_METRICS = STAGE / "local-outputs-nov26" / "metrics_kitscenes_stateful_bf16.json"

results = {}


def record(name, ok, detail):
    results[name] = {"ok": bool(ok), "detail": detail}
    print(("PASS " if ok else "FAIL ") + name + " - " + detail)


nb = json.loads(NB_PATH.read_text())
cells = nb["cells"]

# --- 1. format + freshness -------------------------------------
code_cells = [c for c in cells if c["cell_type"] == "code"]
fresh = all(not c.get("outputs") and c.get("execution_count") is None
            for c in code_cells)
record("notebook_fresh", fresh and nb["nbformat"] == 4,
       f"{len(cells)} cells, {len(code_cells)} code, no stored "
       f"outputs, no execution counts")

# --- 2. every code cell parses (shell lines stripped) ----------
parse_failures = []
for i, cell in enumerate(cells):
    if cell["cell_type"] != "code":
        continue
    src = "".join(cell["source"])
    stripped = "\n".join(
        line for line in src.splitlines()
        if not line.lstrip().startswith(("!", "%")))
    try:
        ast.parse(stripped)
    except SyntaxError as error:
        parse_failures.append((i, str(error)))
record("cells_parse", not parse_failures,
       "all code cells parse" if not parse_failures
       else f"failures: {parse_failures}")

# --- 3. embedded repair script byte-compare --------------------
repair_src = (STAGE / "repair_nuplan_checkpoint.py").read_text()
embedded = None
for cell in code_cells:
    src = "".join(cell["source"])
    if "REPAIR_SCRIPT" in src and "nuplan_repair_input" in src:
        tree = ast.parse("\n".join(
            line for line in src.splitlines()
            if not line.lstrip().startswith(("!", "%"))))
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and any(
                    isinstance(t, ast.Name) and t.id == "REPAIR_SCRIPT"
                    for t in node.targets):
                embedded = node.value.value
        break
record("repair_embed_byte_identical", embedded == repair_src,
       f"embedded {len(embedded) if embedded else 0} chars vs "
       f"staged {len(repair_src)} chars")
try:
    ast.parse(repair_src)
    record("repair_script_parses", True, "staged repair script parses")
except SyntaxError as error:
    record("repair_script_parses", False, str(error))

# --- 4. common-code cell byte-identity --------------------------
agg_path = HERE / "capstone_aggregate.py"
agg_src = agg_path.read_text()
embedded_agg = None
for cell in code_cells:
    src = "".join(cell["source"])
    if src.startswith('"""Capstone common code'):
        embedded_agg = src
        break
record("aggregator_embed_byte_identical", embedded_agg == agg_src,
       "common-code cell == capstone_aggregate.py"
       if embedded_agg == agg_src else "MISMATCH")

# --- 5. embedded census equals the desk census ------------------
census_file = json.loads((HERE / "capstone_census.json").read_text())
embedded_census = None
for cell in code_cells:
    src = "".join(cell["source"])
    if "CENSUS = json.loads(" in src:
        tree = ast.parse("\n".join(
            line for line in src.splitlines()
            if not line.lstrip().startswith(("!", "%"))))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and node.args:
                arg = node.args[0]
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    try:
                        embedded_census = json.loads(arg.value)
                    except Exception:
                        pass
        break
same = embedded_census == census_file
record("census_embed_matches", same,
       f"embedded census: {len(embedded_census['partitions'])} partitions, "
       f"{embedded_census['total_samples']} samples"
       if embedded_census else "not found")

# --- 6. on-record constants present in the notebook -------------
nb_text = NB_PATH.read_text()
constants = {
    "pinned_revision": "40a75cf8a26b60f6b094125e3924fe0bdb427b02",
    "kitscenes_ckpt_sha": "120a21639d9767d512eea645be0a83b01476c9e0366a8b957ac51b7ead1bd762",
    "nuplan_ckpt_sha": "ca8b43d7a777d6fd9195bb253d1452f3cd645f7aab3bd0e36b1f74ffb31df29b",
    "repaired_sha": "485d4b88f24f358b2995e021b0b91235f46d8b55ab90c17fd0e828d5d35a574d",
    "scene_uid_digest": "421858c6c6767deb6b486cc8d64628a7dd5eded25858e4d2a8354af15f4c369a",
    "val_split_pin": "4a78dd31f4340e0e7953b7c117e83f80d1cd99f22a0ca127c4eb5c60cad70a21",
    "train_split_pin": "e50314410398b67f9960a0c5f0449e7aea271037706bad08e6898862574f2bf6",
    "published_kitscenes": "0.744916487594762",
    "scoped_uid_digest": "9029620bd62b0cb6656adc718ccb621d41308fed37d12fa043c13616b6bbdbbb",
}
missing = [k for k, v in constants.items() if v not in nb_text]
record("constants_on_record", not missing,
       "all on-record constants present" if not missing
       else f"missing: {missing}")

# --- load the aggregator module (the tested code) ---------------
spec = importlib.util.spec_from_file_location("capstone_aggregate", agg_path)
agg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agg)


def synth_metrics(n, ade3, valid, total, dest=1.0, dest_n=None):
    """A minimal vendor-shaped metrics dict with known sums."""
    dest_n = n if dest_n is None else dest_n
    traj = {
        "valid_timestep_count": valid,
        "total_timestep_count": total,
        "valid_horizon_coverage": valid / total,
        "mean_abs_longitudinal_error_m": 0.5,
        "mean_abs_lateral_error_m": 0.25,
        "nonfinite_prediction_count": 0,
        "nonfinite_prediction_rate": 0.0,
    }
    for h in agg.HORIZONS:
        traj[f"ade_{h}_m"] = ade3
        traj[f"fde_{h}_m"] = ade3 * 2
        traj[f"ade_{h}_sample_count"] = n
        traj[f"fde_{h}_sample_count"] = n
    return {
        "schema_version": "reactive_multitask_evaluation_v1",
        "sample_count": n,
        "inference_precision": {"autocast_enabled": True,
                                "device_type": "cuda",
                                "dtype": "bfloat16"},
        "trajectory": traj,
        "bev_segmentation": {"available": False},
        "route": {
            "iou": 0.9, "dice": 0.95, "precision": 0.92, "recall": 0.97,
            "corridor_valid_sample_count": n,
            "destination_valid_sample_count": dest_n,
            "destination_localization_error_m": dest,
            "channel_valid_sample_count": [n, n],
            "fusion_gate_mean_abs": None,
            "route_input_gradient_mean_abs": None,
            "route_zero_trajectory_delta_m": 1.1,
            "route_zero_sample_count": n,
            "route_swap_trajectory_delta_m": None,
            "route_swap_sample_count": 0,
            "route_swap_directional_correctness": None,
            "route_swap_directional_sample_count": 0,
        },
    }


# --- D1: identity on the real scoped metrics --------------------
real = json.loads(REAL_METRICS.read_text())
pooled = agg.pool_metrics([real])
t_in, t_out = real["trajectory"], pooled["trajectory"]
identity_ok = (
    pooled["sample_count"] == real["sample_count"]
    and all(abs(t_out[f"ade_{h}_m"] - t_in[f"ade_{h}_m"]) < 1e-12
            for h in ("1s", "2s", "3s", "5s"))
    and abs(t_out["valid_horizon_coverage"]
            - t_in["valid_horizon_coverage"]) < 1e-12
    and abs(pooled["route"]["destination_localization_error_m"]
            - real["route"]["destination_localization_error_m"]) < 1e-12
    and abs(pooled["route"]["iou_family_weighted"]["iou"]["weighted_mean"]
            - real["route"]["iou"]) < 1e-12)
record("D1_identity_real_metrics", identity_ok,
       f"single-partition pooling of the real 110-sample stateful "
       f"metrics returns ADE@3s {t_out['ade_3s_m']} "
       f"(input {t_in['ade_3s_m']})")

# --- D2: synthetic split with hand-computed pooled values -------
a = synth_metrics(30, 0.5, 1500, 1920, dest=2.0)
b = synth_metrics(80, 0.25, 4000, 5120, dest=1.0)
pooled2 = agg.pool_metrics([a, b])
expected_ade3 = (0.5 * 30 + 0.25 * 80) / 110
expected_cov = (1500 + 4000) / (1920 + 5120)
expected_dest = (2.0 * 30 + 1.0 * 80) / 110
d2_ok = (
    pooled2["sample_count"] == 110
    and abs(pooled2["trajectory"]["ade_3s_m"] - expected_ade3) < 1e-12
    and abs(pooled2["trajectory"]["valid_horizon_coverage"]
            - expected_cov) < 1e-12
    and abs(pooled2["route"]["destination_localization_error_m"]
            - expected_dest) < 1e-12)
record("D2_synthetic_split_exact", d2_ok,
       f"pooled ADE@3s {pooled2['trajectory']['ade_3s_m']} vs "
       f"hand-computed {expected_ade3}")
bev_bad = synth_metrics(5, 0.1, 10, 10)
bev_bad["bev_segmentation"] = {"available": True}
try:
    agg.pool_metrics([bev_bad])
    record("D2_bev_available_refused", False, "no error raised")
except ValueError:
    record("D2_bev_available_refused", True,
           "pooling refuses a BEV-available partition, as designed")

# --- D3: resumability simulation --------------------------------
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / "capstone_results"
    arm_dir = root / "kitscenes"
    arm_dir.mkdir(parents=True)
    census = [
        {"partition": "part-aa", "samples": 10},
        {"partition": "part-bb", "samples": 20},
        {"partition": "part-cc", "samples": 30},
        {"partition": "part-dd", "samples": 40},
    ]
    ck = "deadbeef" * 8

    def write_unit(partition, metrics, fragment):
        (arm_dir / f"metrics_{partition}.json").write_text(
            json.dumps(metrics))
        (arm_dir / f"inventory_{partition}.json").write_text(
            json.dumps(fragment))

    def frag(partition, n, digest, uids):
        return {"partition": partition, "sample_count": n,
                "sample_uid_digest": digest, "sample_uids": uids,
                "checkpoint_sha256": ck}

    import hashlib as _h

    def digest_of(uids):
        return _h.sha256("\n".join(sorted(uids)).encode()).hexdigest()

    uids_a = [f"uid-a-{i}" for i in range(10)]
    m_a = synth_metrics(10, 0.4, 500, 640)
    m_a["sample_uid_sha256"] = digest_of(uids_a)
    write_unit("part-aa", m_a, frag("part-aa", 10, digest_of(uids_a), uids_a))
    # part-bb: corrupt metrics JSON
    (arm_dir / "metrics_part-bb.json").write_text("{not json")
    (arm_dir / "inventory_part-bb.json").write_text(json.dumps(
        frag("part-bb", 20, "x", [])))
    # part-cc: count mismatch between metrics and census
    uids_c = [f"uid-c-{i}" for i in range(25)]
    m_c = synth_metrics(25, 0.4, 500, 640)
    m_c["sample_uid_sha256"] = digest_of(uids_c)
    write_unit("part-cc", m_c, frag("part-cc", 25, digest_of(uids_c), uids_c))
    # part-dd: missing entirely

    outcomes = {}
    for entry in census:
        done, reason = agg.validate_partition(
            root, "kitscenes", entry["partition"], entry["samples"], ck)
        outcomes[entry["partition"]] = (done, reason)
    d3_validate = (
        outcomes["part-aa"][0] is True
        and outcomes["part-bb"][0] is False
        and outcomes["part-cc"][0] is False
        and outcomes["part-dd"][0] is False)
    record("D3_validate_outcomes", d3_validate,
           "; ".join(f"{p}: {o[0]} ({o[1]})"
                     for p, o in outcomes.items()))

    summary = agg.aggregate_arm(root, "kitscenes", census, ck)
    d3_agg = (
        summary["status"] == "PARTIAL"
        and summary["partitions_finished"] == 1
        and summary["samples_finished"] == 10
        and summary["pooled_metrics"]["sample_count"] == 10
        and summary["pooled_metrics"]["sample_uid_sha256"] == digest_of(uids_a)
        and summary["result_role"].startswith("INTERIM ONLY"))
    record("D3_partial_aggregation_labelled", d3_agg,
           f"status {summary['status']}, finished "
           f"{summary['partitions_finished']}/4 units, role labelled interim")

    # zip round-trip: pack the results tree, restore elsewhere,
    # the finished unit must still validate (the restore path)
    zpath = Path(tmp) / "capstone_outputs.zip"
    with zipfile.ZipFile(zpath, "w") as archive:
        for path in sorted(root.rglob("*")):
            if path.is_file():
                archive.write(path, str(path.relative_to(tmp)))
    restore_root = Path(tmp) / "restored"
    restore_root.mkdir()
    with zipfile.ZipFile(zpath) as archive:
        archive.extractall(restore_root)
    done2, reason2 = agg.validate_partition(
        restore_root / "capstone_results", "kitscenes", "part-aa", 10, ck)
    record("D3_zip_restore_still_valid", done2,
           f"restored unit validates: {reason2}")

# --- template generation: substituted scripts parse -------------
gen_ok = True
gen_detail = []
for cell in code_cells:
    src = "".join(cell["source"])
    if "EVAL_TEMPLATE" in src and "def write_partition_eval" in src:
        namespace = {}
        exec(compile(src, "<eval-cell>", "exec"), namespace)
        out_path = namespace["write_partition_eval"](
            "kitscenes", "/content/ckpt.pt", "kitscenes",
            {"partition": "part-aa", "samples": 10},
            "/content/ae2e_data/shard_part-aa")
        # the function writes under /content - read from there if
        # possible, else skip (desk /content may not be writable)
        try:
            generated = Path("/content/capstone_partition_eval.py").read_text()
        except Exception:
            generated = None
        if generated is None:
            gen_ok = False
            gen_detail.append("could not read generated script")
        else:
            placeholders = ("__SHARD_DIRS__", "__CKPT__", "__OUT__",
                            "__INV_OUT__", "__RUN_LABEL__",
                            "__PARTITION__", "__EXPECTED_SAMPLES__",
                            "__STAGE_MODE__", "__CKPT_LABEL__")
            leftovers = [p for p in placeholders if p in generated]
            if leftovers:
                gen_ok = False
                gen_detail.append(
                    f"unsubstituted placeholders remain: {leftovers}")
            try:
                ast.parse(generated)
            except SyntaxError as error:
                gen_ok = False
                gen_detail.append(f"generated eval does not parse: {error}")
        break
record("eval_template_generates_parseable_script", gen_ok,
       "; ".join(gen_detail) if gen_detail else
       "write_partition_eval produced a fully substituted, parseable script")

for cell in code_cells:
    src = "".join(cell["source"])
    if "PROBE_TEMPLATE" in src and "def run_probe" in src:
        namespace = {}
        exec(compile(src, "<probe-cell>", "exec"), namespace)
        import textwrap as _tw
        probe_src = _tw.dedent(namespace["PROBE_TEMPLATE"]).replace(
            "__SHARD_DIRS__", repr(["/content/ae2e_data/shard_part-aa"]))
        try:
            ast.parse(probe_src)
            record("probe_template_parses", True,
                   "substituted probe script parses")
        except SyntaxError as error:
            record("probe_template_parses", False, str(error))
        break

# --- write the summary ------------------------------------------
all_ok = all(v["ok"] for v in results.values())
summary = {
    "check": "AutoE2E capstone desk machinery check",
    "notebook": "autoe2e-capstone.ipynb",
    "all_ok": all_ok,
    "results": results,
}
(HERE / "capstone_desk_check_summary.json").write_text(
    json.dumps(summary, indent=2))
print("ALL OK" if all_ok else "SOME CHECKS FAILED")
sys.exit(0 if all_ok else 1)
