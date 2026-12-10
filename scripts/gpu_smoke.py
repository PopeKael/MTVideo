"""Minimal ROCm tensor check. This is not a ComfyUI image-generation test."""

import sys
import time

import torch


def main() -> int:
    print(f"PyTorch: {torch.__version__}", flush=True)
    print(f"HIP: {torch.version.hip}", flush=True)
    if torch.version.hip is None or not torch.cuda.is_available():
        print("FAIL: AMD GPU backend is unavailable; CPU fallback is not accepted.", flush=True)
        return 2

    device = torch.device("cuda:0")
    print(f"GPU: {torch.cuda.get_device_name(0)}", flush=True)
    started = time.perf_counter()
    left = torch.ones((32,), device=device)
    result = left + left
    torch.cuda.synchronize()
    elapsed = time.perf_counter() - started
    checksum = result.sum().item()
    if checksum != 64:
        print(f"FAIL: unexpected checksum {checksum}", flush=True)
        return 3

    print(f"GPU tensor check: PASS ({elapsed:.3f}s; checksum={checksum:g})", flush=True)
    try:
        print(f"Peak allocated: {torch.cuda.max_memory_allocated(device) / 1024**2:.1f} MiB", flush=True)
        print(f"Peak reserved: {torch.cuda.max_memory_reserved(device) / 1024**2:.1f} MiB", flush=True)
    except Exception as error:  # Some Windows ROCm releases do not expose allocator counters.
        print(f"Allocator peak counters unavailable: {type(error).__name__}: {error}", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"FAIL: {type(error).__name__}: {error}", flush=True)
        raise
