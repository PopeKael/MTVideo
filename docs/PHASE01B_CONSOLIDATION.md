# MT Video — Phase 01B Consolidation

**Date:** 2026-12-10 (Asia/Bangkok)  
**Status:** Staged for human review; final cutover, commit and push are not authorized by this checkpoint.

## Result

A recoverable copy of each pre-existing workspace was made under `F:\MTVideo\_recovery\Phase01B-20261210`. A review copy based on the historical renderer checkout is at `F:\MTVideo\_staging\Phase01B-20261210\repository`. The original D: checkout and F: project workspace were left in place. The stage preserves the historical checkout’s two local commits and working changes, and adds the current MT Video documentation, Windows scripts and ComfyUI workflow JSON files. Nothing was committed or pushed.

The stage is a review copy, not yet a runnable replacement for `F:\MTVideo`: the copied Windows scripts resolve their runtime relative to the repository root, while the validated `runtime`, models, source assets and outputs remain in the current F: workspace. Do not run staged scripts until the final root/path arrangement is reviewed and accepted.

## Backups and verification

| Source | Backup | Verification |
|---|---|---|
| `F:\MTVideo` | `F:\MTVideo\_recovery\Phase01B-20261210\MTVideo-workspace` | **Initial snapshot:** 121,369 files / 30,313,709,150 bytes in both source and copy after excluding the backup folder itself; 0 missing paths and 0 length mismatches. All 64 `Input Reference` assets were SHA-256 compared: 0 mismatches. The complete `.git` directory, including its loose object database and three Codex capture/checkpoint tree refs, was copied. |
| `D:\Documents\Codex\2026-08-11\local-music-video-renderer` | `F:\MTVideo\_recovery\Phase01B-20261210\historical-renderer` | **Initial snapshot:** 1,104 files / 38,624,851 bytes in both source and copy; 0 missing paths and 0 length mismatches. SHA-256 compared all five modified tracked files and both untracked PNGs: 0 mismatches. `git fsck --full --no-reflogs` exited 0; it reported four dangling blobs and no missing/corrupt objects. The two unpublished commits and original working-tree state are visible in the backup. |

The 71 backup comparisons, 737 staged-import comparisons, and 1,100 historical-file comparisons (all with zero hash mismatches) were recorded in local manifests under `F:\MTVideo\_recovery\Phase01B-20261210`. The three Python junctions were also confirmed in both historical locations. The manifests and copy logs remain local recovery evidence and are excluded from Git. They and the Phase 01B report were authored after the initial workspace snapshots and added as supplemental records to the backup documentation folders; consequently, the table’s counts describe the initial snapshots before those supplements. The workspace backup was a copy-only operation; source paths, attributes and contents were not intentionally changed.

F: had **143,592,775,680 bytes free** before copying and **112,822,378,496 bytes free** after both backups. A pre-copy Windows counter sample reported 14,735 MB available RAM and 3,493,158,912 bytes of dedicated GPU memory in use on one adapter (0 on the second adapter). The operation copied files only; it did not run a GPU workload. Peak memory during copy and post-copy GPU/shared-memory counters were not captured because the Windows performance-counter API became unavailable. No model or service was started or stopped.

## Preserved Git state and disposition

### Canonical renderer history

- GitHub’s private canonical `main` was verified at `1471370c982e4d4387717a117ec4487155f0e19a` (“Add full interface test handover”). The historical checkout’s `origin/main` matched that SHA at inspection.
- Historical local `main` is at `e92a418a3ea01faf6851d62bbd87e6ae767791af`, two commits ahead of remote:
  - `253b96ec3beb7cf73a1ac25053e86bc3536934aa` — “Restore Wan2.2 backend after Hunyuan evaluation”.
  - `e92a418a3ea01faf6851d62bbd87e6ae767791af` — “Add live clip progress indicator”.
- The stage was copied from that historical checkout backup. Its `main` still points at `e92a418`; `origin/main` remains `1471370`; both commits are intact. The stage has no new commit.
- The historical checkout’s uncommitted changes were carried unchanged into the stage: modified `README.md`, `app.py`, `start_renderer.ps1`, `static/index.html`, `stop_renderer.ps1`; untracked `static/ariadne-network-backdrop.png` and `static/default-keyframe.png`. The exact original versions remain recoverable from the backup. The code itself was not refactored.
- GitHub also has branch `codex/video-comfy-status-20261031` at `3cc994f61326c17a972faaea1a537542bb456339`. It was not present as a local tracking branch and was not fetched, merged or altered. It remains on GitHub.

### Current MT Video workspace state

- `F:\MTVideo` remains a separate initialized Git directory with no `HEAD` commit, no remote, and all project files shown as untracked. It was not merged into renderer history.
- Read-only inspection found three `refs/codex/turn-diffs/...` refs in its `.git`; they point to tree objects, not commits. `git fsck` exited 0 and reported eight dangling trees, with no missing/corrupt objects. One referenced tree contains an `Input Reference` tree. These original refs and objects are preserved in the full F: backup but were **not imported** into the canonical renderer’s object database: bringing in those snapshots could put source media into Git, contrary to the project exclusions. The F: backup remains the recovery source for those trees.
- The original root Git metadata, `.gitignore`, project README and all other untracked content remain recoverable in the backup. A local copy of the F: workspace’s original `.gitignore` is retained under `docs/provenance/` and excluded from Git.

## Staged project contents

The staged repository uses the historical renderer tree as its base and currently contains:

| Staged path | Imported content |
|---|---|
| Root renderer files and `static/` | Historical WSL-based renderer preserved intact as an optional legacy implementation, including its exact current modified/untracked state and Ariadne-themed UI elements. The new native Windows scripts do not require WSL. |
| `AGENTS.md` | Current MT Video project constraints, copied from the F: workspace. |
| `docs/` | Current F: project documentation: architecture, Phase 00 discovery, Phase 01A inventory, environment and test records, model-selection/memory notes, prior environments and reconciliation review. The F: project README is preserved as `docs/MTVIDEO_WORKSPACE_README.md`; the historical renderer README at repository root is unchanged. This Phase 01B report is also copied here. |
| `scripts/` | All eight current Windows/Python diagnostic and ComfyUI-control scripts, copied without modification. |
| `workflows/` | All five current ComfyUI API workflow JSON files, copied without modification. |
| `references/README.md` and `references/repositories/` | Existing upstream research note and local snapshots are present for documentation continuity. The snapshot directory is Git-ignored and remains locally available; it is not added to Git. |
| `.gitignore` | Historical exclusions preserved, with the current MT Video exclusions appended in a clearly marked section. |
| Historical `outputs/` and `work/` | Preserved from the D: checkout: 9 files / 4,771,300 bytes under `outputs/` (result notes and pilot MP4s) and 8 files / 15,872,738 bytes under `work/` (a log and keyframe stills). These are historical renderer artifacts, not new renders; the output media and work directory remain Git-ignored. |

Not copied from the current F: workspace into the stage: `Input Reference` source media, current F: `models`, the validated `runtime` and its ComfyUI checkout/virtual environment, F: logs/output renders/caches, and the current F: root Git directory. Those remain in the original workspace and verified backup. The stage does preserve the historical D: renderer’s own `outputs/` and `work/` artifacts as listed above. No Filmora project was modified or copied.

No custom MT Video application/orchestrator was found in the current workspace; the current Windows implementation consists of scripts and ComfyUI workflow files. The staged layout therefore does not introduce a new application or UI.

## Git exclusions in the staged repository

The historical `.gitignore` was retained and extended to cover:

- `Input Reference`, local assets, models, runtimes/virtual environments, local output/render/intermediate/cache/temp/work/log directories.
- The upstream source snapshots under `references/repositories` (present locally for research, not committed).
- Common model-weight extensions: `safetensors`, `ckpt`, `pt`, `pth`, `gguf`, `onnx`, and `engine`.
- Local `.env` files, PEM/key material and `credentials.json`, while allowing `.env.example`.

These rules were inspected in the staged `.gitignore`; no staging or commit was performed. Before future commits, inspect `git status --ignored` and review exact paths. In particular, keep both D:/G: Filmora originals pristine and make only approved F: working copies.

## Ariadne integration boundary

**Existing evidence:** the historical renderer’s local UI labels itself “ARIADNE · INTERACTIVE AI”, links back to `http://127.0.0.1:8765/system-details#interactive-ai`, and uses the untracked `ariadne-network-backdrop.png`. Those files and the link are retained unchanged in the stage and backup. This establishes a historical presentation/navigation integration point only. The reviewed renderer code contains no Ariadne callable tool/API contract, Rust-host interface, shared resource-admission integration, or Ariadne-owned job state. No Ariadne source was inspected or changed during this consolidation.

**Future requirements, documentation only:** MT Video should report estimated RAM/VRAM and other stage requirements before execution; request admission from Ariadne’s Rust host, which remains the sole authority for shared resource scheduling; identify models and resources needed, then report load/unload/release state; expose stage progress, cancellation and durable resumable job state; and remain callable directly for development and diagnostics when Ariadne is unavailable. The production logic must not introduce a competing resident resource manager. No interface was implemented or tested here.

## Unresolved items and conflicts

1. **Final Git root:** decide whether the canonical Git root will eventually be `F:\MTVideo` itself or a child checkout. The current stage is a child directory so neither original root has been replaced. The root contains a separate `.git` with non-commit tree refs, while the stage carries canonical renderer history; silently combining their metadata is unsafe.
2. **Native workflow paths:** the staged scripts resolve `runtime\...` relative to their repository root, but the validated runtime remains at `F:\MTVideo\runtime`. The current stage is therefore not runnable without a later, approved root/path arrangement. Do not duplicate, relocate, relink or modify the environment before that decision.
3. **README purpose:** both workspaces had a root `README.md`. The historical renderer README remains at the staged root; the MT Video README is namespaced under `docs/`. Warren can decide later whether a unified root README is wanted.
4. **Ariadne presentation:** retain the Ariadne label/back-link as historical UI provenance, but review whether it is still desired when the renderer becomes an independently callable production service. No backend integration exists in the inspected code.
5. **Remote branch:** decide whether the GitHub `codex/video-comfy-status-20261031` branch requires separate review before any later pruning or merge. It has not been changed.
6. **No-license status:** the private renderer repository has no `LICENSE` file in its current root. Internal consolidation is covered by the project owner’s approval; external redistribution or relicensing still needs a rights/attribution decision.

## Safe cutover and rollback

1. Review this report, the staged `git status`, staged `.gitignore`, and the complete staged diff against the historical base. Confirm the two local commits and all changed/untracked items remain wanted.
2. Resolve the Git-root/runtime-path decision above. Keep the existing F: root and D: historical checkout untouched until that decision is explicit. The staged repository can remain a review-only child checkout in the meantime.
3. Before accepting a cutover, create a fresh dated backup of any files changed since this snapshot and verify hashes. Do not use `reset --hard`, force operations, broad clean commands, or a blanket add.
4. For rollback before cutover, discard only the staged review copy after explicit review; restore any needed file from the verified `_recovery` snapshots. The two original workspaces are still present, so no restoration or rollback has been needed.
5. After acceptance, use a separately reviewed changeset/branch and review it before any commit. Commit and push are outside this phase and require a separate explicit checkpoint.

## Work performed and boundary

Backups, verification manifest, staged copies, documentation imports and staged Git exclusions were created. No original source assets, Filmora files, validated environment, renderer code, original Git metadata or GitHub content was modified. No software was installed; no test, runtime launch, model load, GPU render, Ariadne integration, commit, merge or push was performed.

**Checkpoint:** review the stage and decide the final Git-root/runtime-path arrangement. Stop here; production development has not begun.
