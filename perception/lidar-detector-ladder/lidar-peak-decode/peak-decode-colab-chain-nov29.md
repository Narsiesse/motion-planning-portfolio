Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Peak-decode Colab — the chain checklist (Nov 29, 2026)

The chain: the fullscale Colab twin (v2) finishes in a Colab runtime and
leaves rung 4's outputs in `/content/lidar_detector_fullscale`. The
peak-decode Colab notebook runs next **in that same runtime** — no
re-upload of rung 4's files. This sheet is the whole procedure, plus the
one seam that can break the chain, named in advance.

Peak-decode Colab: `files/showpiece-staging/map-builds/lidar-peak-decode/lidar-peak-decode-colab.ipynb`
(22 cells, kernel python3, work root `/content/lidar_peak_decode`.)

## The moment the twin finishes — in this order

1. **Download the twin's summary FIRST.** From
   `/content/lidar_detector_fullscale/`, download
   `lidar_detector_fullscale_summary.json` and send it in chat. That
   file is what closes rung 4's Colab leg. (Peak-decode does not read
   it — its rung-4 reference is embedded in its own cells. The download
   is for the record, and for step 2.)
2. **Check the twin's checkpoint digest before running anything.**
   In the twin's summary, find `checkpoint_member_digest` and compare
   it to peak-decode's pin:
   `862e2ab8dd4463725a6c4051ac0fe0b47c556c4e9548dd1aae1da9d6c400d24d`
   - **If it matches** — go to step 3.
   - **If it differs (the expected case — see Seams)** — peak-decode's
     gate 3 will stop on it, by design. The remedy is a file swap,
     never a notebook edit: upload the run-of-record checkpoint from
     the PC — `C:\content\lidar_detector_fullscale\lidar_detector_fullscale_checkpoint.pt`
     (whole-file SHA-256 `c37fa8eb54f2b3ada49d3e1880ffad39c0e36906d195a3b363a5c6f4ea8e32f9`;
     it also rides inside the local `lidar_detector_fullscale_outputs.zip`)
     — into the runtime's `/content/lidar_detector_fullscale/`,
     replacing the twin's checkpoint there. The file is small
     (~0.5 MB). Then go to step 3.
3. **Upload peak-decode and run it.** Download
   `lidar-peak-decode-colab.ipynb` without opening it → Colab →
   File → Upload notebook → confirm the runtime is **T4 GPU** →
   **Run all** ("Run anyway" if prompted).
4. **Expected runtime: ~30–60 minutes.** Bracket from the local run's
   own timings on the 3050 (gate 35 s; Part A decode 461 s + grade
   724 s; Part B acquisition 453 s + ~1 min of stages ≈ 30 min wall).
   The T4 is slower per frame; in-chain, peak-decode reuses the twin's
   `features/` store instead of rebuilding it, which gives time back.
5. **Download the result promptly.** From `/content/lidar_peak_decode/`,
   download `lidar_peak_decode_summary.json` and send it in chat
   (`lidar_peak_decode_outputs.zip` rides along if wanted). Colab
   reclaims idle runtimes — an un-downloaded summary is a lost run.

## Prerequisites (all satisfied by the twin's run, in the same runtime)

- `/content/lidar_detector_fullscale/lidar_detector_fullscale.npz` — the artifact
- `/content/lidar_detector_fullscale/lidar_detector_fullscale_manifest.json`
- `/content/lidar_detector_fullscale/lidar_detector_fullscale_checkpoint.pt` — see step 2
- `/content/lidar_detector_fullscale/features/` — reused if present; rebuilt if absent
- T4 GPU runtime; torch (Colab ships it; the notebook installs the
  2.7.1 pin only if torch is somehow missing)

## Audit — twin outputs vs peak-decode inputs

| Item | Twin v2 writes | Peak-decode reads | Verdict |
|---|---|---|---|
| Work folder | `/content/lidar_detector_fullscale` | `RUNG4_DIR = /content/lidar_detector_fullscale` | MATCH |
| Artifact | `lidar_detector_fullscale.npz` in that folder | same name, same folder | MATCH |
| Manifest | `lidar_detector_fullscale_manifest.json` | same | MATCH |
| Checkpoint name/path | `lidar_detector_fullscale_checkpoint.pt` | same | MATCH |
| Checkpoint digest | twin records its own `checkpoint_member_digest` in its summary | gate 3 asserts `862e2ab8…d24d` (the local run-of-record pin) | **AT RISK — see Seams** |
| Artifact digest | data-side assembly, deterministic; v2's A/B proof reproduced the digest exactly at 40 and 300 frames | gate asserts `06212066…fad7` | MATCH expected; peak-decode's gate is itself the full-scale check |
| Features | `features/` in the rung-4 folder | reuses it if the last frame's file is present | MATCH |
| Twin summary | `lidar_detector_fullscale_summary.json` | not read from disk (reference embedded) | No dependency |
| Peak-decode summary | — | writes `lidar_peak_decode_summary.json` + `lidar_peak_decode_outputs.zip` in `/content/lidar_peak_decode` | As designed |
| Predictions | — | PD1–PD6 graded in the summary as `PD1_flood_falls` … `PD6_partb_tracks` | Present |

## Seams — what can break the chain, and the fix for each

1. **Gate 3 — the checkpoint digest (the chain-breaker to check first).**
   Peak-decode pins the checkpoint by member digest and hard-stops on
   any other file. The twin seeds its training (seed 7) but sets no
   deterministic-algorithms flag, and it trains on a T4 while the
   run-of-record checkpoint was trained on the RTX 3050 — cross-GPU
   training is not bit-reproducible, so the twin's checkpoint will in
   all likelihood carry a different digest. That is not a defect in
   either notebook; the gate is doing its job. Fix = step 2 above:
   swap in the run-of-record checkpoint file. **Do not edit the pin.**
2. **Runtime recycled by Colab.** If the runtime is reclaimed between
   the twin finishing and peak-decode running, everything in
   `/content` is gone. The checkpoint alone is small, but the artifact
   is ~13 GB — re-uploading it is impractical. The practical recovery
   is a fresh runtime and the twin run again (hours), so the real
   defence is timing: chain peak-decode promptly after the twin, in
   the same sitting.
3. **The silent install (the twin's known flaw, shared verbatim).**
   Peak-decode's setup cell installs `remotezip==0.12.6` with
   `check=False` — the same line as the twin's. Its Part B cell does a
   bare `from remotezip import RemoteZip` with no fallback, so a
   silent install failure surfaces as `ModuleNotFoundError: remotezip`
   at Part B, after Part A has already run. In-chain the risk is low
   (the twin's run leaves remotezip installed in the same runtime).
   If it fires, the fix is one cell above the failed one:
   `%pip install remotezip==0.12.6` — then Run all below.
4. **Torch install is safe.** The torch pin installs with
   `check=True`, and only if torch is missing. No action.

## Grade of this audit

Desk audit only — both notebooks read cell-by-cell, nothing modified,
nothing run. The chain's untested link is exactly seam 1, and it is
checkable in one minute from the twin's summary the moment it lands
(step 2). Everything else matches by name, path, and pin.
