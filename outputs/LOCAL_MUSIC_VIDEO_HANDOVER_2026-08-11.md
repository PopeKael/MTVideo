# Local Music-Video Renderer — Handover

Date: 2026-08-11

## Objective

A local browser control surface for Wan2.2 TI2V-5B music-video clips. The working interface is served at `http://127.0.0.1:8765/`.

## Current state

- Canonical project location: `D:\Documents\Codex\2026-08-11\local-music-video-renderer`
- The project was copied from the old C: Documents location. The C: copy remains intact as a rollback copy and must not be deleted yet.
- Windows registry confirms the authoritative Documents folder is `D:\Documents`.
- The live renderer was switched to the D: copy and verified at port 8765.
- The Ubuntu-24.04 ROCm environment is working: ROCm/HIP 7.2, PyTorch 2.9.1, and `torch.cuda.is_available()` are functional; `rocminfo` sees the AMD Radeon RX 7800 XT as gfx1101.
- The Linux ComfyUI environment is currently stopped after the renderer restart. Existing generated media remains in the project outputs.
- The existing Windows ComfyUI installation remains untouched and outside this workflow.

## Completed product work

- Wan2.2 TI2V-5B pilot workflow and model setup completed.
- Status panel shows environment state, GPU VRAM, WSL RAM, environment uptime, and current clip elapsed time.
- Status metrics update locally every second and refresh backend data every five seconds.
- Resolution presets are landscape-only: 720p 1280x704, 540p 960x544, 480p 832x480, and 360p 640x384.
- Duration presets map to valid Wan frame counts at 24 fps: 1s/25 frames, 2s/49, 3s/73, 4s/97, and 5s/121.
- Defaults are 720p, 3 seconds, and 16 steps.
- Manual width, height, and frame controls were removed.
- Prompt label now makes clear that the prompt includes scene and motion.
- Uploaded filenames are safely normalised, including names containing spaces or parentheses.
- The result player is visible in the desktop layout and restores the latest completed result after a page refresh.
- The latest verified result was a playable 720p, 73-frame, 16-step clip.

## Files and local safety

- Main files: `app.py`, `static/index.html`, `start_renderer.ps1`, `stop_renderer.ps1`, and `README.md`.
- `.gitignore` has been added. It excludes the local Python runtime, `__pycache__`, uploaded/private work files, logs, and generated video files while retaining result notes and source code.
- Do not publish `work/`, local uploads, logs, runtime files, or generated media unless explicitly decided.
- Do not modify the existing Windows ComfyUI installation.

## GitHub status

- GitHub CLI 2.97.0 is installed.
- Device authentication is currently paused at the PowerShell prompt after displaying a one-time code.
- Browser login to GitHub does not automatically authenticate the CLI; they are separate sessions.
- Recommended repository: private `PopeKael/local-music-video-renderer` initially.
- No Git repository has been initialised in the D: project yet.

## Immediate next actions

1. In the waiting PowerShell window, open `https://github.com/login/device` manually if it did not open, enter the displayed one-time code, and approve GitHub CLI. Return to PowerShell and press Enter.
2. Run `gh auth status` and confirm the `PopeKael` account.
3. Inspect the D: project status and `.gitignore`, initialise Git, make an intentional first commit, create the private GitHub repository, and push it.
4. Verify the GitHub contents and the D: Google Drive backup before considering removal of the C: rollback copy.

## New chat opening prompt

Continue from `D:\Documents\Codex\2026-08-11\local-music-video-renderer\outputs\LOCAL_MUSIC_VIDEO_HANDOVER_2026-08-11.md`. First complete the pending GitHub device-authentication check with `gh auth status`. Then initialise Git in the D: project, confirm the `.gitignore` scope, create and push a private `PopeKael/local-music-video-renderer` repository, and verify the result. Leave the C: copy untouched until both the D: backup and GitHub repository are confirmed. Preserve the constraint that the existing Windows ComfyUI installation must not be modified.

## Current status after HunyuanVideo 1.5 experiment

- The live D: renderer was restored to the last committed Wan2.2 backend after the failed FP16 experiment; the verified Q5 backend is now the working app.py path. static/index.html is byte-for-byte unchanged from HEAD (SHA-256 ca3fdf4bfd2adc6ac13f70df83235e28d450ae6d).
- The official unquantized HunyuanVideo 1.5 native I2V graph was accepted by ComfyUI with the five Linux-only model components, but its 640x384, 17-frame, 2-step smoke was OOM-killed during model loading. The later Q5 smoke succeeded and is documented below.
- WSL has a 16 GiB RAM limit; the kernel recorded the ComfyUI process at about 15.6 GiB resident before killing it. AMD ROCm compatibility is therefore not verified beyond ComfyUI node registration and prompt acceptance. The existing Wan output remains the latest verified result.
- The Hunyuan model files remain in Linux `/root/lmv-comfyui`; they are outside the D: repository. The C: rollback copy and Windows ComfyUI were untouched.
- The failed Hunyuan migration was not committed or pushed. The repository remains at its previously published state; `gh.exe` is authenticated as active account `PopeKael` over HTTPS.

Next action requires an explicit environment decision: provide more RAM to the isolated Linux ComfyUI environment or use supported higher-memory/NVIDIA hardware, then repeat the small smoke before considering any migration commit.

## Current Q5 backend status

- The D: app.py backend now uses HunyuanVideo 1.5 I2V Q5_K_M GGUF through ComfyUI-GGUF; static/index.html remains unchanged and the UI controls were not redesigned.
- The direct Q5 smoke and an app-generated smoke both completed successfully with the same keyframe/prompts at 640x384, 17 frames, 2 steps, seed 12345. Tiled VAE fallback was required after ROCm HSA allocation warnings.
- The exact Q5 file is 6,121,288,928 bytes with SHA-256 8fb35545f6ad1493fe966e3156c65566d61893962b86d37b7666a40356c47fc8. The custom node is city96/ComfyUI-GGUF commit 6ea2651e7df66d7585f6ffee804b20e92fb38b8a.
- The earlier FP16 Hunyuan attempt remains documented as a 16 GiB WSL OOM; the Q5 quantized path is the working internal renderer path. Longer clips and the complete previous test set remain unvalidated.
- Q5 model/custom-node files are Linux-only under /root/lmv-comfyui. The C: rollback copy and Windows ComfyUI were untouched.
- The verified Q5 migration is now eligible for an intentional commit/push review; do not include generated MP4s or Linux model files.

The Q5 migration is committed as 5db49f8 and pushed to the private repository. Next action is optional longer-duration/720p evaluation; keep static/index.html unchanged and do not include generated MP4s or Linux model files.

## New chat brief: full interface test

Goal: bring up the local browser interface and run the first full practical test of the verified HunyuanVideo 1.5 Q5_K_M backend.

Canonical project: D:\Documents\Codex\2026-08-11\local-music-video-renderer
Interface: http://127.0.0.1:8765/
Linux ComfyUI: Ubuntu-24.04, /root/lmv-comfyui, ROCm 7.2, RX 7800 XT 16 GB.

Verified backend: HunyuanVideo 1.5 720p I2V CFG-distilled Q5_K_M GGUF through ComfyUI-GGUF. The same keyframe and default prompts passed at 640x384, 17 frames, 2 and 10 steps. Tiled VAE fallback is expected on this AMD setup.

Next test: use the interface, keep the existing prompt/keyframe, start with a short 640x384 case, then evaluate 720p/longer duration only while recording elapsed time, steps, frames, VRAM/RAM, output size, and any ROCm warnings.

Do not redesign static/index.html. Do not touch the existing Windows ComfyUI installation or the C: rollback copy. Do not publish generated MP4s or Linux model files. The private repository is already pushed through commit 03e424e.
