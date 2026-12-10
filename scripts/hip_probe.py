"""Isolate basic AMD HIP operations in one short-lived process per stage."""

from __future__ import annotations

import argparse
import ctypes
import os
import sys


def loaded_runtime_modules() -> list[str]:
    """Return paths for loaded HIP/ROCm DLLs on Windows using PSAPI."""
    if os.name != "nt":
        return []

    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    psapi.EnumProcessModulesEx.argtypes = (
        wintypes.HANDLE,
        ctypes.POINTER(wintypes.HMODULE),
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
        wintypes.DWORD,
    )
    psapi.EnumProcessModulesEx.restype = wintypes.BOOL
    psapi.GetModuleFileNameExW.argtypes = (
        wintypes.HANDLE,
        wintypes.HMODULE,
        wintypes.LPWSTR,
        wintypes.DWORD,
    )
    psapi.GetModuleFileNameExW.restype = wintypes.DWORD
    process = kernel32.GetCurrentProcess()
    modules = (wintypes.HMODULE * 4096)()
    needed = wintypes.DWORD()
    ok = psapi.EnumProcessModulesEx(
        process,
        modules,
        ctypes.sizeof(modules),
        ctypes.byref(needed),
        0x03,  # LIST_MODULES_ALL
    )
    if not ok:
        raise ctypes.WinError(ctypes.get_last_error())

    count = min(needed.value // ctypes.sizeof(wintypes.HMODULE), len(modules))
    paths: list[str] = []
    for module in modules[:count]:
        buffer = ctypes.create_unicode_buffer(32768)
        length = psapi.GetModuleFileNameExW(process, module, buffer, len(buffer))
        if length:
            path = buffer.value
            name = os.path.basename(path).lower()
            if any(token in name for token in ("hip", "hsa", "rocm", "comgr", "miopen")):
                paths.append(path)
    return sorted(set(paths), key=str.lower)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "stage",
        choices=("enumerate", "allocate", "h2d", "kernel", "synchronize", "d2h", "repeat"),
    )
    stage = parser.parse_args().stage

    print(f"STAGE={stage}", flush=True)
    print(f"PYTHON={sys.executable}", flush=True)
    for key in sorted(os.environ):
        if any(token in key.upper() for token in ("HIP", "ROCM", "HSA", "CUDA")):
            print(f"ENV {key}={os.environ[key]}", flush=True)

    import torch

    print(f"TORCH={torch.__version__} HIP={torch.version.hip}", flush=True)
    available = torch.cuda.is_available()
    print(f"CUDA_API_AVAILABLE={available}", flush=True)
    count = torch.cuda.device_count()
    print(f"DEVICE_COUNT={count}", flush=True)
    for index in range(count):
        print(f"DEVICE_{index}={torch.cuda.get_device_name(index)}", flush=True)
    print("LOADED_RUNTIME_DLLS_BEGIN", flush=True)
    for path in loaded_runtime_modules():
        print(f"DLL={path}", flush=True)
    print("LOADED_RUNTIME_DLLS_END", flush=True)

    if not available or count == 0:
        print("FAIL: no HIP device enumerated", flush=True)
        return 2
    device = torch.device("cuda:0")

    if stage == "enumerate":
        print("PASS: enumeration only", flush=True)
        return 0

    if stage == "repeat":
        values = torch.arange(512, dtype=torch.float32, device=device)
        expected = 0
        for iteration in range(1, 21):
            values = values + 1
            torch.cuda.synchronize(device)
            result = values.cpu()
            expected += 1
            if result[0].item() != expected or result[-1].item() != 511 + expected:
                raise RuntimeError(f"unexpected result after iteration {iteration}")
            print(f"ITERATION={iteration} CHECKSUM={result.sum().item():g}", flush=True)
        print("PASS: 20 repeated GPU add/sync/readback iterations", flush=True)
        return 0

    if stage == "allocate":
        destination = torch.empty((16,), dtype=torch.float32, device=device)
        print(f"ALLOCATED_DEVICE_TENSOR ptr={destination.data_ptr()}", flush=True)
        print("PASS: allocation call returned", flush=True)
        return 0

    if stage in ("h2d", "d2h"):
        source = torch.arange(16, dtype=torch.float32)
        destination = torch.empty_like(source, device=device)
        print("BEFORE_HOST_TO_DEVICE_COPY", flush=True)
        destination.copy_(source, non_blocking=False)
        print("AFTER_HOST_TO_DEVICE_COPY", flush=True)
        if stage == "h2d":
            torch.cuda.synchronize(device)
            print("PASS: host-to-device copy and synchronize", flush=True)
            return 0
        print("BEFORE_DEVICE_TO_HOST_COPY", flush=True)
        result = destination.cpu()
        print(f"AFTER_DEVICE_TO_HOST_COPY values={result.tolist()}", flush=True)
        print("PASS: host/device transfers", flush=True)
        return 0

    left = torch.empty((16,), dtype=torch.float32, device=device)
    right = torch.empty_like(left)
    left.copy_(torch.arange(16, dtype=torch.float32))
    right.copy_(torch.ones(16, dtype=torch.float32))
    print("BEFORE_KERNEL_ADD", flush=True)
    result = torch.add(left, right)
    print("AFTER_KERNEL_ADD", flush=True)

    if stage == "kernel":
        print("PASS: kernel launch call returned (completion not asserted)", flush=True)
        return 0

    print("BEFORE_DEVICE_SYNCHRONIZE", flush=True)
    torch.cuda.synchronize(device)
    print("AFTER_DEVICE_SYNCHRONIZE", flush=True)
    print(f"BEFORE_RESULT_READ values={result.cpu().tolist()}", flush=True)
    print("PASS: kernel, synchronization, and device-to-host read", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
