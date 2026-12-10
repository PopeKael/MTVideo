# Phase 2A — Wan VAE memory optimisation

Date: 2026-11-27 (Asia/Bangkok). Result: the 384x384, 17-frame Phase 2A acceptance baseline passes. No higher resolution has been tested.

## Reproducible baseline results

- The run used the pinned project ROCm 10.2 / PyTorch 2.15.0 environment, ComfyUI 0.46.0, Wan 2.2 TI2V-5B fp16, UMT5 FP8, Wan 2.2 VAE, Euler, seed `20261127`, 384x384, 17 frames and 8 steps. No package or model was added or changed.
- `/system_stats` identified `cuda:0 AMD Radeon RX 7800 XT : native`, and the ComfyUI log explicitly set the Wan VAE load device to `cuda:0`; CPU VAE mode was not enabled. The test therefore exercised the selected GPU path.
- ComfyUI was launched with process-local `--disable-pinned-memory` and `--lowvram`. The startup log no longer reports the earlier 13,057 MB pinned-memory pool, and confirms DynamicVRAM was active.
- Runtime logs show async weight offloading with two streams; the Wan VAE was configured for `cuda:0` load with CPU offload, and the text encoder was configured with CPU offload (current device CPU at load). This confirms ComfyUI's dynamic model manager was handling device residency. The trace does not prove the exact instant the full denoiser/text-encoder weights left VRAM, and no manual unload node or fresh-process latent decode was tested.
- A first instrumented control completed all denoising, ordinary `VAEDecode` in about 135 seconds, and `CreateVideo`, then hit a `SaveVideo` graph/API error. The live node schema requires flattened inputs (`"format": "mp4", "codec": "h264"`); the graph has been corrected. This run still provides evidence that decode completed, but it did not produce a file.
- Two fresh ComfyUI processes then ran the corrected standard graph with identical seed `20261127`, Euler, 8 steps, 384x384 and 17 frames. Total times were 202.85 s and 199.12 s. PyAV opened both H.264 MP4s and decoded all frames at 24 FPS. All 17 decoded RGB frames were pixel-identical between runs. The first frame was visually inspected and retained at `output/phase2/phase2a/unpinned_savefix_first_frame.png`.
- An independently measured tiled run used spatial tile 256 / overlap 64 and temporal tile 16 / overlap 4. It finished in 178.33 s; `VAEDecodeTiled` took 103.1 s versus 132.3 s in the standard repeat. Its H.264 MP4 also decoded as 17 frames at 384x384/24 FPS. The first frame was visually inspected. Against standard decode, tiled RGB frames were not pixel-identical (mean absolute pixel difference averaged 3.86/255; worst-frame mean 13.44/255; maximum individual-channel difference 139/255), so tiling is repeatable in format but is a distinct decode result.
- Standard repeat memory: preflight 17.17 GiB available, minimum 11.41 GiB; peak sampled WDDM process allocation 13.61 GiB dedicated / 4.43 GiB shared; peak process private 6.55 GiB and working set 2.71 GiB; system commit used 50.31 GiB of 63.5 GiB; pagefile usage 7%.
- Tiled memory: preflight 16.99 GiB available, minimum 12.08 GiB; peak sampled WDDM process allocation 13.61 GiB dedicated / 3.66 GiB shared; peak process private 2.77 GiB and working set 2.94 GiB; system commit used 50.05 GiB of 63.5 GiB; pagefile usage 7%. During the VAE stage, available RAM was 0.67 GiB higher and shared WDDM allocation 0.77 GiB lower than the standard repeat. Dedicated allocation was unchanged. These are sampled process/system counters, not ComfyUI allocator-only peaks.
- CPU samples during the decoder averaged 107% of one logical processor for standard and 109% for tiled (aggregate CPU may exceed 100% when multiple cores participate). This, plus node events advancing from VAE to save, distinguishes slow active decoding from a stall. GPU-engine telemetry exceeded 100 and is not treated as a valid utilization percentage. `PagesInputPersec` showed large transient peaks, but pagefile usage stayed at 7%, `PagesOutputPersec` stayed at zero, and available RAM never approached the 2 GiB emergency stop; the counters do not establish pagefile thrashing.
- Stopping each owned ComfyUI process closed port 8188 and returned system RAM/commit near the between-run level. After the tiled run, the project server PID was gone, localhost:8188 had no listener, Windows reported 17.64 GiB available, 31.73 GiB commit used of 63.5 GiB, and pagefile usage 7%.

The corrected outputs are `output/phase2/phase2a/unpinned_savefix_wan22_384x384_f17_s8_seed20261127_00001_.mp4`, `output/phase2/phase2a/unpinned_repeat_wan22_384x384_f17_s8_seed20261127_00001_.mp4`, and `output/phase2/phase2a/unpinned_tiled256_t16_wan22_384x384_f17_s8_seed20261127_00001_.mp4`.

## Memory strategy and interpretation

The earlier Euler attempts used default pinned-memory behavior and did not finish within their host-memory headroom. This run disabled pinned memory and completed standard decoding with more headroom, but began at 18.42 GiB rather than the earlier 12.89 GiB. Disabling pinned memory is a promising lead, not a proven sole cause.

This checkout's `--lowvram` help text says the flag does nothing when DynamicVRAM is enabled; the run log confirms DynamicVRAM was active. No memory benefit is attributed to `--lowvram`.

The historical WSL Wan pilot used spatial tile 256 / overlap 64 and temporal tile 16 / overlap 4. Those values completed the independent native tiled workflow. Compared with the standard repeat, the tiled VAE stage was about 22% faster, minimum available host RAM improved by 0.67 GiB, and peak shared WDDM allocation fell by 0.77 GiB. Dedicated WDDM allocation was unchanged. The `SaveLatent` and fresh-process VAE decode graphs are present but remain untested. The model inventory found no compatible quantized Wan weight; historical Hunyuan Q5 weights are not Wan weights.

No ComfyUI patch was applied. The `SaveVideo` payload correction follows the [official ComfyUI node schema](https://github.com/Comfy-Org/docs/blob/main/built-in-nodes/SaveVideo.mdx). Upstream [PR #17270](https://github.com/Comfy-Org/ComfyUI/pull/17270) remains separate from the pinned baseline; [issue #15220](https://github.com/Comfy-Org/ComfyUI/issues/15220) discusses tiled decode memory accounting. [Issue #16062](https://github.com/Comfy-Org/ComfyUI/issues/16062) reports an analogous Windows VAE stall and pinned-memory concern, but does not prove the same cause on this RX 7800 XT.

## Remaining scope

The Phase 2A acceptance criteria are met for this short baseline: standard GPU generation, successful VAE decoding, playable/fully decoded H.264 MP4, an exact fresh-process repeat, measured memory, and release of the project server's resources. The successful tiled comparison also supports lower host/shared-memory use and faster decoding at this test size while dedicated WDDM allocation stayed similar. Higher resolutions are outside this result.

The `SaveLatent` / fresh-process decode graph remains untested. It may be useful if model residency becomes a constraint at larger resolutions; it is not needed to establish this baseline because each test process was cleanly stopped and memory/commit returned near the between-run level. No process-local MIOpen or `--cache-none` experiment was run because there was no remaining stall to isolate. No quantized Wan weights were present and none were downloaded. These paths remain future diagnostics, not prerequisites for the accepted 384x384 baseline.

## Retained evidence

- `logs/phase2a-unpinned-standard/unpinned_standard_result.json`
- `logs/phase2a-unpinned-standard/unpinned_standard_events.jsonl`
- `logs/phase2a-unpinned-standard/unpinned_standard_history.json`
- `logs/phase2a-unpinned-standard/unpinned_standard_memory.csv`
- `logs/phase2a-unpinned-standard/comfyui.stderr.log`
- `workflows/phase2_wan22_ti2v5b_i2v_api.json` (standard decode)
- `workflows/phase2a_wan22_ti2v5b_tiled_api.json` (explicit tiled decode)
- `workflows/phase2a_wan22_ti2v5b_save_latent_api.json` and `workflows/phase2a_wan22_decode_latent_api.json` (not tested)
- `logs/phase2a-video-validation.json` (H.264 metadata, file hashes, per-frame hashes, repeat and tiled comparison)

