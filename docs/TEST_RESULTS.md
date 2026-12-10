# Phase 1A infrastructure and baseline results

Test date: 2026-11-27 (Asia/Bangkok). The checks below distinguish ordinary Windows execution from execution inside the Codex sandbox. Historical environments are documented separately in [PRIOR_WORKING_ENVIRONMENTS.md](PRIOR_WORKING_ENVIRONMENTS.md).

## Confirmed result

**The project-local Windows GPU runtime and SDXL baseline pass when executed as an ordinary Windows process.** The earlier sandbox failures do not reproduce outside the Codex sandbox. No extra ROCm/PyTorch package set was installed during this remediation.

| Acceptance check | Result | Evidence |
|---|---|---|
| Repeated GPU tensor computation | PASS | Enumeration, allocation, host-to-device, kernel, sync, and device-to-host stages pass; 20 repeated computations pass in separate ordinary Windows execution. |
| ComfyUI localhost startup | PASS | GPU server started on `127.0.0.1:8188`; separate temporary CPU-only startup bound on `127.0.0.1:8189`. Both were stopped after their checks. |
| `/system_stats` | PASS | GPU ComfyUI returned system statistics while active; CPU-only isolation server returned HTTP 200. CPU result is only permission/startup evidence. |
| Existing SDXL checkpoint and VAE decode | PASS | Fixed-seed 512x512 graph completed 6 sampling steps, ran explicit `VAEDecode`, saved a valid PNG, and the result was visually inspected. |

Generated image: `output/phase1a_sdxl_seed_20261127_00001_.png` (512x512, 289,265 bytes). Checkpoint: `D:\AI\Models\ComfyUI\checkpoints\sd_xl_base_1.0.safetensors`, used read-only. Workflow: `workflows/phase1a_sdxl_512_api.json`; seed 20261127, Euler / normal, 6 steps. The server log records SDXL, then `AutoencoderKL` loaded on `cuda:0` with bfloat16, and `Prompt executed in 70.02 seconds`. The PNG is the saved output of the graph's `VAEDecode` node, not a CPU fallback.

No peak VRAM or peak host-RAM measurement was captured. The recorded post-run free VRAM value is not a peak measurement.

## Blocker A — AMD HIP crash isolated to Codex sandbox

### Exact failure

- Hardware: RX 7800 XT (`gfx1101`); Windows 11 25H2, build 26200; AMD driver 32.0.32029.2010 / Adrenalin 26.11.2.
- Environment: `runtime/py312-rocm102`, Python 3.12, `torch==2.15.0+rocm10.2.0`.
- In the Codex sandbox, device enumeration succeeds, then the first GPU allocation (`torch.empty(..., device='cuda')`) crashes Python with `0xC0000005` during `hipMalloc`, at project DLL offset `+0x460090`. The Python crash report is `logs/hip-sandbox-allocate.err.log`.
- The isolated probe's later stages cannot reach their operation because they require allocation first. This does not identify kernel launch, synchronization, or transfer as the failing operation.
- In an ordinary Windows process using the same environment, enumeration, GPU allocation, H2D copy, torch kernel execution, synchronization, D2H copy, and 20 repeated computations all succeed. The script is `scripts/hip_probe.py`; logs are under `logs/hip-*.out.log` and `logs/hip-repeat.out.log`.
- Windows Event Viewer had no matching application event for the sandbox crash in the queried interval. The captured Python exception report is the available fault evidence.

### DLL and device findings

- Multiple `amdhip64_7.dll` copies exist, including project package, Python 3.13 package, older ROCm 7.2.1 package, System32, and driver-store copies. The project and System32 copies both report file version 10.0.3686.0 but have different hashes.
- The failing project's loaded modules point to its own `_rocm_sdk_core\bin\amdhip64_7.dll` and matching packaged libraries. System32's copy is not loaded by that process. No HIP/ROCm/HSA/CUDA environment variables or HIP SDK bin entry in PATH were found.
- PnP reports one present display GPU. The i9-11900KF has no integrated graphics, so device ambiguity is not supported by the inventory.
- No evidence confirms a match to [ROCm issue 10178](https://github.com/ROCm/rocm-libraries/issues/10178), [TheRock issue 7727](https://github.com/ROCm/TheRock/issues/7727), or [TheRock issue 6942](https://github.com/ROCm/TheRock/issues/6942). They remain diagnostic references only.

### Compatibility status

The live hardware/OS/driver and PyTorch 2.15 / ROCm 10.2 stack match AMD's current compatibility matrix for Windows 11 25H2, Adrenalin 26.11.2, `gfx1101`, and RX 7800 XT. The same package set succeeds outside the sandbox. AMD's Windows ROCm 7.2.1 documentation does not name RX 7800 XT in its hardware list; that tested combination should not be described as an officially supported pairing. See [ENVIRONMENT.md](ENVIRONMENT.md) for source links and the untouched pre-existing system-Python ROCm packages.

**Conclusion:** the exact failing operation in this context is HIP device allocation inside the Codex sandbox. The ordinary Windows runtime passes repeatedly. The evidence does not justify another ROCm installation or establish an unresolved AMD upstream defect. Continue GPU work only in the ordinary Windows/ComfyUI context, coordinating GPU use with Ariadne and the existing renderer.

## Blocker B — embedded docs path denial isolated to Codex sandbox

- Failing strict path resolution: `F:\MTVideo\runtime\py312-rocm102\Lib\site-packages\comfyui_embedded_docs\docs`.
- In the Codex sandbox, Python's `Path.resolve(strict=True)` raises `PermissionError: [WinError 5] Access is denied` while ComfyUI registers its embedded docs route. The stack fails before the HTTP listener is established.
- The same strict resolution succeeds in an ordinary interactive Windows process. A temporary CPU-only ComfyUI startup bound to `127.0.0.1:8189`; `/` and `/system_stats` each returned HTTP 200. The GPU ComfyUI separately bound to `127.0.0.1:8188` and returned `/system_stats` while serving the SDXL job.
- The directory is listable; the installed `comfyui-embedded-docs==0.5.17` distribution reports 16,146 package documentation files. The path and ancestors have ordinary inherited NTFS ACLs, no explicit deny was found, and the inspected path components are not reparse points.
- No ACL, package, System32 file, security feature, or global setting was changed. The result is specific to the Codex execution boundary with the available evidence; no precise internal sandbox rule is exposed by Windows.

## Prior environment evidence and remaining limits

- Ariadne source currently defaults to its own Windows ComfyUI installation and model directory. Its `test_image_generation.py` tests include mocked ComfyUI operations; they do not alone prove live GPU generation. Vault records independently document successful historical SDXL generation, while exact old package lock and override values remain unavailable.
- The existing local renderer's notes document a previously working Ubuntu 24.04 / WSL2, ROCm 7.2 / PyTorch 2.9.1, Wan 2.2 TI2V-5B path. The source checkout now contains later uncommitted Hunyuan changes and was left untouched.
- Current read-only WSL inventory commands fail with `Wsl/0x80070422` (“service cannot be started”). No current listener was observed on ports 8188, 8765, 8766, or 8189 at the inspection snapshot. The historical renderer is not claimed to be running now.
- The project did not download another model, switch runtimes, change global PATH, change permissions, or modify drivers. It did not start video generation.

## Evidence files

- `scripts/hip_probe.py`
- `logs/hip-sandbox-allocate.err.log`
- `logs/hip-repeat.out.log`
- `logs/comfyui-gpu-phase1a-error.log`
- `logs/cpu-startup-outside-sandbox.log`
- `workflows/phase1a_sdxl_512_api.json`
- `output/phase1a_sdxl_seed_20261127_00001_.png`

# Phase 2 — native Windows video baseline attempt

Test date: 2026-11-27 (Asia/Bangkok). The preserved Phase 1 ROCm/PyTorch environment was used without reinstalling or changing package pins. The selected model and asset inventory are recorded in [PHASE2_MODEL_SELECTION.md](PHASE2_MODEL_SELECTION.md).

## Confirmed findings

- The project ComfyUI server started on `127.0.0.1:8188`; `/system_stats` identified `cuda:0 AMD Radeon RX 7800 XT : native` and 15.98 GiB total VRAM. Core node schemas for Wan TI2V, sampling, VAE decode, and MP4 save were available. The server was stopped after the partial run, and the port is now closed.
- The main Wan 2.2 TI2V-5B and matching Wan 2.2 VAE files are present at their expected byte sizes and have recorded SHA-256 values in [ENVIRONMENT.md](ENVIRONMENT.md). The existing UMT5 FP8 encoder was referenced read-only. No model package, runtime, driver, global PATH, or system permission was changed.
- An independent staged probe in the pinned environment passed RX 7800 XT enumeration, allocation, host-to-device transfer, elementwise GPU kernel, synchronization, device-to-host transfer, and a small `torch.linalg.solve` call. This is evidence for those operations only, not for every model/sampler kernel.
- A 384x384, 17-frame, 24 FPS, 8-step, seed `20261127` Wan graph reached the sampler on the GPU with UniPC, then failed after 57.02 seconds at `torch.linalg.solve(R, b)` inside ComfyUI's UniPC implementation. The exact exception was `torch.AcceleratorError: CUDA error: device kernel image is invalid` (`hipErrorInvalidImage`). It did not reach VAE decoding or video saving.
- Two attempts with the same Euler graph completed all eight denoising steps and entered the Wan VAE stage. This confirms that Euler avoids the initial UniPC error for this graph. Neither attempt produced a completed VAE decode or MP4: the ComfyUI process remained busy, no output file appeared, and physical memory fell to critical levels. In the second attempt, available RAM fell from 12.89 GiB to 0.80 GiB; the last sample was at 206.3 seconds. At that sample the process had about 8.95 GiB working set and 12.9 GiB private bytes. The server was stopped to restore host memory.
- The corrected monitor uses Windows `GlobalMemoryStatusEx`, samples Windows GPU-process memory counters without polling ComfyUI during inference, and checks for at least 16 GiB available RAM before submitting. That safety threshold reflects the observed host memory growth; it is not a model vendor minimum. First-run WMI memory sampling failed under pressure, and the first attempt's peak VRAM was not measured reliably.

## Unresolved and not accepted

- **At the time of the initial Phase 2 attempt, no successful video baseline existed.** The Phase 2A results below supersede that status for the 384x384 short baseline; higher resolutions remain untested. CPU fallback is not counted as GPU success.
- **UniPC issue is sampler-path-specific in current evidence.** The tiny standalone GPU `torch.linalg.solve` passed, while the UniPC call failed on its internal solve. Tensor shape/dtype or a kernel path difference is a reasonable inference; a general PyTorch/AMD `linalg.solve` defect is not confirmed. Euler proceeds farther but is not yet a validated complete workaround.
- **Host memory is the immediate execution blocker.** In the measured retry, Windows reported 31.88 GiB total RAM, 12.89 GiB available before ComfyUI loaded the model, and 0.80 GiB minimum available during the VAE stage. The GPU-process counters recorded up to 13.15 GiB dedicated and 10.88 GiB shared usage for the ComfyUI process; these are sampled WDDM process counters, not a full-run VRAM peak guarantee. Other applications were left running and no single process was established as the cause of the available-memory limit. Do not stop Ariadne or other user applications to create headroom without coordination. The runner now requires 16 GiB available before a retry.
- No H3 or LTX weights were downloaded. No Geekatplay or other orchestration framework was installed. For later model ranking, H3 is the strongest audio/reference candidate if a billed remote API or its license is acceptable; it does not meet the local Windows AMD objective. LTX-2.3 is not the next local test on a 16 GiB card given its published 32 GiB CUDA requirement. The immediate recommended next step is to retry the selected Wan graph under adequate host-memory headroom, not install another ROCm build or model.

## Run settings and retained evidence

| Run | Resolution / frames | Sampler | Steps / seed | Observed result | Time / memory record |
|---|---|---|---|---|---|
| `baseline` | 384x384 / 17 requested | UniPC | 8 / 20261127 | Failed in UniPC `torch.linalg.solve`; no decode or file | 57.02 s until execution error; peak VRAM/RAM not measured |
| `baseline_euler` | 384x384 / 17 requested | Euler | 8 / 20261127 | Denoising complete; VAE stage did not finish before safe stop; no MP4 | Began with 10.5 GiB available; min ~0.72 GiB; monitor failed, so no reliable peak GPU/time |
| `baseline_euler_retry1` | 384x384 / 17 requested | Euler | 8 / 20261127 | Same denoising result; VAE stage still did not finish; no MP4 | 206.3 s monitored; RAM 12.89 GiB available at start, 0.80 GiB minimum; WDDM process peaks 13.15 GiB dedicated / 10.88 GiB shared |

The prompt history, error traceback, runtime startup log, memory snapshot and model hashes remain under ignored `logs/phase2/`, `runtime/`, and `models/` paths. Do not delete them before the next review. The run script and the API workflow remain tracked so the next controlled attempt can resume with the same seed and inputs.

## Phase 2A update — repeatable native Windows baseline accepted

The first instrumented run with `--disable-pinned-memory` completed ordinary Wan `VAEDecode` after about 135 seconds and advanced to `CreateVideo`. It then failed at `SaveVideo` because the graph encoded `format` as a nested object. The graph was corrected to the flattened ComfyUI API inputs `format: "mp4", codec: "h264"`.

`/system_stats` identified `cuda:0 AMD Radeon RX 7800 XT : native`, and runtime logs show the Wan VAE assigned to `cuda:0` (CPU VAE mode was not enabled). Two fresh processes then completed the corrected standard 384x384, 17-frame, 24 FPS, 8-step Euler graph with seed `20261127`; both H.264 videos decoded all 17 frames and every decoded RGB frame matched exactly. Total times were 202.85 s and 199.12 s. An explicit tiled run (spatial 256/64, temporal 16/4) also completed and decoded all 17 frames in 178.33 s; its VAE stage was 103.1 s vs 132.3 s for the standard repeat. The tile output differs slightly from standard decode (mean absolute pixel difference averaged 3.86/255) but its inspected first frame is visually consistent.

Standard-repeat peak sampled WDDM allocation was 13.61 GiB dedicated / 4.43 GiB shared, process private memory 6.55 GiB, working set 2.71 GiB, and minimum available host RAM 11.41 GiB. Tiled values were 13.61 / 3.66 GiB, 2.77 GiB private, 2.94 GiB working set, and 12.08 GiB minimum available. System commit peaked at 50.31 GiB standard and 50.05 GiB tiled of a 63.5 GiB limit; saved pagefile usage stayed at 7%. GPU-engine counters exceeded 100 and are not used as utilization values; `PagesInputPersec` peaked very high while output pages stayed zero, pagefile usage stayed stable, and RAM headroom remained above 11 GiB. VAE node events and sustained CPU samples demonstrate slow active decoding rather than a stall.

After stopping the tiled-test process, PID and port 8188 were gone; available RAM returned to 17.64 GiB, commit used 31.73 GiB, and pagefile usage remained 7%. Phase 2A acceptance is met for this short baseline. SaveLatent/fresh-process decode, MIOpen and cache-option tests were not needed after successful repeat and tiled outputs. No higher resolution, additional model, or new weights were tested. Full logs and output paths are in [PHASE2A_MEMORY_OPTIMIZATION.md](PHASE2A_MEMORY_OPTIMIZATION.md).

