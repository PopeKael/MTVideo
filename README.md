# MT Video

MT Video is the canonical development project for the Slop Core music-video production pipeline. The repository is [PopeKael/MTVideo](https://github.com/PopeKael/MTVideo). It is an ongoing engineering project with a validated local rendering foundation. Full-song production is under development.

Production components are designed to run independently through scripts and a common project manifest. Ariadne is an optional orchestration layer for scheduling, resource management and recovery. The manifest and production stages remain to be implemented.

## Phase 1 status

The Phase 1A Windows baseline passes in an ordinary Windows process: repeated RX 7800 XT tensor work, localhost ComfyUI and `/system_stats`, and fixed-seed SDXL generation with VAE decoding and image inspection. The earlier HIP allocation crash and embedded-docs permission denial reproduce inside the Codex sandbox only. See [docs/TEST_RESULTS.md](docs/TEST_RESULTS.md), [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md), and the comparison with prior working setups in [docs/PRIOR_WORKING_ENVIRONMENTS.md](docs/PRIOR_WORKING_ENVIRONMENTS.md).

## Phase 2 status

Wan 2.2 TI2V-5B has an accepted short native Windows baseline: two fresh-process standard runs produced pixel-identical 384x384, 17-frame H.264 outputs, and an explicit tiled VAE run also completed. The tiled decode was faster and used less host/shared GPU memory in the measured comparison. Higher generative resolutions are not yet validated. A separate CPU scaling benchmark compared 720p to 1080p delivery. See [memory report](docs/PHASE2A_MEMORY_OPTIMIZATION.md), [scaling benchmark](docs/PHASE02A_SCALING_BENCHMARK.md), and [test evidence](docs/TEST_RESULTS.md).

## Starting ComfyUI

Run `scripts\launch.ps1` from an ordinary interactive Windows PowerShell session to start ComfyUI on `127.0.0.1:8188`. The Codex sandbox denies strict resolution of the embedded-docs directory and crashes at HIP allocation, while the same project runtime works outside that boundary. Use `scripts\diagnostics.ps1` to record versions and package consistency. Add `-RunGpuSmoke` only when intentionally checking GPU tensor execution; a successful device enumeration alone is not a pass.

Model weights and private source media stay outside Git. Existing weights can be made available through a local `extra_model_paths.yaml` without copying their original files.

## Project documents

- [Architecture and reference projects](docs/ARCHITECTURE.md)
- [Continuation checkpoint](docs/CONTINUATION.md)
- [Engineering history](docs/ENGINEERING_HISTORY.md)
- [Pinned reference source snapshots](references/README.md)
- [Verified environment](docs/ENVIRONMENT.md)
- [Acceptance results and blockers](docs/TEST_RESULTS.md)
- [Prior working environments](docs/PRIOR_WORKING_ENVIRONMENTS.md)
- [Roadmap](docs/ROADMAP.md)
- [Project constraints](AGENTS.md)
