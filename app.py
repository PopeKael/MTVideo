from __future__ import annotations

import json
import mimetypes
import os
import re
import subprocess
import shutil
import threading
import time
import urllib.error
import urllib.request
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse


PROJECT_DIR = Path(__file__).resolve().parent
STATIC_DIR = PROJECT_DIR / "static"
WORK_DIR = PROJECT_DIR / "work"
OUTPUT_DIR = PROJECT_DIR / "outputs"
COMFY_LOG_PATH = WORK_DIR / "comfyui.log"
WSL_DISTRO = "Ubuntu-24.04"
COMFY_URL = "http://127.0.0.1:8188"
APP_URL = "http://127.0.0.1:8766"
COMFY_ROOT = Path("/home/warren/projects/lmv-comfyui")
COMFY_PYTHON = Path("/home/warren/projects/lmv-rocm-venv/bin/python")
COMFY_INPUT_DIR = COMFY_ROOT / "input"
COMFY_OUTPUT_DIR = COMFY_ROOT / "output"
COMFY_RUNTIME_LOG = COMFY_ROOT / "comfyui.log"
DEFAULT_KEYFRAME_PATH = STATIC_DIR / "default-keyframe.png"
DEFAULT_PROMPT = "Slow cinematic push forward down the wet neon Bangkok street. Traffic moves gently, tuk-tuk headlights pass, pedestrians cross naturally, neon reflections shimmer on wet pavement, light atmospheric haze drifts. Pope Kael remains mostly still and observant near the club entrance. Smooth realistic motion, cinematic music video."
DEFAULT_RESOLUTION = "720p"
DEFAULT_DURATION = 3
DEFAULT_STEPS = 16
comfy_process: subprocess.Popen[str] | None = None
comfy_started_at: float | None = None
clip_prompt_id: str | None = None
clip_started_at: float | None = None
clip_finished_at: float | None = None
clip_sampling_finished_at: float | None = None
clip_state = "idle"
clip_error: str | None = None
clip_settings: dict[str, int | str] | None = None
last_comfy_stats: dict | None = None
last_comfy_stats_at: float | None = None
RESOLUTION_PRESETS = {
    "720p": (1280, 704),
    "540p": (960, 544),
    "480p": (832, 480),
    "360p": (640, 384),
}
FPS = 24
UI_IDLE_TIMEOUT_SECONDS = 60
last_ui_seen_at = time.time()

START_COMMAND = (
    "if ! pgrep -f '[l]mv-comfyui/main.py' >/dev/null; "
    "then nohup setsid /root/lmv-rocm-venv/bin/python /root/lmv-comfyui/main.py "
    "--listen 127.0.0.1 --port 8188 --disable-auto-launch --lowvram  "
    "--output-directory /root/lmv-comfyui/output --input-directory /root/lmv-comfyui/input "
    "> /root/lmv-comfyui/comfyui.log 2>&1 < /dev/null & disown; fi"
)
STOP_COMMAND = (
    "pkill -f '[l]mv-comfyui/main.py' || true"
)


def wsl_bash(command: str) -> subprocess.CompletedProcess[str]:
    """Run a shell command locally in Linux or through WSL from Windows."""
    command_line = ["bash", "-lc", command] if os.name != "nt" else [
        "wsl.exe", "-d", WSL_DISTRO, "--user", "root", "--", "bash", "-lc", command,
    ]
    return subprocess.run(command_line, capture_output=True, text=True, timeout=30)

def comfy_request(path: str, payload: dict | None = None, *, timeout: float = 15) -> dict:
    data = None
    headers = {}
    method = "GET"
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
        method = "POST"
    request = urllib.request.Request(f"{COMFY_URL}{path}", data=data, headers=headers, method=method)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def wsl_comfy_started_at() -> float | None:
    try:
        result = wsl_bash("ps -eo pid=,lstart=,args= | grep '[l]mv-comfyui/main.py'")
        process_paths = {str(COMFY_ROOT / "main.py"), "/root/lmv-comfyui/main.py"}
        line = next((line for line in result.stdout.splitlines() if any(path in line for path in process_paths)), None)
        if not line:
            return None
        parts = line.split(maxsplit=7)
        if len(parts) < 6:
            return None
        return time.mktime(time.strptime(" ".join(parts[1:6]), "%a %b %d %H:%M:%S %Y"))
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def format_progress_elapsed(seconds: float) -> str:
    total = max(0, int(seconds))
    minutes, remainder = divmod(total, 60)
    return f"{minutes}m {remainder:02d}s" if minutes else f"{remainder}s"


def clip_progress() -> dict[str, int | str | None]:
    global clip_sampling_finished_at
    if clip_state == "idle":
        return {"percent": 0, "stage": "Idle", "step": None, "steps": None}
    if clip_state == "complete":
        return {"percent": 100, "stage": "Complete", "step": None, "steps": None}
    if clip_state == "error":
        return {"percent": 0, "stage": "Renderer failed", "step": None, "steps": None, "error": clip_error}
    if clip_state == "stopped":
        return {"percent": 0, "stage": "Stopped", "step": None, "steps": None}
    if clip_state == "queued":
        return {"percent": 2, "stage": "Queued", "step": None, "steps": None}

    try:
        log_path = WORK_DIR / "comfyui.log"
        log_text = log_path.read_bytes()[-300_000:].decode("utf-8", "ignore")
    except OSError:
        log_text = ""
    log_text = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", log_text)
    current_job = log_text.rsplit("got prompt", 1)[-1]

    requested_count = len(re.findall(r"Requested to load", current_job))
    loaded_count = len(re.findall(r"loaded completely", current_job))
    if requested_count and loaded_count < requested_count:
        load_percent = 4 + round(5 * min(1, loaded_count / max(1, requested_count)))
        return {
            "percent": load_percent,
            "stage": f"Loading model into memory · {loaded_count}/{requested_count} components",
            "step": None,
            "steps": None,
        }

    progress_matches = re.findall(r"(\d{1,3})%\s*\|.*?(\d+)/(\d+)", current_job)
    if progress_matches:
        _, step, total = progress_matches[-1]
        step_number = int(step)
        total_steps = max(1, int(total))
        if step_number >= total_steps:
            if clip_sampling_finished_at is None:
                clip_sampling_finished_at = time.time()
            decode_elapsed = time.time() - clip_sampling_finished_at
            decode_percent = min(98, 92 + int(decode_elapsed // 30))
            return {
                "percent": decode_percent,
                "stage": f"Decoding output · {format_progress_elapsed(decode_elapsed)} elapsed",
                "step": step_number,
                "steps": total_steps,
            }
        percent = 10 + round(78 * min(1, step_number / total_steps))
        return {"percent": percent, "stage": f"Sampling · step {step_number}/{total_steps}", "step": step_number, "steps": total_steps}
    if "Prompt executed" in current_job:
        return {"percent": 97, "stage": "Finalising", "step": None, "steps": None}
    if "tiled VAE" in current_job or "HSA exception" in current_job:
        return {"percent": 92, "stage": "Decoding with tiled VAE", "step": None, "steps": None}
    if requested_count:
        return {"percent": 9, "stage": "Preparing sampler", "step": None, "steps": None}
    return {"percent": 4, "stage": "Preparing", "step": None, "steps": None}


def comfy_backend_process_alive() -> bool:
    if comfy_process is not None and comfy_process.poll() is None:
        return True
    return wsl_comfy_started_at() is not None


def clip_status() -> dict:
    global clip_state, clip_finished_at, clip_error
    if not clip_prompt_id or not clip_started_at:
        return {"state": "idle", "elapsed_seconds": None, "prompt_id": None, "settings": None, "progress": clip_progress()}
    if clip_state in {"queued", "running"}:
        try:
            history = comfy_request(f"/history/{clip_prompt_id}", timeout=3).get(clip_prompt_id)
            status = (history or {}).get("status", {})
            if status.get("status_str") == "error":
                clip_state = "error"
                clip_error = "ComfyUI reported an execution error for this clip."
                clip_finished_at = clip_finished_at or time.time()
            elif status.get("completed"):
                clip_state = "complete"
                clip_finished_at = clip_finished_at or time.time()
            else:
                clip_state = "running"
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
            # History can be briefly unavailable while ComfyUI is sampling or
            # finalising. Keep the job alive while its process is still present.
            if not comfy_backend_process_alive():
                clip_state = "error"
                clip_error = f"ComfyUI process exited while the clip was running: {exc}"
                clip_finished_at = clip_finished_at or time.time()
    end = clip_finished_at if clip_finished_at else time.time()
    return {
        "state": clip_state,
        "elapsed_seconds": max(0, end - clip_started_at),
        "prompt_id": clip_prompt_id,
        "settings": clip_settings,
        "error": clip_error,
        "progress": clip_progress(),
    }


def comfy_status() -> dict:
    global comfy_process, comfy_started_at, clip_state, clip_error, clip_finished_at
    global last_comfy_stats, last_comfy_stats_at
    if comfy_process is not None and comfy_process.poll() is not None:
        comfy_process = None
        comfy_started_at = None
    process_alive = comfy_process is not None and comfy_process.poll() is None
    if comfy_started_at is None and not process_alive:
        comfy_started_at = wsl_comfy_started_at()

    busy = clip_state in {"queued", "running"}
    telemetry_stale = False
    telemetry_error = None
    stats = last_comfy_stats if busy else None
    if stats is not None:
        # ComfyUI's GPU statistics endpoint can stall during large video jobs.
        # Reuse the last healthy sample while a render is active; history below
        # remains the source of truth for job completion and execution errors.
        telemetry_stale = True
    else:
        try:
            stats = comfy_request("/system_stats", timeout=3 if busy else 15)
            last_comfy_stats = stats
            last_comfy_stats_at = time.time()
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
            telemetry_error = str(exc)
            backend_alive = process_alive or comfy_backend_process_alive()
            if busy and not backend_alive:
                clip_state = "error"
                clip_error = f"ComfyUI process exited while the clip was running: {exc}"
                clip_finished_at = clip_finished_at or time.time()
            if not backend_alive:
                return {
                    "online": False,
                    "state": "starting" if comfy_started_at else "stopped",
                    "error": telemetry_error,
                    "telemetry_stale": True,
                    "uptime_seconds": max(0, time.time() - comfy_started_at) if comfy_started_at else None,
                    "started_at": time.strftime("%Y-%m-%d %H:%M:%S") if comfy_started_at else None,
                    "clip": clip_status(),
                }
            stats = last_comfy_stats
            telemetry_stale = True

    if stats is None:
        device = {}
        system = {}
    else:
        device = (stats.get("devices") or [{}])[0]
        system = stats.get("system", {})
    vram_total = device.get("vram_total") or device.get("torch_vram_total") or 0
    vram_free = device.get("vram_free") or device.get("torch_vram_free") or 0
    ram_total = system.get("ram_total") or 0
    ram_free = system.get("ram_free") or 0
    return {
        "online": True,
        "state": "running",
        "version": system.get("comfyui_version"),
        "device": device.get("name"),
        "vram_total": vram_total,
        "vram_free": vram_free,
        "vram_used": max(0, vram_total - vram_free),
        "ram_total": ram_total,
        "ram_free": ram_free,
        "ram_used": max(0, ram_total - ram_free),
        "telemetry_stale": telemetry_stale,
        "telemetry_error": telemetry_error,
        "telemetry_age_seconds": max(0, time.time() - last_comfy_stats_at) if last_comfy_stats_at else None,
        "uptime_seconds": max(0, time.time() - comfy_started_at) if comfy_started_at else None,
        "started_at": time.strftime("%Y-%m-%d %H:%M:%S") if comfy_started_at else None,
        "clip": clip_status(),
    }


def stop_comfy_environment() -> subprocess.CompletedProcess[str]:
    global comfy_process, comfy_started_at
    if comfy_process is not None and comfy_process.poll() is None:
        comfy_process.terminate()
        try:
            comfy_process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            comfy_process.kill()
    comfy_process = None
    comfy_started_at = None
    return wsl_bash(STOP_COMMAND)


def idle_comfy_reaper() -> None:
    global last_ui_seen_at
    while True:
        time.sleep(5)
        if clip_state in {"queued", "running"}:
            continue
        if time.time() - last_ui_seen_at < UI_IDLE_TIMEOUT_SECONDS:
            continue
        try:
            if comfy_status().get("online"):
                stop_comfy_environment()
            last_ui_seen_at = time.time()
        except (OSError, subprocess.SubprocessError, urllib.error.URLError):
            pass


def windows_to_wsl(path: Path) -> str:
    absolute = str(path.resolve())
    if len(absolute) < 3 or absolute[1:3] != ":\\":
        raise ValueError("Only files on a Windows drive can be sent to WSL")
    return f"/mnt/{absolute[0].lower()}{absolute[2:].replace(chr(92), "/")}"


def copy_keyframe_to_wsl(source: Path) -> None:
    destination = COMFY_INPUT_DIR / "keyframe.png"
    destination.parent.mkdir(parents=True, exist_ok=True)
    if os.name != "nt":
        shutil.copy2(source, destination)
        return
    result = subprocess.run(
        ["wsl.exe", "-d", WSL_DISTRO, "--user", "root", "--", "cp", windows_to_wsl(source), str(destination)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Could not copy the keyframe into WSL")


def copy_default_keyframe() -> None:
    if not DEFAULT_KEYFRAME_PATH.is_file():
        raise RuntimeError("The default keyframe asset is missing")
    copy_keyframe_to_wsl(DEFAULT_KEYFRAME_PATH)

def safe_output_name(value: str) -> str:
    name = Path(value).name
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
        raise ValueError("Unexpected output filename")
    return name


def safe_upload_name(value: str) -> str:
    path = Path(value)
    suffix = path.suffix.lower()
    if suffix not in {".png", ".jpg", ".jpeg"}:
        raise ValueError("Keyframe must be a PNG or JPG image")
    stem = re.sub(r"[^A-Za-z0-9_-]+", "_", path.stem).strip("_") or "keyframe"
    return f"{stem}{suffix}"


def copy_output_from_wsl(filename: str) -> str:
    filename = safe_output_name(filename)
    destination = OUTPUT_DIR / filename
    destination.parent.mkdir(parents=True, exist_ok=True)
    if os.name != "nt":
        shutil.copy2(COMFY_OUTPUT_DIR / filename, destination)
        return f"/outputs/{filename}"
    result = subprocess.run(
        ["wsl.exe", "-d", WSL_DISTRO, "--user", "root", "--", "cp", f"/root/lmv-comfyui/output/{filename}", windows_to_wsl(destination)],
        capture_output=True,
        text=True,
        timeout=60,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Could not copy the rendered video")
    return f"/outputs/{filename}"


def build_prompt(prompt: str, negative: str, width: int, height: int, length: int, steps: int, seed: int) -> dict:
    return {
        "37": {"class_type": "UNETLoader", "inputs": {"unet_name": "wan2.2_ti2v_5B_fp16.safetensors", "weight_dtype": "default"}},
        "38": {"class_type": "CLIPLoader", "inputs": {"clip_name": "umt5_xxl_fp8_e4m3fn_scaled.safetensors", "type": "wan", "device": "default"}},
        "39": {"class_type": "VAELoader", "inputs": {"vae_name": "wan2.2_vae.safetensors"}},
        "56": {"class_type": "LoadImage", "inputs": {"image": "keyframe.png"}},
        "55": {"class_type": "Wan22ImageToVideoLatent", "inputs": {"vae": ["39", 0], "width": width, "height": height, "length": length, "batch_size": 1, "start_image": ["56", 0]}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["38", 0], "text": prompt}},
        "7": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["38", 0], "text": negative}},
        "48": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["37", 0], "shift": 8}},
        "3": {"class_type": "KSampler", "inputs": {"model": ["48", 0], "seed": seed, "steps": steps, "cfg": 5, "sampler_name": "uni_pc", "scheduler": "simple", "positive": ["6", 0], "negative": ["7", 0], "latent_image": ["55", 0], "denoise": 1}},
        "8": {"class_type": "VAEDecodeTiled", "inputs": {"samples": ["3", 0], "vae": ["39", 0], "tile_size": 256, "overlap": 64, "temporal_size": 16, "temporal_overlap": 4}},
        "57": {"class_type": "CreateVideo", "inputs": {"images": ["8", 0], "fps": 24}},
        "58": {"class_type": "SaveVideo", "inputs": {"video": ["57", 0], "filename_prefix": "wan5b_ui", "format": "mp4", "codec": "auto"}},
    }


class RendererHandler(BaseHTTPRequestHandler):
    server_version = "LocalMusicVideoRenderer/0.1"

    def log_message(self, format: str, *args: object) -> None:
        print(format % args)

    def send_json(self, payload: dict, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_HEAD(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path.startswith("/outputs/"):
            name = safe_output_name(parsed.path.rsplit("/", 1)[-1])
            target = (OUTPUT_DIR / name).resolve()
            if target.parent != OUTPUT_DIR.resolve() or not target.is_file():
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            self.serve_file(target, mimetypes.guess_type(target.name)[0] or "application/octet-stream", head_only=True)
            return
        self.send_error(HTTPStatus.NOT_FOUND)

    def do_GET(self) -> None:
        global last_ui_seen_at
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self.serve_file(STATIC_DIR / "index.html", "text/html; charset=utf-8")
            return
        if parsed.path == "/ariadne-network-backdrop.png":
            self.serve_file(STATIC_DIR / "ariadne-network-backdrop.png", "image/png")
            return
        if parsed.path == "/default-keyframe.png":
            self.serve_file(DEFAULT_KEYFRAME_PATH, "image/png")
            return
        if parsed.path == "/api/status":
            last_ui_seen_at = time.time()
            self.send_json(comfy_status())
            return
        if parsed.path.startswith("/api/history/"):
            prompt_id = parsed.path.rsplit("/", 1)[-1]
            try:
                result = comfy_request(f"/history/{prompt_id}")
                history = result.get(prompt_id)
                if history and history.get("status", {}).get("completed"):
                    outputs = history.get("outputs", {}).get("58", {}).get("images", [])
                    if outputs:
                        filename = outputs[0].get("filename")
                        if filename:
                            result["download_url"] = copy_output_from_wsl(filename)
                self.send_json(result)
            except Exception as exc:
                self.send_json({"error": str(exc)}, HTTPStatus.BAD_GATEWAY)
            return
        if parsed.path.startswith("/outputs/"):
            name = safe_output_name(parsed.path.rsplit("/", 1)[-1])
            target = (OUTPUT_DIR / name).resolve()
            if target.parent != OUTPUT_DIR.resolve() or not target.is_file():
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            self.serve_file(target, mimetypes.guess_type(target.name)[0] or "application/octet-stream")
            return
        self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        global comfy_process, comfy_started_at, clip_state, clip_finished_at, clip_error, last_ui_seen_at, last_comfy_stats, last_comfy_stats_at
        last_ui_seen_at = time.time()
        parsed = urlparse(self.path)
        try:
            if parsed.path == "/api/start":
                if not comfy_status().get("online"):
                    log_path = WORK_DIR / "comfyui.log"
                    log_handle = log_path.open("ab")
                    if os.name != "nt":
                        command = [
                            str(COMFY_PYTHON), str(COMFY_ROOT / "main.py"),
                            "--listen", "127.0.0.1", "--port", "8188", "--disable-auto-launch", "--lowvram",
                            "--output-directory", str(COMFY_OUTPUT_DIR), "--input-directory", str(COMFY_INPUT_DIR),
                        ]
                        process_cwd = COMFY_ROOT
                    else:
                        command = [
                            "wsl.exe", "-d", WSL_DISTRO, "--user", "root", "--",
                            "/root/lmv-rocm-venv/bin/python", "/root/lmv-comfyui/main.py",
                            "--listen", "127.0.0.1", "--port", "8188", "--disable-auto-launch", "--lowvram",
                            "--output-directory", "/root/lmv-comfyui/output", "--input-directory", "/root/lmv-comfyui/input",
                        ]
                        process_cwd = None
                    last_comfy_stats = None
                    last_comfy_stats_at = None
                    comfy_process = subprocess.Popen(
                        command,
                        cwd=process_cwd,
                        stdin=subprocess.DEVNULL,
                        stdout=log_handle,
                        stderr=subprocess.STDOUT,
                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                    )
                    comfy_started_at = time.time()
                status = comfy_status()
                for _ in range(40):
                    if status.get("online"):
                        break
                    time.sleep(0.5)
                    status = comfy_status()
                self.send_json({"status": status})
                return
            if parsed.path == "/api/stop":
                if clip_state in {"queued", "running"}:
                    clip_state = "stopped"
                    clip_error = "Stopped by the user."
                    clip_finished_at = time.time()
                result = stop_comfy_environment()
                self.send_json({"stopped": result.returncode == 0, "status": comfy_status()})
                return
            if parsed.path == "/api/generate":
                self.handle_generate()
                return
            self.send_error(HTTPStatus.NOT_FOUND)
        except Exception as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)

    def handle_generate(self) -> None:
        global clip_prompt_id, clip_started_at, clip_finished_at, clip_sampling_finished_at, clip_state, clip_error, clip_settings
        content_type = self.headers.get("Content-Type", "")
        if "multipart/form-data" not in content_type:
            self.send_json({"error": "Use a multipart form with a keyframe file"}, HTTPStatus.BAD_REQUEST)
            return
        boundary = content_type.split("boundary=", 1)[-1].strip().strip('"')
        content_length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(content_length)
        fields: dict[str, str] = {}
        upload: bytes | None = None
        upload_name = "keyframe.png"
        for part in raw.split(("--" + boundary).encode()):
            if b"Content-Disposition" not in part:
                continue
            head, _, body = part.partition(b"\r\n\r\n")
            body = body.rstrip(b"\r\n-")
            disposition = head.decode("utf-8", "ignore")
            name_match = re.search(r'name="([^"]+)"', disposition)
            if not name_match:
                continue
            field_name = name_match.group(1)
            file_match = re.search(r'filename="([^"]*)"', disposition)
            if file_match and body:
                upload = body
                upload_name = Path(file_match.group(1)).name or upload_name
            else:
                fields[field_name] = body.decode("utf-8", "ignore")

        if upload:
            if len(upload) > 20 * 1024 * 1024:
                raise ValueError("Keyframe is larger than 20 MB")
            source = WORK_DIR / f"keyframe_{int(time.time())}_{safe_upload_name(upload_name)}"
            source.write_bytes(upload)
            copy_keyframe_to_wsl(source)
        else:
            copy_default_keyframe()

        prompt = fields.get("prompt", DEFAULT_PROMPT)[:4000]
        negative = fields.get("negative", "static, blurry, low quality, distorted face, subtitles, watermark")[:2000]
        resolution = fields.get("resolution", DEFAULT_RESOLUTION).lower()
        if resolution not in RESOLUTION_PRESETS:
            raise ValueError("Choose a supported landscape resolution")
        width, height = RESOLUTION_PRESETS[resolution]
        duration = max(1, min(5, int(fields.get("duration", str(DEFAULT_DURATION)))))
        length = duration * FPS + 1
        steps = max(1, min(30, int(fields.get("steps", str(DEFAULT_STEPS)))))
        seed = max(0, min(18446744073709551615, int(fields.get("seed", str(int(time.time()))))))
        queued = comfy_request("/prompt", {"prompt": build_prompt(prompt, negative, width, height, length, steps, seed), "client_id": "lmv-ui"})
        clip_prompt_id = queued["prompt_id"]
        clip_started_at = time.time()
        clip_finished_at = None
        clip_sampling_finished_at = None
        clip_state = "queued"
        clip_error = None
        clip_settings = {"resolution": resolution, "width": width, "height": height, "duration": duration, "frames": length, "steps": steps}
        self.send_json({"prompt_id": queued["prompt_id"], "settings": {"resolution": resolution, "width": width, "height": height, "duration": duration, "length": length, "frames": length, "steps": steps, "seed": seed}})

    def serve_file(self, path: Path, content_type: str, head_only: bool = False) -> None:
        if not path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        size = path.stat().st_size
        start = 0
        end = size - 1
        status = HTTPStatus.OK
        range_header = self.headers.get("Range", "")
        if range_header:
            match = re.fullmatch(r"bytes=(\d*)-(\d*)", range_header.strip())
            if not match or (not match.group(1) and not match.group(2)):
                self.send_error(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                return
            if match.group(1):
                start = int(match.group(1))
                if match.group(2):
                    end = int(match.group(2))
            else:
                suffix_length = int(match.group(2))
                start = max(0, size - suffix_length)
            if start >= size or start > end:
                self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return
            end = min(end, size - 1)
            status = HTTPStatus.PARTIAL_CONTENT
        length = end - start + 1
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        if status == HTTPStatus.PARTIAL_CONTENT:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        if head_only:
            return
        with path.open("rb") as handle:
            handle.seek(start)
            remaining = length
            while remaining:
                chunk = handle.read(min(1024 * 1024, remaining))
                if not chunk:
                    break
                self.wfile.write(chunk)
                remaining -= len(chunk)


if __name__ == "__main__":
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Local music-video renderer: {APP_URL}")
    threading.Thread(target=idle_comfy_reaper, daemon=True, name="comfy-idle-reaper").start()
    ThreadingHTTPServer(("127.0.0.1", 8766), RendererHandler).serve_forever()
