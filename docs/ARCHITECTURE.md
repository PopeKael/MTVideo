# Architecture and reference projects

## Production architecture

MT Video owns the song, timeline, references, shot plan, approvals, render requests, provenance and assembly. Each production component must be independently executable through scripts using a common project manifest. The manifest and production stages are planned work.

Inference adapters translate requests into engine-specific workflows and report capabilities, resources, results and failures. ComfyUI/Wan is the validated short-clip baseline. Other engines require their own acceptance tests. Keep engine details out of creative state.

Ariadne may provide job queues, scheduling, model selection, resource management, stage execution and monitoring, asset handovers, checkpoints and recovery. Its Rust Host is the intended authority for shared GPU admission and release when integrated. MT Video must remain usable without Ariadne. No end-to-end Host integration has been validated here.

Persist inputs and outputs per shot, including seed, workflow/model versions, attempts and approvals. Technical checks cover decoded output, timing and resource release. Human review covers identity, performance, lip sync and editorial quality. Approved shots should survive retries of other shots.

## Phase 1 baseline

Use upstream ComfyUI as the rendering and workflow backend. Keep its checkout and Python environment in `runtime/`, separate from this project’s documentation and scripts. Bind the UI and API to `127.0.0.1`. Store model-path configuration locally and point it at existing model directories without changing their contents.

The Phase 1 image workflow should exercise checkpoint loading, GPU sampling, and the real VAE decode path. It should save an inspectable PNG and machine-readable timing/resource measurements. Latent preview alone does not meet the decode criterion.

## Historical candidate references

Repository and license notes checked against upstream sources on 2026-11-27. These are design references, not installed dependencies or proof of AMD compatibility. The original startup assessment below was superseded by [successful baseline testing](TEST_RESULTS.md):

- [ComfyUI](https://github.com/Comfy-Org/ComfyUI) — primary graph/backend; the project license is GPL-3.0. The pinned native Windows baseline subsequently passed outside the Codex sandbox.
- [ComfyUI-Music-to-Video](https://github.com/GeekatplayStudio/ComfyUI-Music-to-Video) — closest match to the full-song-first design. It ships all-in-one and modular song/timeline → storyboard/reference cards → video workflows, saves completed segments, and batches/resumes work. Code is MIT. Its current optional analysis dependencies include librosa, transcription backends and Demucs; it requires `ffmpeg`/`ffprobe` outside pip. Some documented transcription CUDA wheels are NVIDIA-specific, so the selected path would need review before installing on this AMD system.
- [VocaVid](https://github.com/Edakuban/VocaVid) — useful project-state and review-UI reference: local FastAPI, SQLite project persistence, storyboard cards, approved-clip protection, per-segment retry, ComfyUI workflow JSONs and Kdenlive assembly. It requires ffmpeg; faster-whisper and librosa support analysis. Its code license is AGPL-3.0, a material difference if its server code is reused or modified.
- [ComfyUI-OneShotMV](https://github.com/VisualFrisson/ComfyUI-OneShotMV) — integrated song analysis, cast/world planning, portraits, LTX audio-conditioned clips, beat-aware edit, SyncNet/identity/framing checks, retries, and EDL/XML exports. Code is MIT, but the models have separate licenses, including Krea/LTX terms and optional research-only or unstated-license weights. Its default 24-GB model set is about 73 GB and expects at least 64 GB system RAM; full set is about 144 GB and targets 48-GB GPUs. Reported tests use an NVIDIA RTX PRO 6000. Do not install its model set on this baseline.
- [MuseTalk](https://github.com/TMElyralab/MuseTalk) — a post-processing lip-sync candidate with MIT code, but its documented setup pins Python 3.10, CUDA 11.7/11.8 and PyTorch 2.0.1. Its listed Windows minimum was an NVIDIA RTX 3050 Ti 4-GB. The code is not an AMD-ready drop-in; model and third-party weight terms still need to be checked individually.
- [LatentSync](https://github.com/bytedance/LatentSync) — separate audio-conditioned latent-diffusion lip-sync approach; code is Apache-2.0. Current setup pins Torch 2.5.1 plus CUDA 12.1 wheels and `onnxruntime-gpu`; AMD/ROCm support is not documented. Its repository lists 18 GB minimum VRAM for v1.6, above this 16-GB card, while v1.5 lists 8 GB. It is not a fit to test until the runtime and compatibility path are established.

These checks cover the upstream README/workflow inventory, dependency declarations, model-size notes and top-level code license, not a dependency-by-dependency legal review or local execution. Model and third-party licenses remain separate. Advertised features are not evidence of successful execution.

Shallow source snapshots used for the local code/workflow review are under `references/repositories/` (Git-ignored). Their exact revisions and inspected areas are listed in [references/README.md](../references/README.md).

## Later system shape

The intended pipeline is staged: preserve and analyse source audio; create a complete-song storyboard; plan renderable shots and character references; generate and validate shots; optionally apply singing performance/lip-sync; assemble and synchronize the timeline; retain per-shot assets and checkpoints so work can pause, resume, and regenerate locally. Model and post-processing choices remain replaceable.
