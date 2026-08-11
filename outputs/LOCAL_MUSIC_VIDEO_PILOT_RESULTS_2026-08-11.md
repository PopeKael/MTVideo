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

## HunyuanVideo 1.5 internal compatibility experiment

Date: 2026-08-11

The browser interface was not changed. The temporary backend experiment used the current native ComfyUI HunyuanVideo 1.5 720p I2V graph: SigLIP vision conditioning, Qwen 2.5 VL plus ByT5 text encoders, HunyuanVideo 1.5 VAE, the 720p I2V diffusion checkpoint, ModelSamplingSD3 shift 7, Euler, CFG 6, and native video saving.

Linux-only model components and verified byte sizes:

- `hunyuanvideo1.5_720p_i2v_fp16.safetensors` - 16,653,368,128 bytes
- `qwen_2.5_vl_7b_fp8_scaled.safetensors` - 9,384,670,680 bytes
- `byt5_small_glyphxl_fp16.safetensors` - 438,643,184 bytes
- `hunyuanvideo15_vae_fp16.safetensors` - 2,521,292,758 bytes
- `sigclip_vision_patch14_384.safetensors` - 856,505,640 bytes

SHA-256 values checked in `/root/lmv-comfyui`: diffusion `96883b154e4231e6106515bdef53a091085d5821518c387eb28609fde77e4bf1`; Qwen `cb5636d852a0ea6a9075ab1bef496c0db7aef13c02350571e388aea959c5c0b4`; ByT5 `516910bb4c9b225370290e40585d1b0e6c8cd3583690f7eec2f7fb593990fb48`; VAE `e7c3091949c27e2d55ae6d5df917b99dadfebbf308e5a50d0ade0d16c90297ae`; SigLIP `1fee501deabac72f0ed17610307d7131e3e9d1e838d0363aa3c2b97a6e03fb33`.

The smoke used the existing `keyframe.png`, the renderer defaults `A cinematic everyday scene with gentle natural movement` and `static, blurry, low quality, distorted face, subtitles, watermark`, 640x384, 17 frames, 24 fps, 2 steps, seed 12345. The prompt was accepted with no node-validation errors at 2026-08-11 18:41:33 +07.

Result: no video. The Linux ComfyUI Python process was OOM-killed during model loading before inference. Kernel evidence recorded a 15.6 GiB resident process against the 16 GiB WSL memory limit; available swap did not prevent the kill. The last observed telemetry before the kill was approximately 10.31 GiB VRAM free and 6.59 GiB WSL RAM free. Elapsed time from queueing to API refusal was approximately 90 seconds. No 720p matching cases were started.

Conclusion: the official HunyuanVideo 1.5 workflow is registered and the submission path is structurally valid, but this 16 GiB WSL/ROCm environment cannot load the required 8.3B I2V stack under the current memory limit. The official model documentation targets NVIDIA/CUDA and lists 14 GB minimum with offloading; this AMD result adds a confirmed WSL host-RAM limitation. The unquantized FP16 backend changes were discarded after the failed test; the later Q5 follow-up is documented below. Windows ComfyUI and the C: rollback copy were untouched.

## HunyuanVideo 1.5 Q5_K_M follow-up

The selected community Q5_K_M GGUF was downloaded from jayn7/HunyuanVideo-1.5_I2V_720p-GGUF, file 720p_distilled/hunyuanvideo1.5_720p_i2v_cfg_distilled-Q5_K_M.gguf. Advertised and received size: 6,121,288,928 bytes. SHA-256: 8fb35545f6ad1493fe966e3156c65566d61893962b86d37b7666a40356c47fc8.

Linux ComfyUI-GGUF was installed from city96/ComfyUI-GGUF at commit 6ea2651e7df66d7585f6ffee804b20e92fb38b8a with gguf 0.19.0. The graph replaced UNETLoader with UnetLoaderGGUF, retained the official Qwen FP8-scaled, ByT5, VAE, and SigLIP components, used CFG 1 for the CFG-distilled checkpoint, shift 7, Euler, and the native HunyuanVideo 1.5 I2V nodes.

Direct smoke: same keyframe, same prompts, 640x384, 17 frames, 24 fps, 2 steps, seed 12345. Queued 2026-08-11 19:08:01 +07. Sampling completed in 104.83 seconds and ComfyUI history reported success at output node 102 as hunyuan15_q5_smoke_00001_.mp4, 81,577 bytes. ROCm logged HSA allocation warnings during decode; ComfyUI recovered with tiled VAE decoding.

App-path smoke: app.py generated the same Q5 graph and queued prompt 915abdcf-c603-4da6-bbf8-db7a54f82846 with no node errors. History reported success and recorded hunyuan15_q5_ui_00001_.mp4, 81,574 bytes, confirming the renderer submission and output-recording path.

The Q5 path therefore passes the controlled smoke on the RX 7800 XT/ROCm environment, unlike the unquantized FP16 path that was OOM-killed while loading. The browser interface was not changed. Longer matching cases were not started in this controlled follow-up; only the tiny smoke is verified.

## Comparable Q5 pilot rerun

The same keyframe and prompts were rerun through app.py at 640x384, 17 frames, 24 fps, 10 steps, CFG 1, shift 7, Euler, seed 12345. Queued 2026-08-11 19:23:24 +07; sampling completed 10/10 steps in about 34.8 seconds and ComfyUI reported total execution 76.21 seconds.

Output node 102 succeeded as hunyuan15_q5_ui_00002_.mp4, 77,862 bytes. ROCm HSA allocation warnings again triggered tiled VAE fallback, but the MP4 was produced successfully. The tiny smoke and this known 10-step pilot case are verified; longer-duration and 720p cases remain unvalidated.
