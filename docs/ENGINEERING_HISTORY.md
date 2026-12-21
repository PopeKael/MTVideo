# Engineering history

Public engineering summary, 21 December 2026. Dated reports retain the detailed evidence. Dates refer to recorded events where known; transcript capture dates can differ. This summary does not certify complete historical coverage.

## August–September 2026

The original renderer used Ubuntu 24.04 on WSL2, ROCm/HIP 7.2 and PyTorch 2.9.1. Wan 2.2 TI2V-5B delivered a 640×384, 17-frame pilot using tiled VAE after normal decode exhausted VRAM. Later records describe 1280×704, 73-frame output. HunyuanVideo Q5 smoke tests ran at short duration, but longer clips were not validated. Wan was restored and live progress added.

The browser interface introduced on-demand start/stop and resource reporting. A later short CPU VAE fallback completed, then exhausted WSL RAM at larger sizes. GPU/tiled decode and the known-good low-memory launch recovered a reported larger run. Port conflicts and cached models exposed the need to distinguish UI availability, backend readiness and residency. Exact event dates and some original logs remain unverified.

See [legacy renderer](LEGACY_RENDERER_README.md) and [prior environments](PRIOR_WORKING_ENVIRONMENTS.md). WSL is a historical route; its later availability was not established.

## October–November 2026

The resource-management design moved toward a common Host authority for admission, ownership, unloading and cleanup. Ariadne has its own implementation and evidence; MT Video has yet to integrate it.

Native Windows testing isolated a Codex sandbox HIP allocation crash and embedded-docs permission denial. The same project runtime passed repeated GPU operations and SDXL decode in ordinary Windows execution. Earlier package combinations were superseded without modifying system Python or drivers.

Wan UniPC failed at its internal solve while a small standalone solve passed. Euler reached VAE but early attempts exhausted host headroom. Process-local pinned-memory changes and corrected SaveVideo inputs preceded two successful standard runs and a tiled run. Pinned memory alone was not established as the cause. The low-VRAM flag had no effect with DynamicVRAM enabled. Fresh-process latent decode remains untested.

See [environment](ENVIRONMENT.md), [test results](TEST_RESULTS.md) and [memory comparison](PHASE2A_MEMORY_OPTIMIZATION.md).

## December 2026

Discovery identified reusable approaches to song planning, approvals, shot retries and assembly. Candidate projects remain references; license, platform and memory constraints matter before adoption. The source inventory did not establish final creative approval of assets.

Repository consolidation preserved the renderer lineage and kept source media, runtime and weights outside Git. A CPU FFmpeg benchmark compared bicubic and Lanczos 720p-to-1080p scaling on one clip. Both preserved 4,272 frames and copied audio; bicubic was slightly smaller at similar elapsed time. This validates scaling for that sample only.

Ariadne separately recorded native media generation, resource release and subsequent interface refinements. Its acceptance does not establish MT Video integration. Overnight preview review and promotion remain a design goal.

See [discovery](PHASE00_DISCOVERY.md), [consolidation](PHASE01B_CONSOLIDATION.md), [synchronization](PHASE01C_SYNCHRONISATION.md) and [scaling benchmark](PHASE02A_SCALING_BENCHMARK.md).

## Evidence and limits

Historical reports may describe the state at the time of an attempt. Later test results supersede earlier failure conclusions only for the tested configuration. Raw logs, private transcripts, source media and model files remain outside this repository. Additional historical reconciliation is outstanding. The [continuation checkpoint](CONTINUATION.md) records the current scope.
