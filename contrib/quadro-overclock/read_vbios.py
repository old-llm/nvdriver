#!/usr/bin/env python3
"""read_vbios.py PCI_ADDRESS OUTPUT: saves the 1 MiB VBIOS of a Turing card. Reads only. Needs root and no driver bound to the card."""
import mmap
import os
import struct
import sys

if len(sys.argv) != 3:
    sys.exit(__doc__)
device = f"/sys/bus/pci/devices/{sys.argv[1]}"
if not os.path.exists(device):
    sys.exit(f"{sys.argv[1]}: no such PCI device (format: 0000:01:00.0)")
if os.path.exists(device + "/driver"):
    sys.exit("A driver is bound to the card. Unload the NVIDIA modules first.")
with open(device + "/enable") as f:
    was_enabled = f.read().strip() != "0"
if not was_enabled:
    with open(device + "/enable", "w") as f:
        f.write("1")
try:
    fd = os.open(device + "/resource0", os.O_RDONLY | os.O_SYNC)
    bar = mmap.mmap(fd, 0x400000, mmap.MAP_SHARED, mmap.PROT_READ)

    def read():
        return b"".join(struct.pack("<I", struct.unpack_from("<I", bar, 0x300000 + o)[0]) for o in range(0, 0x100000, 4))

    first, second = read(), read()
    if first != second or first[:2] != b"\x55\xaa":
        sys.exit("The VBIOS could not be read reliably; nothing was saved.")
    with open(sys.argv[2], "xb") as f:
        f.write(first)
    print(f"saved {len(first)} bytes to {sys.argv[2]}")
finally:
    if not was_enabled:
        try:
            with open(device + "/enable", "w") as f:
                f.write("0")
        except OSError:
            pass
