#!/usr/bin/env python3
"""set_offsets.py PCI_ADDRESS [CORE MEMORY]: shows the clock offsets and their allowed range, or sets them (needs root).
CORE is in MHz. MEMORY is in NVML units: 2200 raises clocks.mem by 1100 MHz."""
import ctypes
import sys

if len(sys.argv) not in (2, 4):
    sys.exit(__doc__)
nvml = ctypes.CDLL("libnvidia-ml.so.1")
nvml.nvmlErrorString.restype = ctypes.c_char_p


def check(code, what):
    if code:
        sys.exit(f"{what}: {nvml.nvmlErrorString(code).decode()}")


check(nvml.nvmlInit_v2(), "NVML")
card = ctypes.c_void_p()
check(nvml.nvmlDeviceGetHandleByPciBusId_v2(sys.argv[1].encode(), ctypes.byref(card)), sys.argv[1])
for name, kind, position in (("core", "Gpc", 2), ("memory", "Mem", 3)):
    low, high, now = ctypes.c_int(), ctypes.c_int(), ctypes.c_int()
    check(getattr(nvml, f"nvmlDeviceGet{kind}ClkMinMaxVfOffset")(card, ctypes.byref(low), ctypes.byref(high)), name + " range")
    if len(sys.argv) == 4:
        check(getattr(nvml, f"nvmlDeviceSet{kind}ClkVfOffset")(card, ctypes.c_int(int(sys.argv[position]))), "setting " + name)
    check(getattr(nvml, f"nvmlDeviceGet{kind}ClkVfOffset")(card, ctypes.byref(now)), name + " offset")
    print(f"{name}: offset {now.value}, allowed {low.value}..{high.value}")
