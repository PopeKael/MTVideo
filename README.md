# MT Video

MT Video is the public, actively developed engineering project for the Slop Core music-video production pipeline. It explores how a complete song, lyrics, references and creative direction can become a coherent, editable music video on local hardware.

The project has a validated local ComfyUI rendering foundation. Full-song production, creative review and resumable shot assembly remain in development.

## Standalone production and Ariadne

MT Video owns production logic, creative state and the planned common project manifest. Components are designed to run independently through scripts, with interchangeable inference adapters.

[Ariadne](https://github.com/PopeKael/Ariadne) is an optional orchestration layer for queues, scheduling, model and resource management, monitoring, handovers and recovery. The manifest and end-to-end orchestration integration are still planned.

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

## Help and community

Please [open an Issue](https://github.com/PopeKael/MTVideo/issues) for a reproducible bug or practical improvement idea. Include the component, environment and observed behaviour. Keep private source media, credentials and network details out of reports.

Part of [Garage Alchemy](https://garage.dia.net.au/): useful tools, practical experiments, and the lessons learned while building them.

**Support is optional:** [Buy Me a Coffee](https://buymeacoffee.com/warrengerdes) · [Join the Tribe on Patreon](https://www.patreon.com/c/chanyawazza). Support is never required to follow the project or contribute.
