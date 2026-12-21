# Continuation checkpoint

**21 December 2026 · Engineering documentation checkpoint**

## Validated configuration

The recorded native Windows baseline uses Windows 11 25H2, RX 7800 XT (16 GiB, gfx1101), approximately 32 GiB RAM, Python 3.12.0, PyTorch 2.15.0+rocm10.2.0 and ComfyUI 0.46.0 at `7c78b5641ab2d6cb7f7766a183a8a43a59de0a8b`. It passed in ordinary Windows execution. This checkpoint documents prior tests; no new GPU run was performed.

SDXL 512×512 passed GPU sampling and inspected VAE decode. Wan 2.2 TI2V-5B passed at 384×384, 17 frames, 24 fps, eight Euler steps, seed 20261127. Two fresh-process standard decodes matched across all frames. Process-local disabled pinned memory and explicit tiling were tested. Tiling reduced the measured VAE stage from 132.3 to 103.1 seconds and shared allocation from 4.43 to 3.66 GiB. This is a short-clip baseline, with no validated full-song or higher-resolution generation.

## Completed milestones

- Isolated runtime, GPU and image acceptance, native short video and tiled decode acceptance.
- Consolidated repository history and a separate CPU 720p-to-1080p scaling comparison.
- Historical WSL, sampler and memory investigations retained in dated reports.

## Architectural decisions

MT Video owns creative state and independently runnable production scripts using a common manifest. ComfyUI/Wan is the current inference baseline. Ariadne may orchestrate jobs and manage shared resources through its Host, but is optional. Keep adapters, production logic and orchestration separate. Neither the manifest nor end-to-end Host integration is complete.

## Outstanding work

Define the manifest and shot contract, implement a resumable adapter, validate target shot geometry and duration, add audio/lyric alignment and reference management, evaluate identity and singing sync, and assemble approved shots against the original soundtrack. Test cancellation, release and recovery before unattended use. A second adapter is needed to demonstrate substitution.

## Recommended next step

Implement a versioned manifest schema and a script that validates a single shot request and emits a dry-run plan. Include asset references, seed, workflow/model versions, expected output, attempt state and approval. Test valid and invalid manifests without starting a renderer. Keep private assets outside Git.

See [architecture](ARCHITECTURE.md), [roadmap](ROADMAP.md), [test evidence](TEST_RESULTS.md) and [engineering history](ENGINEERING_HISTORY.md).
