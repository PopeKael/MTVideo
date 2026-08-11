# Local Music-Video Renderer

This pilot runs ComfyUI and Wan2.2-TI2V-5B inside Ubuntu-24.04/WSL2 with ROCm on the RX 7800 XT. The existing Windows ComfyUI installation is not used or modified.

## Run the first interface

Double-click `start_renderer.ps1`, or run it from PowerShell. It opens `http://127.0.0.1:8765`.

The page can start/stop the separate Ubuntu ComfyUI server, select or upload a keyframe, and queue a short image-to-video clip. Its desktop layout is a wide 16:9 workspace: controls sit on the left and the playable result window stays visible on the right. Its status strip reports the environment state, GPU VRAM use/free, WSL memory use/free, environment uptime, current-clip elapsed time, and last refresh time. Timers redraw every second and resynchronise with the backend every five seconds. The motion controls use landscape presets (720p, 540p, 480p, and 360p), one-to-five-second duration choices, and Wan-valid frame counts at 24 fps; the default is 720p, three seconds, and 16 steps. Leave the keyframe empty to use the pilot example image. The interface currently uses the proven 5B video model; it does not download an image-generation model.

`stop_renderer.ps1` closes only the Windows interface. Use the page’s **Stop / unload** button to stop the separate Ubuntu ComfyUI process and release VRAM.

## Pilot result

The first validated clip is in `outputs/wan5b_pilot_640x384_17frames.mp4`: 640×384, 17 frames, 24 fps, 10 steps, H.264. Sampling completed on the RX 7800 XT with tiled VAE fallback.

## Deliberate boundaries

- Do not alter `C:\Users\Warren\ComfyUI-Installs\ComfyUI`.
- Do not download the Wan2.2 14B pair yet.
- Do not add an image model until the 5B video path is useful enough to justify it.
- The next engineering task is a proper keyframe-generation choice, then start/stop reliability testing from a fresh Windows session.
