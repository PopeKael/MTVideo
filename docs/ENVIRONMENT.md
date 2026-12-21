# Environment inventory

This is the dated inventory for the validated native Windows baseline. Later results and limits are summarized in the [continuation checkpoint](CONTINUATION.md). Historical paths and failed attempts describe their inspection context.

Inventory date: 2026-11-27 (Asia/Bangkok). Source: Windows `dxdiag` report saved locally at `logs/dxdiag.xml`; project-volume capacity from the Windows filesystem API.

## Machine

| Item | Observed value |
|---|---|
| OS | Windows 11 Enterprise 64-bit, build 26200 |
| CPU | Intel Core i9-11900KF, 8 cores / 16 logical CPUs |
| System RAM | 32,642 MB |
| GPU | AMD Radeon RX 7800 XT, Navi 32, target `gfx1101` |
| Dedicated / shared graphics memory | 16,176 MB / 16,321 MB |
| Driver | 32.0.32029.2010, dated 2026-11-18, WDDM 3.2 |
| F: volume | 931.5 GB total, 176 GB free at inventory |

## Existing Python and models

- Existing system Python is 3.12.0, 64-bit. The selected runtime is the project-local `runtime/py312-rocm102` virtual environment; all project packages remain inside it. The system interpreter was not updated or altered.
- Existing checkpoints include SDXL base (`D:\AI\Models\ComfyUI\checkpoints\sd_xl_base_1.0.safetensors`, about 6.46 GB) and a Z-Image-Turbo collection under `D:\AI\Models\HuggingFace\hub`. Use read-only model-path configuration if suitable; do not copy or edit original files.
- Other observed stores: `D:\AI\Models` about 116.18 GB and `C:\Users\Warren\.lmstudio\models` about 17.35 GB. These include unrelated LLM/audio models and are not ComfyUI dependencies.

## Runtime and compatibility

Current project runtime: AMD ROCm 10.2 / PyTorch 2.15.0 with `gfx1101` packages in `runtime/py312-rocm102`, using the existing Python 3.12.0 interpreter. ComfyUI 0.46.0 is pinned to upstream commit `7c78b5641ab2d6cb7f7766a183a8a43a59de0a8b`; its core requirements resolve without replacing the ROCm packages.

The installed graphics stack is Windows 11 25H2 build 26200, Adrenalin 26.11.2 / driver 32.0.32029.2010, and RX 7800 XT (`gfx1101`). AMD's ROCm 10.2 compatibility matrix lists Windows 11 25H2, Adrenalin 26.11.2, `gfx1101`, and RX 7800 XT; the matching PyTorch 2.15 release is therefore the best-supported of the tested Windows package sets. AMD's 7.2.1 Windows documentation requires driver 26.2.2 and its Windows hardware list does not name the RX 7800 XT, so that old Windows package test was not a confirmed supported pairing. No further ROCm/PyTorch packages were installed during this remediation.

The earlier ROCm 10.0 / PyTorch 2.13 Windows attempt followed ComfyUI's AMD recommendation, but the exact package/Windows/hardware pairing was not independently established from AMD's current compatibility matrix. It is not needed now: ROCm 10.2 / PyTorch 2.15 passes the minimal GPU and SDXL tests outside the Codex sandbox. All previously observed failures are recorded with their execution context in [TEST_RESULTS.md](TEST_RESULTS.md).

There is also a pre-existing system Python 3.12 installation containing ROCm SDK 7.14.0 and PyTorch 2.12.0+rocm7.14.0, plus a `gfx1101` device package. It was discovered read-only and left untouched. The old Ariadne exact package configuration is not fully recovered; see [PRIOR_WORKING_ENVIRONMENTS.md](PRIOR_WORKING_ENVIRONMENTS.md).

References: [AMD ROCm 10.2 compatibility matrix](https://rocm.docs.amd.com/en/latest/compatibility/compatibility-matrix.html), [AMD PyTorch 10.2 installation](https://rocm.docs.amd.com/projects/ai-ecosystem/en/latest/frameworks/pytorch/install.html), [AMD Windows support matrix](https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/compatibility/compatibilityrad/windows/windows_compatibility.html), [AMD Windows ROCm 7.2.1 installation](https://rocm.docs.amd.com/projects/radeon-ryzen/en/docs-7.2.1/docs/install/installrad/windows/install-pytorch.html).

## Existing Windows runtime inventory

- No standalone HIP SDK installation was found in `C:\Program Files\AMD`; no HIP/ROCm/HSA/CUDA environment variables are set. The system Python's `hipcc`/`hipconfig` command shims and SDK packages are pre-existing and untouched.
- Multiple `amdhip64_7.dll` copies exist in the project package, Python 3.13 package, old ROCm 7.2.1 package, System32, and driver store. The project venv DLL (`runtime/py312-rocm102/Lib/site-packages/_rocm_sdk_core/bin/amdhip64_7.dll`) and `C:\Windows\System32\amdhip64_7.dll` both report file version 10.0.3686.0 but have different SHA-256 values: project `1742ADA70FB013062B062F03D7720E7BDDCF42C548388D1BB07C32F9AD5F7B16`; System32 `E0681CAB356B1F2CAE7C180DB6DD5D027C32CB83A3901D03DF3533A00312F2F7`.
- A live module inventory of the failing MT Video Python process shows the project venv's `_rocm_sdk_core\bin\amdhip64_7.dll`, `amd_comgr.dll`, `hiprtc0717.dll`, `rocm-openblas.dll`, `_rocm_sdk_libraries\bin\hipblas.dll`, `MIOpen.dll`, and PyTorch HIP DLLs. System32's DLL was not loaded; PATH/System32 shadowing is not the cause of the observed project-process failure.
- PnP reports one present display adapter, the RX 7800 XT. The i9-11900KF has no integrated graphics. No competing integrated GPU or device-selection ambiguity was found.

## Phase 2 video test assets

- The Phase 1 runtime remains pinned: Python 3.12.0, PyTorch `2.15.0+rocm10.2.0`, and ComfyUI `0.46.0` at `7c78b5641ab2d6cb7f7766a183a8a43a59de0a8b`. No ROCm/PyTorch package was upgraded or reinstalled for Phase 2.
- The selected ComfyUI core workflow is Wan 2.2 TI2V-5B. The official diffusion checkpoint is stored under the ignored project model path `models/diffusion_models/wan2.2_ti2v_5B_fp16.safetensors` (9,999,658,848 bytes; SHA-256 `456F901338BD9EADBDED3828B819109A9B68E8A525CA5CF8D0049A69FCFECA1E`). Its matching VAE is `models/vae/wan2.2_vae.safetensors` (1,409,400,960 bytes; SHA-256 `E40321BD36B9709991DAE2530EB4AC303DD168276980D3E9BC4B6E2B75FED156`).
- The 6,735,906,897-byte UMT5 FP8 encoder is reused read-only from `D:\AI\Models\ComfyUI\text_encoders\umt5_xxl_fp8_e4m3fn_scaled.safetensors` (SHA-256 `C3355D30191F1F066B26D93FBA017AE9809DCE6C627DDA5F6A66EAA651204F68`). The ignored `runtime/config/phase2_model_paths.yaml` adds only that model directory and the project-local test models to ComfyUI's search paths.
- The reference teapot PNG is copied from the accepted Phase 1 output to the ignored ComfyUI input directory; the source image remains unchanged. The API graph is `workflows/phase2_wan22_ti2v5b_i2v_api.json`. Run through `scripts/launch_phase2_comfy.ps1` and `scripts/run_phase2_wan_test.ps1` in an ordinary Windows PowerShell process; the server is restricted to `127.0.0.1:8188`.
- The current test script requires at least 16 GiB of available physical RAM before submitting a job. This is a local safety threshold based on the partial run's measured memory growth, not a model vendor minimum. The second attempt began with 12.89 GiB available and fell to 0.80 GiB before it was stopped; the test runner now refuses to start under 16 GiB.

The initial Wan inference evidence and precise limits are in [TEST_RESULTS.md](TEST_RESULTS.md) and the candidate comparison is in [PHASE2_MODEL_SELECTION.md](PHASE2_MODEL_SELECTION.md). Assets were downloaded from Comfy-Org's Wan 2.2 TI2V-5B workflow repository; the package hashes above are the local verification record.

### Phase 2A process-local memory settings

The package pins and ComfyUI checkout remain unchanged. `scripts/launch_phase2_comfy.ps1` can pass `--disable-pinned-memory` to one ComfyUI server process. Two ordinary Wan VAE runs and one explicit tiled run then saved valid, fully decoded MP4s; the standard repeat produced pixel-identical frames. The initial `SaveVideo` API shape issue was corrected in the project workflows. Measurements and remaining limits are in [PHASE2A_MEMORY_OPTIMIZATION.md](PHASE2A_MEMORY_OPTIMIZATION.md).

The launcher also supports `--lowvram` for historical parity with the prior WSL launch. On the pinned ComfyUI source, `comfy/cli_args.py` explicitly says this option does nothing if DynamicVRAM is enabled; test logs confirm DynamicVRAM was enabled. Do not interpret it as an active memory optimization in this configuration. The historical 256/64 spatial and 16/4 temporal VAE tiles were tested natively; at the short test size they completed faster and with lower shared-memory use than standard decode.
