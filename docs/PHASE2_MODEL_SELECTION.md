# Phase 2 native Windows video model selection

Historical selection and initial attempt record. The initial failure was superseded for the short baseline by [Phase 2A acceptance](PHASE2A_MEMORY_OPTIMIZATION.md). See [continuation](CONTINUATION.md) for current limits.

Inventory date: 2026-11-27. This is a model and workflow selection record for the first native Windows AMD I2V test. It does not add a frontend or orchestration framework.

## Existing storage inventory

| Component | Existing path | Bytes | Phase 2 use |
|---|---|---:|---|
| Wan text encoder, FP8 | `D:\AI\Models\ComfyUI\text_encoders\umt5_xxl_fp8_e4m3fn_scaled.safetensors` | 6,735,906,897 | Reuse read-only; exact official TI2V-5B dependency |
| Wan 2.1 VAE | `D:\AI\Models\ComfyUI\vae\wan_2.1_vae.safetensors` | 253,815,318 | Not substituted for the official Wan 2.2 VAE |
| Wan 2.2 I2V LoRAs | `D:\AI\Models\ComfyUI\loras\...` | — | Existing LoRAs are labelled for the separate 14B I2V model; not used with TI2V-5B |
| SDXL base | `D:\AI\Models\ComfyUI\checkpoints\sd_xl_base_1.0.safetensors` | 6,938,078,334 | Preserve; Phase 1 regression reference |
| Wan/H3/LTX diffusion weights | Shared `diffusion_models`, `unet`, and project model directories | — | No Wan 2.2 TI2V-5B, H3, or LTX-2.3 checkpoint found |

The existing Windows ComfyUI extra model paths exposed the D: checkpoint, VAE, and LoRA directories, but not the existing text encoder. D: had 461.6 GB free and F: 170.9 GB free at inventory. The test uses an ignored, project-local model directory for new weights and a separate ignored path map that points to the shared UMT5 file without copying or changing it.

## Candidate comparison

| Candidate | Workflow and capabilities | Fit to this workstation | Decision |
|---|---|---|---|
| **Wan 2.2 TI2V-5B** | Core ComfyUI workflow; one model supports text/video and first-image-to-video. Requires the 5B diffusion file, Wan 2.2 VAE, and UMT5 FP8 encoder. 24 FPS video; VAE decode is explicit. No native audio generation or lip sync. First-frame conditioning is useful for a shot, but is not multi-reference identity control. | ComfyUI documentation says native offloading can fit the 5B graph below 16 GB VRAM. This same workstation has prior successful WSL2 Wan 2.2 5B results; native Windows AMD still needs direct validation. | **Selected.** Closest match to the prior working model, available built-in nodes, and existing UMT5 encoder. Only the missing 5B checkpoint and matching Wan 2.2 VAE are required. |
| MiniMax H3 | Strongest advertised audio/identity feature set: image/video/audio references, native stereo audio, reference-to-video and image-to-video. Current ComfyUI H3 workflows are API workflows executed on MiniMax servers and billed by generated seconds. Local open-weight use requires a separate commercial license through Comfy. | Does not satisfy this local native Windows AMD objective; no local H3 weights are installed. No model-specific native Windows ROCm path was established. | Defer. Reconsider for later audio/reference experiments only after license, local runtime, and cost are deliberately resolved. |
| LTX-2.3 distilled / quantized | Built-in ComfyUI workflows include image-to-video, audio-driven/lip-synced video, and identity LoRA routes. The official FP8 distilled checkpoint is about 27.5 GB; the accompanying Gemma 3 FP4 encoder is about 8.8 GB, before optional adapters/upscalers. | The upstream ComfyUI-LTXVideo repository lists a CUDA-compatible GPU with 32 GB+ VRAM and 100 GB+ free space. This card has 16 GB VRAM; no LTX files are installed. A 22B model plus encoder and decode stages is a poor first validation target here. | Defer. Potentially revisit a carefully selected low-memory LTX workflow after a successful baseline and hardware-specific support review. |

Official workflow details: [ComfyUI Wan 2.2 tutorial](https://docs.comfy.org/tutorials/video/wan/wan2_2), [ComfyUI MiniMax H3 workflows and API behaviour](https://docs.comfy.org/tutorials/partner-nodes/minimax/minimax-h3), [ComfyUI LTX-2.3 workflows](https://docs.comfy.org/tutorials/video/ltx/ltx-2-3), [Lightricks ComfyUI-LTXVideo prerequisites](https://github.com/Lightricks/ComfyUI-LTXVideo).

## Integration fit

- Geekatplay ComfyUI Music-to-Video is the closest later architecture fit: its modular song/timeline, storyboard/reference, and resumable segment workflow can consume ComfyUI-generated shot MP4s. Its framework and optional analysis dependencies are not needed to validate this first shot, so none are installed now.
- VocaVid offers per-shot state and review but is AGPL-3.0. ComfyUI-OneShotMV is LTX-heavy and documents a much larger GPU/model target. MuseTalk and LatentSync remain separate lip-sync/post-processing evaluations with CUDA-pinned installation paths; neither is installed for this test.
- This first test uses a single fixed reference image and a short motion prompt. Later shot identity, song analysis, audio synchronization, and singing lip sync remain separate acceptance tasks.

## Initial test design

- Input: the visually checked Phase 1 SDXL teapot PNG, copied into ComfyUI's ignored input directory; original remains unchanged.
- Baseline: Wan 2.2 TI2V-5B, 384x384, 17 frames, 24 FPS, 8 steps, fixed seed `20261127`, explicit GPU diffusion, Wan VAE decode, and H.264 MP4 save.
- Repeat the same seed/settings after unloading model memory. If successful, raise output size through 640x384, 960x544, then 1280x704 while keeping the clip short. Record each run's duration, frame count, steps, process VRAM peak, and system/process RAM peak.
- Verify every saved MP4 by decoding all frames with the already installed PyAV package. Confirm GPU memory returns to the idle range after unload/stop.

## Attempt outcome (2026-11-27)

The first fixed-seed graph reached GPU sampling but UniPC failed in its internal `torch.linalg.solve(R, b)` call with `hipErrorInvalidImage`. A standalone small solve passes in the same environment. Two attempts with Euler completed all eight denoising steps and entered the Wan VAE stage, but no decoded frames or MP4 were produced before available system RAM dropped below 1 GiB. The servers were stopped safely. This is an incomplete baseline, not a model comparison result; see [TEST_RESULTS.md](TEST_RESULTS.md).

Continue with the selected Wan model only when at least 16 GiB physical RAM is available before launch, so the run retains several GiB of system headroom. Do not move to H3 or LTX just to route around this resource limit: H3's documented ComfyUI route is remote/API-based, while LTX's published local GPU target exceeds this card's 16 GiB VRAM. No version cycling or additional model downloads are justified by the evidence so far.

