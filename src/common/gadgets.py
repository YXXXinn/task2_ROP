#!/usr/bin/env python3
"""Shared helpers: locate ROP gadgets with the ROPgadget CLI.

ROPgadget is the same tool used in class slides to search gadgets;
pwntools' built-in ROP scanner is unreliable with capstone 5.0.1 here.
"""
import os
import shutil
import subprocess
import sys

_LOCAL = os.path.join(os.path.dirname(sys.executable), "ROPgadget")
ROPGADGET = shutil.which("ROPgadget") or (_LOCAL if os.path.exists(_LOCAL) else "ROPgadget")


def find_gadgets(binary, required, only="pop|ret|syscall|mov|int", depth=8):
    """Return {name: address} for each entry in required.

    required: {name: [candidate gadget strings]}.
    Candidate strings are matched against normalized ROPgadget output,
    e.g. "pop rax ; ret".
    """
    out = subprocess.check_output(
        [ROPGADGET, "--binary", binary, "--only", only, "--depth", str(depth)],
        stderr=subprocess.DEVNULL,
        universal_newlines=True,
    )
    lines = [" ".join(line.split()) for line in out.splitlines() if line.startswith("0x")]
    found = {}
    for name, candidates in required.items():
        for candidate in candidates:
            for line in lines:
                if candidate in line:
                    found[name] = int(line.split(":", 1)[0], 16)
                    break
            if name in found:
                break
        if name not in found:
            raise RuntimeError("missing gadget: %s" % " / ".join(candidates))
    return found


def ret_gadget(binary, depth=10):
    """Return the address of any plain 'ret' gadget (for stack alignment)."""
    out = subprocess.check_output(
        [ROPGADGET, "--binary", binary, "--only", "ret", "--depth", str(depth)],
        stderr=subprocess.DEVNULL,
        universal_newlines=True,
    )
    for line in out.splitlines():
        if line.strip().endswith(":"):
            continue
        if " : ret" in line or " : ret " in line:
            return int(line.split(":", 1)[0], 16)
    raise RuntimeError("no ret gadget")


def plt_addr(binary, name):
    """Return the PLT stub address for a symbol, via objdump.

    pwntools' ELF.plt fails on this toolchain (unicorn UC_ERR_ARG).
    """
    out = subprocess.check_output(["objdump", "-d", binary], universal_newlines=True)
    marker = "<%s@plt>:" % name
    for line in out.splitlines():
        if marker in line:
            return int(line.split(":")[0].split()[0], 16)
    raise RuntimeError("no %s@plt in %s" % (name, binary))