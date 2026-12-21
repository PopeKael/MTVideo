# MT Video — Phase 01C Consolidation and GitHub Synchronisation

**Date:** 2026-12-10 (Asia/Bangkok)  
**Status:** Consolidation and GitHub synchronization verified.

**Repository name update (2026-12-21):** The canonical repository is now [PopeKael/MTVideo](https://github.com/PopeKael/MTVideo). The remote name below records the Phase 01C state.

## Canonical arrangement

- Project and Git root: `F:\MTVideo`.
- Remote: `https://github.com/PopeKael/local-music-video-renderer` (`origin`); repository remains private.
- Native Windows runtime remains at its existing `F:\MTVideo\runtime` location.
- Historical renderer checkout remains at `D:\Documents\Codex\2026-08-11\local-music-video-renderer`.
- Review stage remains at `F:\MTVideo\_staging\Phase01B-20261210\repository`.
- Recovery copies remain under `F:\MTVideo\_recovery\Phase01B-20261210` and `F:\MTVideo\_recovery\Phase01C-20261210`.

The root now uses the historical renderer's Git lineage. The former F: root Git metadata, which had tree capture refs and no `HEAD`, is preserved at `F:\MTVideo\_recovery\Phase01C-20261210\original-root-git`. The full Phase 01B workspace backup also retains the original metadata and workspace state. Neither recovery area, the stage, nor the historical D: checkout was deleted or relocated.

## History and work disposition

The history is linear and preserves the two previously unpublished renderer commits:

| Commit | Disposition |
|---|---|
| `1471370c982e4d4387717a117ec4487155f0e19a` | Existing GitHub `main` base. |
| `253b96ec3beb7cf73a1ac25053e86bc3536934aa` | Preserved: “Restore Wan2.2 backend after Hunyuan evaluation”. |
| `e92a418a3ea01faf6851d62bbd87e6ae767791af` | Preserved: “Add live clip progress indicator”. |
| `5cbd84f` | Consolidation commit; adds MT Video documentation, native Windows scripts/workflows and project constraints, and carries the reviewed historical renderer work. |

The renderer's former modified files (`README.md`, `app.py`, `start_renderer.ps1`, `static/index.html`, `stop_renderer.ps1`) are in the consolidation commit. The root README is the MT Video workspace README; the historical renderer README is retained at `docs/LEGACY_RENDERER_README.md`, and the former MT Video README is retained at `docs/MTVIDEO_WORKSPACE_README.md`. Historical WSL renderer code remains intact as an optional implementation; WSL is not made a dependency of the Windows workflows.

The untracked `static/ariadne-network-backdrop.png` is committed as an application presentation asset. `static/default-keyframe.png` remains a local, ignored working input. The original F: Git tree snapshots were not imported into the renderer object history because one capture included the source-media tree; they remain recoverable from the untouched backup.

## Exclusions and commit review

The consolidation commit contains 35 files (2,412 insertions and 106 deletions). A staged-path guard reported zero prohibited paths. `static/default-keyframe.png` was not staged; the Ariadne backdrop was staged. The commit excludes:

- Source assets under `Input Reference`, including audio, images, captions and Filmora material.
- Generated outputs, intermediate media, caches and work/log folders.
- Model weights, ComfyUI/runtime files and virtual environments.
- Recovery and staging directories, local provenance manifests, and repository snapshots.
- Credentials, environment files, keys and certificates.

The consolidated `.gitignore` covers these project directories, common media and model-weight extensions, and local secrets. Read-only `git check-ignore` checks confirmed representative source media, outputs, `work`, models, runtime, logs, local repository snapshots, recovery/staging directories, provenance and credentials are excluded. Runtime and source files remain in place; no Filmora project, source media, model, or runtime file was edited.

## Native Windows path checks

Non-destructive existence and configuration checks confirmed the previously validated paths remain rooted in the canonical workspace: `runtime\py312-rocm102\Scripts\python.exe`, `runtime\ComfyUI\main.py`, and `runtime\config\phase2_model_paths.yaml`. The five imported ComfyUI workflow JSON files parsed successfully. This checks file presence and JSON syntax only; no renderer, ComfyUI service, Python runtime, GPU workload, or video generation was started. Existing script contents were not refactored.

## Backup verification

Phase 01B's recorded verification remains the evidence for the source and historical checkout copies: 71 backup comparisons, 737 staged-import comparisons, and 1,100 historical-file comparisons, all with zero hash mismatches; the full workspace and renderer snapshots had no missing paths or length mismatches. Its manifests and logs remain local under `_recovery` and are excluded from Git. For this cutover, the archived original root `.git` was checked at 158 files / 578,195,645 bytes against the pre-cutover root metadata copy, with zero file-hash differences. These recovery and staging locations are intentionally retained.

## Synchronisation record

- Before commit, `git fetch origin` succeeded. The fetched `origin/main` remained `1471370c982e4d4387717a117ec4487155f0e19a`, an ancestor of local `main`; no unexpected remote commit or conflict was found.
- Consolidation commit: `5cbd84f` (`Consolidate MT Video with renderer repository`).
- The report was committed separately as `d25003ce93eb82678206930bbd98e8d46e06736c` (`Document Phase 01C repository synchronization`).
- `git fetch origin` completed after the push; `main` and `origin/main` both resolved to `d25003ce93eb82678206930bbd98e8d46e06736c`. The working tree was clean.
- Both commits were pushed as a fast-forward to the existing `origin/main`; no history rewrite was used. The repository remote URL still resolves to the approved canonical GitHub repository.

## Remaining boundaries and limitations

- Ariadne integration remains documentation-only. The retained Ariadne-themed UI and local link are historical presentation/navigation evidence, not a callable host API or resource-admission integration.
- The historical GitHub branch `codex/video-comfy-status-20261031` was observed during consolidation and left untouched.
- No production stage, GPU workload, runtime launch, Filmora repair, application refactor, or Ariadne integration was performed.
- No new software or models were installed or downloaded. No paid generation service was used.

**Checkpoint:** stop after the final push and local/remote parity and clean-tree checks. Production development belongs to a later approved phase.
