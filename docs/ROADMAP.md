# Roadmap

## Phase 1 — Rendering environment

1. **Complete:** inventory and isolated project runtime captured; system Python, graphics driver, original checkpoint, Ariadne, and the renderer checkout left unchanged.
2. **Complete in ordinary Windows execution:** ComfyUI binds only to localhost; `/system_stats` responds. The embedded-docs path failure is limited to Codex sandbox execution, as strict path resolution and CPU-only server startup pass outside that boundary.
3. **Complete in ordinary Windows execution:** the RX 7800 XT enumerates and repeated allocation, transfer, kernel, synchronization, and copy-back tests succeed. The exact sandbox failure is `hipMalloc` during first tensor allocation, not a demonstrated kernel-launch failure. No further ROCm package cycling is planned.
4. **Complete:** existing SDXL checkpoint produced a fixed-seed image through an explicit `VAEDecode` node; the saved 512x512 PNG was inspected.
5. **Historical paths recovered:** Ariadne's Windows ComfyUI integration and the separate WSL2 Wan 2.2 renderer are documented in [PRIOR_WORKING_ENVIRONMENTS.md](PRIOR_WORKING_ENVIRONMENTS.md). The old renderer checkout has uncommitted Hunyuan changes and current WSL startup reports `Wsl/0x80070422`; neither was altered or started.

Phase 1 is accepted for its local SDXL baseline. Phase 2A's 384x384 native Wan 2.2 TI2V-5B Euler baseline is accepted: two fresh-process standard H.264 outputs were fully decoded and pixel-identical across all 17 frames; an explicit tiled VAE run also saved a playable output. Pinned memory was disabled per process. Tiling (256/64 spatial, 16/4 temporal) reduced the VAE stage from 132.3 s to 103.1 s and lowered minimum available RAM from 11.41 GiB to 12.08 GiB, with similar dedicated WDDM allocation. Higher resolutions and fresh-process latent decode remain untested. No frontend or orchestration work has started. See [PHASE2A_MEMORY_OPTIMIZATION.md](PHASE2A_MEMORY_OPTIMIZATION.md) and [TEST_RESULTS.md](TEST_RESULTS.md).

## Later phases — proposed, not started

- Assess full-song audio analysis/storyboarding references and choose a reproducible project format.
- Prototype a single short shot using an existing image/video model, with identity and shot-level regeneration checks.
- Evaluate AMD-compatible singing performance/lip-sync post-processing separately from video generation.
- Design resumable batch rendering and final audio/video assembly only after the rendering baseline is accepted.
