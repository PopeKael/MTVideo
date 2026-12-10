# MT Video — Repository Lineage and Reconciliation Review

**Review date:** 2026-12-10 (Asia/Bangkok)  
**Scope:** Read-only comparison of the current `F:\MTVideo` workspace, the historical local renderer checkout and the canonical GitHub repository. This review changes only the project documentation; Git metadata, source assets and runtime environments were not changed.

## Executive findings

- The canonical repository is the private GitHub repository [`PopeKael/local-music-video-renderer`](https://github.com/PopeKael/local-music-video-renderer), default branch `main`. GitHub currently reports `main` at `1471370c982e4d4387717a117ec4487155f0e19a` (commit “Add full interface test handover”). A second remote branch, `codex/video-comfy-status-20261031`, points at `3cc994f61326c17a972faaea1a537542bb456339`.
- Historical checkout: `D:\Documents\Codex\2026-08-11\local-music-video-renderer`. Its local `main` tracks `origin/main`; the local tracking ref agrees with GitHub’s current `main`. It contains the entire canonical history plus two local commits (`253b96e` and `e92a418`), so it is two commits ahead. Its working tree also has five modified tracked files and two untracked PNGs. None were changed.
- Current project workspace: `F:\MTVideo`. It is a separate Git repository on `main` with no commit yet and no configured remote. Its project files, docs and source-asset directory are untracked. Its Git history is therefore not connected to the canonical renderer history. Do not use a blanket `git add` or make the first commit until the ignored/untracked file scope has been reviewed; source media must stay out of Git.
- The Phase 01A source inventory is complete at [`PHASE01A_ASSET_INVENTORY.md`](PHASE01A_ASSET_INVENTORY.md). Its 64 files under `Input Reference` remain local and unchanged. It records that no Filmora project/interchange file was found there and that the two referenced SRTs were found in the D: Filmora `Srts` directory. No source was copied or moved.
- The historical renderer contains useful ComfyUI control and status patterns, but it is a single-provider pilot, not a resumable production orchestrator. Several lifecycle behaviors need correction and deliberate ownership checks before any reuse.

## Evidence and confidence labels

| Label | Meaning in this review |
|---|---|
| **Live verified** | Read-only Git status/history or GitHub repository metadata observed for this review. |
| **Source inspected** | Behavior visible in the local code and docs; this is not a claim that the feature was executed successfully today. |
| **Prior run recorded** | Historical project notes/README record a successful run; this review did not repeat that GPU workload. |
| **Not established** | The inspected evidence does not answer the question; treat as open. |

### Repository relationship — live verified

The historical checkout’s remote URL is `https://github.com/PopeKael/local-music-video-renderer.git`. Its remote-tracking `origin/main` is `1471370...`, the same SHA reported by GitHub’s current `main`. The local branch is `e92a418...` with two commits beyond that point, in this order:

1. `253b96e` — “Restore Wan2.2 backend after Hunyuan evaluation”
2. `e92a418` — “Add live clip progress indicator”

Current historical-checkout status: `main...origin/main [ahead 2]`; modified `README.md`, `app.py`, `start_renderer.ps1`, `static/index.html` and `stop_renderer.ps1`; untracked `static/ariadne-network-backdrop.png` and `static/default-keyframe.png`. The working diff is substantial in `app.py` and the web page. The local README currently describes HunyuanVideo while the local branch’s latest commit message says the backend was restored to Wan 2.2; inspect this exact mix of committed and uncommitted changes before selecting any files for reuse.

The GitHub repository is private, not archived, and has no `LICENSE` file in its current root listing. No open-source reuse grant is established by the reviewed repository metadata. Internal adaptation should retain authorship/provenance; external redistribution or relicensing requires an owner decision.

`F:\MTVideo` is a distinct initialized repository with no `HEAD` commit or remote. The workspace has not been connected to GitHub, and no relationship between its `.git` state and the historical checkout’s history exists. The currently untracked source material and project documentation are not part of canonical GitHub history.

## Historical renderer: demonstrated and inspected scope

| Area | Evidence | Assessment for MT Video |
|---|---|---|
| **ComfyUI/ROCm render path** | **Prior run recorded** in the historical handover and project notes: a WSL Ubuntu 24.04 ComfyUI setup on RX 7800 XT completed Wan 2.2 clips, including 1280×704 / 73 frames / 24 fps; a separate Hunyuan Q5 pilot is also recorded. | It establishes prior operation on this workstation, not current availability. Historical notes report WSL service failure `Wsl/0x80070422`; do not treat the renderer as currently runnable. It is separate from MT Video’s validated native Windows AMD ROCm environment and must not replace or alter that environment. |
| **Resource status** | **Source inspected:** `/api/status` calls ComfyUI `/system_stats` and returns device VRAM total/free/used and RAM total/free/used, device/version and backend uptime. The page refreshes periodically. | Reusable as a telemetry idea or adapter. It has no recorded peak sampling, reservation/coordination, cross-workload attribution or preflight estimate. WSL-reported free RAM is not a substitute for a Windows host-wide availability check. The UI contains a hard-coded “16 GB available” display when offline; this is not live inventory. |
| **ComfyUI lifecycle** | **Source inspected:** local API routes start, stop and poll ComfyUI; a watchdog/reaper stops the backend after UI inactivity; ComfyUI uses localhost `127.0.0.1:8188`. | Useful lifecycle outline, but unsafe to transplant as-is. The `pkill` pattern can stop any matching ComfyUI path in that distro; the Windows stop script has a fallback kill. `wsl.exe --terminate Ubuntu-24.04` terminates the whole distro and may affect unrelated work. The reaper also makes automatic shutdown a policy choice. Any future stop operation must verify exact process ownership and never terminate a shared distro. |
| **Render controls/progress** | **Source inspected:** local-only HTTP server exposes status, start/stop, generate and history routes; uses ComfyUI prompt/history APIs; supports a keyframe, prompt, negative prompt, seed, resolution presets, duration/frame count and steps; reports progress from ComfyUI history and parsed logs. | Good candidate patterns for a callable provider adapter and human-triggered shot generation. Current code is tightly coupled to one Wan graph, fixed node IDs/output assumptions, WSL paths and in-memory globals. Progress parsed from log text is brittle. It does not provide durable jobs, recovery after process restart, stage checkpoints, provenance manifest, multi-shot timeline, approval records or provider independence. |
| **Output preservation** | **Source inspected:** rendered output is copied from WSL into the renderer’s `outputs` folder for browser retrieval. | Copying across the runtime boundary is a useful pattern, but output naming/manifest/provenance and archival policy need review. Current copy behavior is not a project-wide immutable asset system. |
| **Approval** | **Source inspected:** the operator selects keyframe/settings and explicitly submits a clip. | Manual shot initiation exists. There are no explicit approve/reject checkpoints for generated takes or edit assembly, nor an auditable approval history. |
| **Dependencies** | Current source imports Python standard-library modules and invokes ComfyUI, WSL and PowerShell/Windows processes. No Anthropic SDK or Claude-specific tool protocol was found in the reviewed files. | A Codex-controlled caller could invoke the local HTTP interface in principle; agent compatibility is not local-verified and the API would need stable documented contracts and access controls before production use. |
| **Commercial services and costs** | The reviewed renderer README/code describes local ComfyUI/ROCm processing and no hosted generation API. | No per-generation commercial service charge is apparent in the reviewed implementation. Hardware time, electricity, storage and maintenance still cost something; no measured cost-per-clip was established. This does not change the separate optional Leonardo allowance for the music-video project. |
| **Licensing** | GitHub repo is private and no `LICENSE` file was listed. | Rights to reuse internally appear to be an owner-controlled project decision; rights to distribute, publish or relicense remain unresolved. |

### Windows and AMD compatibility

- **Source inspected:** Windows PowerShell launchers start the local Python interface; the backend path in the committed renderer targets Ubuntu 24.04 under WSL and localhost ComfyUI.
- **Prior run recorded:** the renderer handover reports ROCm/HIP 7.2, PyTorch 2.9.1 and RX 7800 XT GPU execution under WSL, and successful short Wan/Hunyuan outputs.
- **Not locally verified now:** this assignment did not launch WSL, ComfyUI, the renderer, or a GPU job. The prior inventory’s `Wsl/0x80070422` remains the latest documented runtime status. No claim is made that WSL has recovered.
- The current local diff introduces configurable Linux paths under `/home/warren/projects/...` while its Windows start command still uses `/root/...`. That mismatch is visible in the uncommitted `app.py`; do not resolve it by copying the whole working tree or changing the machine’s validated Windows ROCm stack.

## Reuse candidates

Reuse by extraction or adaptation after human review, not by wholesale checkout replacement:

1. **ComfyUI provider adapter concepts:** construct a graph, queue via the ComfyUI HTTP API, poll job history, retrieve result metadata, and copy completed output into a project-owned job directory.
2. **Local status payload:** backend state, reported free/used GPU memory, RAM, version, uptime and active clip progress can inform an MT Video stage status interface. Add Windows-level resource sampling, before/peak/after measurements and explicit uncertainty before using it for resource decisions.
3. **Operator controls:** start only a renderer-owned backend, submit a bounded shot request, inspect progress, and request a stop. Bind all controls to a process/job identity rather than a broad name match.
4. **Shot parameter validation:** landscape presets and frame-rate-valid frame counts are useful validation concepts. The production interface should retain exact integer frame ranges and timebase in job records.
5. **Portable interface boundary:** local HTTP is already separable from the page at a basic level, but route schemas and renderer logic need extraction into documented callable stage operations. This remains a future approval item, not current implementation.

Do **not** directly reuse without repair: the idle auto-reaper, broad `pkill`/WSL distro termination, hard-coded WSL filesystem paths, log-regex progress as the sole source of truth, in-memory active-job state, fixed ComfyUI node IDs, or the current static UI as a required product shell.

## Safe reconciliation strategy for approval

No reconciliation was performed. Proposed sequence:

1. **Keep the current assets and both working trees frozen.** Preserve `F:\MTVideo\Input Reference`, its project docs, the historical checkout’s committed history, diffs and two untracked images, and every existing runtime/model directory. Keep Filmora originals on D:/G: pristine; any future production copy goes to an approved F: job area.
2. **Approve a preservation snapshot before touching Git metadata.** Capture the historical checkout’s branch/ref list, `git status`, full binary-safe diff, and both untracked PNGs in a separate dated backup location; verify the snapshot before any reset, checkout, cherry-pick or merge is considered. Record the current F: file inventory and hashes separately. A stash alone would not preserve all untracked assets and should not be the sole backup.
3. **Use GitHub `main` as the canonical history.** The historical checkout already has the right origin and common history, so review its two ahead commits and working diff individually. Decide whether the two commits and/or any working changes are wanted; do not force-push or rewrite canonical history.
4. **Keep `F:\MTVideo`’s source/assets workspace out of that Git history by default.** The least risky future option is a fresh full-history clone/worktree of the canonical repo in a new, empty child directory under `F:\MTVideo` (for example `F:\MTVideo\renderer`), without replacing the current root. Bring in only reviewed, non-media documentation/code changes from the root workspace. Keep source media, model files, outputs and local runtime paths ignored and outside commits. This lets the fast F: drive remain the production workspace while retaining the existing initialized root repository as-is until Warren chooses otherwise.
5. **Reconcile in an isolated branch and verify.** After approval, compare each selected file, preserve provenance, run only the approved checks, check that original asset hashes and validated environment paths are unchanged, and review the resulting diff before any merge or push. Push remains a separate explicit decision.

Alternative: convert `F:\MTVideo` itself into the canonical checkout. This would entangle an initialized no-commit repository containing untracked assets/docs with the renderer Git tree and risks mass staging or path collision. Defer it unless Warren explicitly prefers a root-level checkout and approves a carefully staged backup-and-migration plan.

## Decisions still required

1. Is the proposed nested clean clone/worktree under `F:\MTVideo` acceptable as the eventual canonical development location, leaving the current workspace root untouched?
2. Should the two local commits (`253b96e`, `e92a418`) be retained as candidate work for review, and should the current five-file diff and two untracked images remain part of future renderer development?
3. Is internal reuse of the private repository authorized, and are there any license or attribution expectations before code is copied or adapted?
4. Should resource-aware backend shutdown be manual-only, or can an idle timeout be used after reliable process ownership is established?
5. Which renderer baseline is intended for future work: the local branch’s restored Wan 2.2 history, the remote main state at the handover commit, or a separately validated configuration? Current runtime availability must be checked before relying on any of them.

## Review boundary

This report completes the requested repository findings and proposes a strategy only. No merge, overwrite, relocation, deletion, source copy, push, environment change, software install, runtime launch or generation was performed. The Phase 01A canonical asset candidates remain awaiting human approval as documented in the inventory.
