from __future__ import annotations

import json
import mimetypes
import os
import re
import subprocess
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
WSL_DISTRO = "Ubuntu-24.04"
COMFY_URL = "http://127.0.0.1:8188"
APP_URL = "http://127.0.0.1:8765"
comfy_process: subprocess.Popen[str] | None = None
comfy_started_at: float | None = None
clip_prompt_id: str | None = None
clip_started_at: float | None = None
clip_finished_at: float | None = None
clip_state = "idle"
clip_settings: dict[str, int | str] | None = None
RESOLUTION_PRESETS = {
    "720p": (1280, 704),
    "540p": (960, 544),
    "480p": (832, 480),
    "360p": (640, 384),
}
FPS = 24
VIDEO_OUTPUT_NODE = "102"

START_COMMAND = (
    "if ! pgrep -f '^/root/lmv-rocm-venv/bin/python /root/lmv-comfyui/main.py' >/dev/null; "
    "then nohup setsid /root/lmv-rocm-venv/bin/python /root/lmv-comfyui/main.py "
    "--listen 127.0.0.1 --port 8188 --disable-auto-launch --lowvram "
    "--output-directory /root/lmv-comfyui/output --input-directory /root/lmv-comfyui/input "
    "> /root/lmv-comfyui/comfyui.log 2>&1 < /dev/null & disown; fi"
)
STOP_COMMAND = (
    "pkill -f '^/root/lmv-rocm-venv/bin/python /root/lmv-comfyui/main.py' || true"
)


def wsl_bash(command: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["wsl.exe", "-d", WSL_DISTRO, "--user", "root", "--", "bash", "-lc", command],
        capture_output=True,
        text=True,
        timeout=30,
    )


def comfy_request(path: str, payload: dict | None = None) -> dict:
    data = None
    headers = {}
    method = "GET"
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
        method = "POST"
    request = urllib.request.Request(f"{COMFY_URL}{path}", data=data, headers=headers, method=method)
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))


def wsl_comfy_started_at() -> float | None:
    try:
        result = wsl_bash("ps -eo pid=,lstart=,args= | grep '[l]mv-comfyui/main.py'")
        line = next((line for line in result.stdout.splitlines() if "/root/lmv-comfyui/main.py" in line), None)
        if not line:
            return None
        parts = line.split(maxsplit=7)
        if len(parts) < 6:
            return None
        return time.mktime(time.strptime(" ".join(parts[1:6]), "%a %b %d %H:%M:%S %Y"))
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def clip_status() -> dict:
    global clip_state, clip_finished_at
    if not clip_prompt_id or not clip_started_at:
        return {"state": "idle", "elapsed_seconds": None, "prompt_id": None, "settings": None}
    if clip_state in {"queued", "running"}:
        try:
            history = comfy_request(f"/history/{clip_prompt_id}").get(clip_prompt_id)
            status = (history or {}).get("status", {})
            if status.get("status_str") == "error":
                clip_state = "error"
                clip_finished_at = clip_finished_at or time.time()
            elif status.get("completed"):
                clip_state = "complete"
                clip_finished_at = clip_finished_at or time.time()
            else:
                clip_state = "running"
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
            pass
    end = clip_finished_at if clip_finished_at else time.time()
    return {
        "state": clip_state,
        "elapsed_seconds": max(0, end - clip_started_at),
        "prompt_id": clip_prompt_id,
        "settings": clip_settings,
    }


def comfy_status() -> dict:
    global comfy_process, comfy_started_at
    if comfy_process is not None and comfy_process.poll() is not None:
        comfy_process = None
        comfy_started_at = None
    process_alive = comfy_process is not None and comfy_process.poll() is None
    if comfy_started_at is None and not process_alive:
        comfy_started_at = wsl_comfy_started_at()
    try:
        stats = comfy_request("/system_stats")
        device = (stats.get("devices") or [{}])[0]
        system = stats.get("system", {})
        vram_total = device.get("vram_total") or device.get("torch_vram_total") or 0
        vram_free = device.get("vram_free") or device.get("torch_vram_free") or 0
        ram_total = system.get("ram_total") or 0
        ram_free = system.get("ram_free") or 0
        return {
            "online": True,
            "state": "running",
            "version": stats.get("system", {}).get("comfyui_version"),
            "device": device.get("name"),
            "vram_total": vram_total,
            "vram_free": vram_free,
            "vram_used": max(0, vram_total - vram_free),
            "ram_total": ram_total,
            "ram_free": ram_free,
            "ram_used": max(0, ram_total - ram_free),
            "uptime_seconds": max(0, time.time() - comfy_started_at) if comfy_started_at else None,
            "started_at": time.strftime("%Y-%m-%d %H:%M:%S") if comfy_started_at else None,
            "clip": clip_status(),
        }
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        return {
            "online": False,
            "state": "starting" if process_alive else "stopped",
            "error": str(exc),
            "uptime_seconds": max(0, time.time() - comfy_started_at) if comfy_started_at else None,
            "started_at": time.strftime("%Y-%m-%d %H:%M:%S") if comfy_started_at else None,
            "clip": clip_status(),
        }


def windows_to_wsl(path: Path) -> str:
    absolute = str(path.resolve())
    if len(absolute) < 3 or absolute[1:3] != ":\\":
        raise ValueError("Only files on a Windows drive can be sent to WSL")
    return f"/mnt/{absolute[0].lower()}{absolute[2:].replace('\\', '/')}"


def copy_keyframe_to_wsl(source: Path) -> None:
    destination = "/root/lmv-comfyui/input/keyframe.png"
    result = subprocess.run(
        [
            "wsl.exe",
            "-d",
            WSL_DISTRO,
            "--user",
            "root",
            "--",
            "cp",
            windows_to_wsl(source),
            destination,
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Could not copy the keyframe into WSL")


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
    result = subprocess.run(
        [
            "wsl.exe",
            "-d",
            WSL_DISTRO,
            "--user",
            "root",
            "--",
            "cp",
            f"/root/lmv-comfyui/output/{filename}",
            windows_to_wsl(destination),
        ],
        capture_output=True,
        text=True,
        timeout=60,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Could not copy the rendered video")
    return f"/outputs/{filename}"


def output_filename(history: dict) -> str | None:
    node_output = (history.get("outputs") or {}).get(VIDEO_OUTPUT_NODE) or {}
    for key in ("gifs", "videos", "images"):
        for item in node_output.get(key) or []:
            filename = item.get("filename") if isinstance(item, dict) else None
            if filename:
                return filename
    return None


def build_prompt(prompt: str, negative: str, width: int, height: int, length: int, steps: int, seed: int) -> dict:
    return {
        "81": {"class_type": "CLIPVisionLoader", "inputs": {"clip_name": "sigclip_vision_patch14_384.safetensors"}},
        "11": {"class_type": "DualCLIPLoader", "inputs": {"clip_name1": "qwen_2.5_vl_7b_fp8_scaled.safetensors", "clip_name2": "byt5_small_glyphxl_fp16.safetensors", "type": "hunyuan_video_15", "device": "default"}},
        "10": {"class_type": "VAELoader", "inputs": {"vae_name": "hunyuanvideo15_vae_fp16.safetensors"}},
        "80": {"class_type": "LoadImage", "inputs": {"image": "keyframe.png"}},
        "79": {"class_type": "CLIPVisionEncode", "inputs": {"clip_vision": ["81", 0], "image": ["80", 0], "crop": "center"}},
        "44": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["11", 0], "text": prompt}},
        "93": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["11", 0], "text": negative}},
        "78": {"class_type": "HunyuanVideo15ImageToVideo", "inputs": {"positive": ["44", 0], "negative": ["93", 0], "vae": ["10", 0], "width": width, "height": height, "length": length, "batch_size": 1, "start_image": ["80", 0], "clip_vision_output": ["79", 0]}},
        "12": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": "hunyuanvideo1.5_720p_i2v_cfg_distilled-Q5_K_M.gguf"}},
        "126": {"class_type": "BasicScheduler", "inputs": {"model": ["130", 0], "scheduler": "simple", "steps": steps, "denoise": 1.0}},
        "127": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
        "128": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
        "130": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["12", 0], "shift": 7}},
        "129": {"class_type": "CFGGuider", "inputs": {"model": ["130", 0], "positive": ["78", 0], "negative": ["78", 1], "cfg": 1}},
        "125": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["127", 0], "guider": ["129", 0], "sampler": ["128", 0], "sigmas": ["126", 0], "latent_image": ["78", 2]}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["125", 0], "vae": ["10", 0]}},
        "101": {"class_type": "CreateVideo", "inputs": {"images": ["8", 0], "fps": 24}},
        "102": {"class_type": "SaveVideo", "inputs": {"video": ["101", 0], "filename_prefix": "hunyuan15_q5_ui", "format": "mp4", "codec": "h264"}},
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

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self.serve_file(STATIC_DIR / "index.html", "text/html; charset=utf-8")
            return
        if parsed.path == "/api/status":
            self.send_json(comfy_status())
            return
        if parsed.path.startswith("/api/history/"):
            prompt_id = parsed.path.rsplit("/", 1)[-1]
            try:
                result = comfy_request(f"/history/{prompt_id}")
                history = result.get(prompt_id)
                if history and history.get("status", {}).get("completed"):
                    filename = output_filename(history)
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
        global comfy_process, comfy_started_at, clip_state, clip_finished_at
        parsed = urlparse(self.path)
        try:
            if parsed.path == "/api/start":
                if comfy_process is None or comfy_process.poll() is not None:
                    log_path = WORK_DIR / "comfyui.log"
                    log_handle = log_path.open("ab")
                    comfy_process = subprocess.Popen(
                        [
                            "wsl.exe", "-d", WSL_DISTRO, "--user", "root", "--",
                            "/root/lmv-rocm-venv/bin/python", "/root/lmv-comfyui/main.py",
                            "--listen", "127.0.0.1", "--port", "8188", "--disable-auto-launch", "--lowvram",
                            "--output-directory", "/root/lmv-comfyui/output", "--input-directory", "/root/lmv-comfyui/input",
                        ],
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
                if comfy_process is not None and comfy_process.poll() is None:
                    comfy_process.terminate()
                    try:
                        comfy_process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        comfy_process.kill()
                comfy_process = None
                comfy_started_at = None
                if clip_state in {"queued", "running"}:
                    clip_state = "stopped"
                    clip_finished_at = time.time()
                result = wsl_bash(STOP_COMMAND)
                self.send_json({"stopped": result.returncode == 0, "status": comfy_status()})
                return
            if parsed.path == "/api/generate":
                self.handle_generate()
                return
            self.send_error(HTTPStatus.NOT_FOUND)
        except Exception as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)

    def handle_generate(self) -> None:
        global clip_prompt_id, clip_started_at, clip_finished_at, clip_state, clip_settings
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
            wsl_bash("cp /root/lmv-comfyui/input/example.png /root/lmv-comfyui/input/keyframe.png")

        prompt = fields.get("prompt", "A cinematic everyday scene with gentle natural movement")[:4000]
        negative = fields.get("negative", "static, blurry, low quality, distorted face, subtitles, watermark")[:2000]
        resolution = fields.get("resolution", "720p").lower()
        if resolution not in RESOLUTION_PRESETS:
            raise ValueError("Choose a supported landscape resolution")
        width, height = RESOLUTION_PRESETS[resolution]
        duration = max(1, min(5, int(fields.get("duration", "3"))))
        length = duration * FPS + 1
        steps = max(1, min(30, int(fields.get("steps", "16"))))
        seed = max(0, min(18446744073709551615, int(fields.get("seed", str(int(time.time()))))))
        queued = comfy_request("/prompt", {"prompt": build_prompt(prompt, negative, width, height, length, steps, seed), "client_id": "lmv-ui"})
        clip_prompt_id = queued["prompt_id"]
        clip_started_at = time.time()
        clip_finished_at = None
        clip_state = "queued"
        clip_settings = {"resolution": resolution, "width": width, "height": height, "duration": duration, "frames": length, "steps": steps}
        self.send_json({"prompt_id": queued["prompt_id"], "settings": {"resolution": resolution, "width": width, "height": height, "duration": duration, "length": length, "frames": length, "steps": steps, "seed": seed}})

    def serve_file(self, path: Path, content_type: str) -> None:
        if not path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        data = path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Local music-video renderer: {APP_URL}")
    ThreadingHTTPServer(("127.0.0.1", 8765), RendererHandler).serve_forever()
