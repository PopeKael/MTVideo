# Phase 02A — 720p to 1080p Scaling Benchmark

**Date:** 2026-12-10 (Asia/Bangkok)

**Status:** Complete; benchmark media is local and ignored by Git.

## Source selection and metadata

The completed Phase 01A inventory identifies `Input Reference\PixVerse_Miniapp_720P.mp4` as the only exact 1280×720, 16:9 candidate. I selected it because it contains a visible person in motion in the sampled scenes and is the only inventory candidate that exactly matches the requested 720p source geometry. This is a scaling benchmark, not approval of the clip as final music-video footage. The original file was read only.

| Property | Source |
|---|---:|
| Container / size | MP4 / 48,631,508 bytes |
| Video | H.264 High, 1280×720, progressive, 8-bit `yuv420p` |
| Frame rate / frames | 24/1 fps / 4,272 |
| Duration | 178.000 s |
| Pixel aspect / display aspect | 1:1 / 16:9 |
| Colour | Limited range, BT.709 primaries, transfer and matrix |
| Audio | AAC-LC, stereo, 44,100 Hz, 128.5 kb/s, 177.934 s |
| Container bitrate | 2,185.7 kb/s |

Metadata was read with the existing FFmpeg 9.1 full build `ffprobe.exe`. The input's audio stream is about 66 ms shorter than its video/container duration; both output files preserve those source stream durations.

Source SHA-256: `2AF1E49F277B5011B80C3E3C9F281D1F2116923D611261437EA4F728F1AE4C8D`.

## Method

Two CPU-only FFmpeg runs used the same source, stream mapping, H.264 encoder and quality settings. Only the scaling kernel changed. The output video was encoded with `libx264`, `-preset medium`, `-crf 18`, four encoder threads and two filter threads. Audio was stream-copied (`-c:a copy`) so the AAC bitstream was retained without another lossy audio encode. Frame cadence was passed through, and the source BT.709 limited-range tags were explicitly retained. No GPU encoder, AI upscaler or model was used.

The commands, with `$ffmpeg` set to the existing FFmpeg 9.1 executable and `$source` set to the source path, were:

```powershell
& $ffmpeg -hide_banner -y -i $source -map 0:v:0 -map '0:a?' -map_metadata 0 `
  -vf 'scale=1920:1080:flags=bicubic' -fps_mode passthrough `
  -c:v libx264 -preset medium -crf 18 -threads 4 -filter_threads 2 `
  -pix_fmt yuv420p -color_range tv -colorspace bt709 `
  -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart `
  'F:\MTVideo\Benchmarks\Scaling\PixVerse_Miniapp_720P_1080p_bicubic.mp4'

& $ffmpeg -hide_banner -y -i $source -map 0:v:0 -map '0:a?' -map_metadata 0 `
  -vf 'scale=1920:1080:flags=lanczos' -fps_mode passthrough `
  -c:v libx264 -preset medium -crf 18 -threads 4 -filter_threads 2 `
  -pix_fmt yuv420p -color_range tv -colorspace bt709 `
  -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart `
  'F:\MTVideo\Benchmarks\Scaling\PixVerse_Miniapp_720P_1080p_lanczos.mp4'
```

The measured times are wall-clock encode times from process start to exit. A short-lived monitor sampled each FFmpeg process's working set and total available physical RAM every two seconds. Peak CPU percentage is normalized to total logical processor capacity; GPU performance-counter enumeration was unavailable. FFmpeg was configured to use CPU scaling/encoding, so these runs did not allocate GPU VRAM.

### Workstation resources

- Before rendering: **12.66 GiB** available physical RAM; system total reported as 31.88 GiB.
- Display-adapter registry reports **16 GiB dedicated memory** installed. Live used/free dedicated and shared GPU memory counters were unavailable through the accessible Windows performance-counter interface. This limitation did not affect the CPU-only job.
- The process listing available to this session showed no competing high-memory process, but it is not treated as proof that no other GPU workload existed. GPU utilization could not be measured.
- During bicubic: available physical RAM minimum **11.62 GiB**; FFmpeg peak working set **0.554 GiB**; measured peak CPU **25.9%** of total logical capacity.
- During Lanczos: available physical RAM minimum **12.72 GiB**; FFmpeg peak working set **0.540 GiB**; measured peak CPU **25.7%** of total logical capacity.
- After the renders completed and FFmpeg exited: **104.58 GiB** free on F:; benchmark output and samples were written locally. No GPU workload or model was left resident.

## Results

| Measurement | Bicubic | Lanczos |
|---|---:|---:|
| Output resolution / aspect | 1920×1080 / 16:9 | 1920×1080 / 16:9 |
| Video codec / pixel format | H.264 High / `yuv420p` | H.264 High / `yuv420p` |
| Video frames / frame rate | 4,272 / 24 fps | 4,272 / 24 fps |
| Video / container duration | 178.000 s / 178.000 s | 178.000 s / 178.000 s |
| Colour tags | Limited, BT.709 | Limited, BT.709 |
| Audio | AAC-LC copied, stereo 44.1 kHz, 177.934 s | AAC-LC copied, stereo 44.1 kHz, 177.934 s |
| Video bitrate / container bitrate | 5,595 / 5,730 kb/s | 5,652 / 5,787 kb/s |
| File size | 127,495,204 bytes | 128,762,114 bytes |
| Wall time | 150.68 s | 150.64 s |
| Processing rate | 1.18× real time | 1.18× real time |

Lanczos output was 1,266,910 bytes (about **0.99%**) larger. The three paired frames were sampled at identical decoded frame indices: 360 (00:15), 2,136 (01:29), and 3,912 (02:43). They are saved under [`Benchmarks\Scaling\frames`](../Benchmarks/Scaling/frames/). The clips are [`bicubic`](../Benchmarks/Scaling/PixVerse_Miniapp_720P_1080p_bicubic.mp4) and [`lanczos`](../Benchmarks/Scaling/PixVerse_Miniapp_720P_1080p_lanczos.mp4). `ffprobe` confirmed output dimensions, frame count/rate, duration, codecs, audio properties and BT.709 tags. A separate local [`run_metrics.json`](../Benchmarks/Scaling/run_metrics.json) stores the measured process metrics.

The SHA-256 of the extracted AAC stream is identical in the source and both outputs: `733336B7EC8251C4C205030D6DDD7BAE2227231A8B4350EF301953ED3752B4FA`. Output file SHA-256 values are bicubic `4A48CC0C7B32735737B8A6FCEECE066D55E2E08759185FA97F7E98535D3E8C18` and Lanczos `8D1E2015FCA941DD218C2161925CB6EC20D16EC166560128015F69D9C52128FA`.

### Visual assessment and recommendation

At the sampled full-size frames, the two filters look very similar. Lanczos appears marginally crisper around some edges and fine lines; it does not recover detail missing from the 720p source. The sample includes a moving human face and hands, plus fine luminous lines and a dissolve. This is a small, subjective sample, not a blinded viewer test or a claim that either interpolation is universally superior.

For ordinary delivery where render speed and size matter, **bicubic is the sensible default**: it was effectively tied in processing time and produced the smaller file. Choose Lanczos when close inspection shows its slightly sharper edge rendering is preferred and the small size increase is immaterial. For human approval, compare the six matching PNGs at native size and inspect motion in both complete clips; stills cannot reveal temporal artifacts.

## Filmora-equivalent export settings

For the same output format and delivery characteristics in Filmora, use a local **MP4**, **1920×1080**, **24 fps**, SDR/BT.709, and a high-quality/custom bitrate setting around **6 Mb/s video** (or the nearest available value above the approximately 5.6 Mb/s measured here). Keep the source soundtrack in the timeline and export audio as AAC stereo at 44.1 kHz if Filmora offers that control. Verify the exported duration and stream properties afterward. This matches the output envelope, not FFmpeg's exact H.264 encoder settings.

Wondershare's [Filmora export guide](https://filmora.wondershare.com/guide-filmora-v10/export-share-video.html) documents local MP4 export and settings for resolution, bitrate and frame rate. Its [current export guide](https://filmora.wondershare.com/guide/export-to-local.html) also describes local export and XML transfer. The official export material reviewed did **not** identify an adjustable bicubic or Lanczos scaling kernel, and Filmora version/build-specific kernel behavior has not been verified. Therefore no claim is made that a Filmora export can be configured to reproduce either FFmpeg filter exactly. Filmora remains available for final inspection and corrections; it was not launched for this benchmark.

## Git and preservation

Both MP4 renders, six PNGs and the metrics JSON are under `F:\MTVideo\Benchmarks\Scaling`. `.gitignore` now excludes `/Benchmarks/Scaling/`; generated benchmark media and measurements are not intended for Git. The source clip was not edited. No software was installed, no model was downloaded, no paid generation service was used, and the validated runtime was not modified.

## Limits

This result compares two conventional interpolation kernels on one 178-second generated/reference clip, using one CPU and one H.264 quality configuration. It does not test other clips, Filmora's visual output, hardware encoding, 6-minute project assembly, color-managed display differences, or whether either version is acceptable as final creative material. The process/resource figures describe this workstation state during these two runs; available GPU usage and shared-memory counters could not be obtained.
