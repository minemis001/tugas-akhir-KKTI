"""Pencatatan spesifikasi perangkat dan versi pustaka (untuk results/device_specs.txt)."""
from __future__ import annotations

import os
import platform
import subprocess
import sys
import time
from datetime import datetime

from config import KdfParams


def _cpu_name() -> str:
    try:
        if sys.platform.startswith("win"):
            import winreg
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                 r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
            return winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
        if sys.platform == "darwin":
            return subprocess.check_output(["sysctl", "-n", "machdep.cpu.brand_string"], text=True).strip()
        with open("/proc/cpuinfo", encoding="utf-8") as fh:
            for line in fh:
                if line.lower().startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except Exception:
        pass
    return platform.processor() or "tidak diketahui"


def _ram_gib() -> str:
    try:
        import psutil
        return f"{psutil.virtual_memory().total / 2**30:.1f} GiB"
    except Exception:
        return "tidak diketahui (pasang psutil)"


def _version(module_name: str, attr: str = "__version__") -> str:
    try:
        from importlib.metadata import version
        return version(module_name)
    except Exception:
        return "tidak terpasang"


def _openssl() -> str:
    try:
        from cryptography.hazmat.backends.openssl.backend import backend
        return backend.openssl_version_text()
    except Exception:
        import ssl
        return ssl.OPENSSL_VERSION


def _argon2_time(params: KdfParams, repeats: int = 3) -> float:
    from crypto_core import derive_key, new_salt
    times = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        derive_key("passphrase-pengukuran-waktu", new_salt(), 32, params)
        times.append(time.perf_counter() - t0)
    return sum(times) / len(times)


def collect_specs(params: KdfParams) -> str:
    lines = [
        "Spesifikasi perangkat dan lingkungan uji",
        f"Waktu pencatatan     : {datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"OS                   : {platform.platform()}",
        f"CPU                  : {_cpu_name()}",
        f"Jumlah core logis    : {os.cpu_count()}",
        f"RAM                  : {_ram_gib()}",
        f"Python               : {platform.python_version()} ({platform.python_implementation()})",
        f"cryptography         : {_version('cryptography')}",
        f"OpenSSL (cryptography): {_openssl()}",
        f"argon2-cffi          : {_version('argon2-cffi')}",
        "Ascon-AEAD128        : src/vendor/ascon.py (Python murni, referensi pyascon)",
        f"matplotlib           : {_version('matplotlib')}",
        f"Argon2id             : t={params.time_cost}, m={params.memory_cost_kib} KiB, p={params.parallelism}",
        f"Waktu Argon2id (rata-rata 3x): {_argon2_time(params) * 1000:.1f} ms",
    ]
    return "\n".join(lines) + "\n"
