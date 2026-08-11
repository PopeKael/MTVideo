# Local Music-Video Renderer — Pilot Results

Date: 2026-08-11  
Machine: RX 7800 XT 16 GB, 32 GB system RAM, Windows + WSL2  
Ubuntu: Ubuntu-24.04  

## Confirmed

- The original ROCm installation finished. `dpkg --audit` was clean.
- ROCm 7.2 and HIP 7.2 detected the RX 7800 XT as `gfx1101`.
- The AMD ROCm PyTorch wheels installed in an isolated `/root/lmv-rocm-venv`.
- PyTorch 2.9.1 completed a real GPU tensor operation with `torch.cuda.is_available() == True`.
- A separate ComfyUI 0.31.0 checkout was used. The Windows ComfyUI installation was not changed.
- The official Wan2.2-TI2V-5B native workflow was used with:
  - `wan2.2_ti2v_5B_fp16.safetensors`
  - `wan2.2_vae.safetensors`
  - the existing `umt5_xxl_fp8_e4m3fn_scaled.safetensors`, linked read-only
- Pilot settings: 640×384, 17 frames, 24 fps, 10 steps, fixed seed.
- Sampling completed on the RX 7800 XT in about 80 seconds for the first uncached run.
- The regular VAE allocation ran out of VRAM, but ComfyUI’s tiled VAE fallback completed the decode.
- The resulting H.264 MP4 is 17 frames and 0.708 seconds long.

## Interface scaffold

The first local control surface is in `app.py` with `static/index.html`.

- `start_renderer.ps1` starts the local webpage.
- The page can start and stop only the Ubuntu-24.04 ComfyUI process.
- It accepts a selected/uploaded keyframe and queues a Wan2.2 image-to-video clip.
- It copies finished MP4s into this project’s `outputs` folder.
- No image-generation model was downloaded; keyframe generation remains an explicit next choice.

## Next decision

Before adding an image model or automation layer, use the interface for a few real keyframes and decide whether the 5B output quality and roughly 80-second cold pilot render are useful enough. If yes, the next engineering work is reliable keyframe handling, longer clip settings, and start/stop polish.

Official references: [ComfyUI Wan2.2 workflow](https://docs.comfy.org/tutorials/video/wan/wan2_2) and [AMD ROCm PyTorch installation](https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/install/installrad/native_linux/install-pytorch.html).
