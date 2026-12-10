# Prior working environments and implementation notes

Inventory date: 2026-11-27. This note compares existing Ariadne and renderer evidence with MT Video's current isolated Windows environment. Existing installations were inspected read-only; no Ariadne or renderer files were changed.

## Ariadne Image Studio

### Confirmed in the current source

- `D:\Downloads\Ariadne\control-plane\server.py` defaults to a separate Windows ComfyUI checkout at `C:\Users\Warren\ComfyUI-Installs\ComfyUI\ComfyUI`, with its interpreter at `.venv\Scripts\python.exe`.
- The default ComfyUI API is `http://127.0.0.1:8188`. The default model directory is `C:\Users\Warren\ComfyUI-Shared\models\checkpoints`. These values can be overridden by `ARIADNE_IMAGE_ENGINE_ROOT`, `ARIADNE_IMAGE_ENGINE_PYTHON`, `ARIADNE_IMAGE_ENGINE_URL`, `ARIADNE_IMAGE_ENGINE_PORT`, and `ARIADNE_IMAGE_MODEL_ROOT`.
- The configured ComfyUI directory exists at inspection time. Its Git revision is `dec5d9450a5290bcf63430409ea41018e67f41c3`; its model directory is a junction to `D:\AI\Models\ComfyUI`, where the existing SDXL base checkpoint is present. The current venv reports `torch==2.9.1+rocm7.2.1`, `torchvision==0.24.1+rocm7.2.1`, `torchaudio==2.9.1+rocm7.2.1`, `comfyui_frontend_package==1.47.12`, and `comfyui-embedded-docs==0.5.9` (`rocm` and `rocm-sdk-core` 7.2.1; no `rocm-sdk-libraries` distribution).
- The current Ariadne launcher runs `[IMAGE_ENGINE_PYTHON, "main.py", "--listen", "127.0.0.1", "--port", "8188"]` with the ComfyUI root as its working directory, then checks `/system_stats`. The engine log path is `D:\Downloads\Ariadne\control-plane\runtime\image-engine.log`.
- Ariadne builds a native ComfyUI SDXL graph using `CheckpointLoaderSimple`; its unit tests assert the 768x768 size and model selection. Those tests mock the ComfyUI request/history and output bytes, so they are implementation tests, not GPU-generation evidence.
- Vault records report real successful 768x768 SDXL generation, including a 205-second successful run recorded on 2026-10-10 and another result in the November 2 Create review. This supports the historical result, but does not recover the exact historical venv lock, driver, ComfyUI revision, or environment-variable overrides.
- The SDXL checkpoint already present on this workstation is `D:\AI\Models\ComfyUI\checkpoints\sd_xl_base_1.0.safetensors` (6,938,078,334 bytes; modified 2026-09-16). Do not copy or modify it.

### Exact historical environment still unknown

The installed Ariadne source and venv now give a concrete present configuration, but they do not prove that every September/November historical run used these same values. The historical run's exact environment-variable overrides, workflow seed/settings, and generated PNG path were not recovered. The current package versions nominally match the ROCm 7.2.1 / PyTorch 2.9.1 family that failed in an earlier MT Video sandbox test. That is consistent with the later evidence that sandbox execution is the boundary, but the two venvs have not been byte-for-byte compared or retested against the active Ariadne workflow. No such GPU test was started while preserving GPU availability.

## Local music-video renderer

### Confirmed from the original checkout and its handover/results

- Checkout: `D:\Documents\Codex\2026-08-11\local-music-video-renderer`; current HEAD is `e92a418a3ea01faf6851d62bbd87e6ae767791af`. The checkout has modified tracked files and untracked images. It was left untouched.
- The committed Wan launcher uses WSL distro `Ubuntu-24.04`, isolated Linux ComfyUI at `/root/lmv-comfyui`, and Python at `/root/lmv-rocm-venv/bin/python`. It starts ComfyUI on `127.0.0.1:8188`; the committed browser control page uses `127.0.0.1:8765`.
- The handover and pilot notes identify Ubuntu 24.04 / WSL2, ROCm and HIP 7.2, PyTorch 2.9.1, `gfx1101`, and successful real GPU tensor computation. A separate ComfyUI 0.31.0 checkout was used; Windows ComfyUI was kept outside that workflow.
- The Wan 2.2 TI2V-5B model was `wan2.2_ti2v_5B_fp16.safetensors`; the VAE was `wan2.2_vae.safetensors`; `umt5_xxl_fp8_e4m3fn_scaled.safetensors` was linked read-only from the existing model store. The normal ComfyUI model location was under `/root/lmv-comfyui/models`; the exact source path of the UMT5 symlink was not recovered from the surviving notes.
- A controlled pilot completed at 640x384, 17 frames, 24 fps, 10 steps, fixed seed, using ComfyUI tiled VAE fallback after the regular VAE allocation ran out of VRAM. The handover later records a successful 720-class clip at 1280x704, 73 frames, 24 fps, 16 steps. The exact seed and output filename for that later clip are not recorded in the handover excerpt.
- Windows launch command in the original checkout: `py -3 app.py --renderer-app` (the included `start_renderer.ps1` starts this hidden and opens the browser). The committed app launches the Linux backend with the command recorded in its `START_COMMAND` constant.

### Current checkout drift and current WSL limitation

- The modified working tree changes the UI/API port to 8766 and describes HunyuanVideo 1.5 Q5_K_M. Its current `app.py` declares ComfyUI and venv paths under `/home/warren/projects/`, while its `START_COMMAND` still invokes `/root/lmv-rocm-venv/bin/python` and `/root/lmv-comfyui/main.py`. That path mismatch is present in the uncommitted tree and is not resolved here. Its README reports later 640x384 / 17-frame Hunyuan tests. These changes are not the historical Wan 2.2 configuration and must not be used to infer the old Wan environment.
- The handover describes a later Hunyuan Q5 experiment as successful at 640x384, 17 frames, 24 fps; this is separate evidence from the Wan 2.2 1280x704 result.
- A read-only `wsl.exe --list --verbose` and WSL inventory attempt currently fail with `Wsl/0x80070422` (“service cannot be started”). At the inspection snapshot there was no listener on ports 8188, 8766, or the committed 8765. No WSL runtime or GPU workload was started to investigate further.
- Historical evidence establishes that the renderer has worked on this workstation; it does not establish that the current WSL installation is running or available today. Ariadne and the renderer remain separate projects. MT Video can reuse the engine layout and lessons without importing Ariadne as a dependency.

## Comparison with MT Video

| Area | Prior working evidence | MT Video current evidence |
|---|---|---|
| Runtime boundary | Linux ROCm 7.2 / PyTorch 2.9.1 under WSL2 for Wan; Ariadne used a separately configured Windows ComfyUI | Windows project venv, ROCm 10.2 / PyTorch 2.15.0, ComfyUI 0.46.0 |
| GPU operation | Historical WSL tensor and Wan workflows completed | The same MT Video venv succeeds outside the Codex sandbox; Codex sandbox crashes at HIP allocation |
| Model route | Wan model files and ComfyUI stayed inside WSL; Ariadne SDXL used its Windows ComfyUI integration | Existing SDXL checkpoint loaded read-only from `D:\AI\Models\ComfyUI` |
| Failure boundary | No historical match to the Codex sandbox crash is established | Sandbox `hipMalloc` crash and `Path.resolve` access denial both disappear in ordinary Windows execution |

The evidence favors reusing the known-good WSL renderer for any future video-engine choice and treating the MT Video failures as Codex-sandbox restrictions, rather than installing another ROCm stack. WSL is presently unavailable, and MT Video's separate SDXL baseline has now passed outside the sandbox. No Ariadne runtime dependency is needed.
