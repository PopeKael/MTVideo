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
