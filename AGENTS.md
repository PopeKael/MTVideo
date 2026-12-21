# MT Video project instructions

- Canonical repository: https://github.com/PopeKael/MTVideo. The existing local checkout is `F:\MTVideo`; preserve its Git history and local assets.
- MT Video is the canonical development project for the Slop Core music-video production pipeline.
- Read `docs/CONTINUATION.md` for the current checkpoint and `docs/ROADMAP.md` for phase scope. Historical phase limits remain in their dated reports.
- Keep production scripts and the common project manifest independent of Ariadne. Separate creative state, optional orchestration and interchangeable inference adapters. Implement only the agreed phase.
- Preserve historical evidence and label superseded configurations. Never treat an installed model, responsive port or playable file alone as production acceptance.
- Keep ComfyUI bound to localhost unless the user explicitly changes that requirement.
- Do not modify system Python installations, existing AI environments, graphics drivers, unrelated projects, original audio, or original model files.
- Keep runtime dependencies isolated under this project. Record exact upstream revisions and package versions.
- Use the RX 7800 XT through ROCm-enabled PyTorch. Never count CPU fallback as a successful GPU test.
- A baseline image workflow passes only after GPU execution and successful VAE decoding are verified, and the image is inspected. Model loading or denoising alone is insufficient.
- Keep source audio, reference photographs, model weights, generated media, virtual environments, and machine-specific paths out of Git.
- Reuse established upstream components. Keep workflows modular and retain enough intermediate state to retry failed shots later.
- Before adding third-party nodes, check their license, dependencies, and compatibility with the selected PyTorch/ROCm packages.
- Treat hardware and compatibility claims as confirmed only when supported by live inventory, package metadata, or upstream documentation. Label inferences and unresolved items.
