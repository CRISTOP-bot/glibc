#!/usr/bin/env python3
"""Smoke-test NEWOS target naming and configure pre-hook (not a glibc build)."""
from pathlib import Path
import os
import subprocess

root = Path(__file__).resolve().parents[1]
config_sub = root / "scripts/config.sub"
preconfigure = root / "sysdeps/newos/preconfigure"

for target, expected in (
    ("x86_64-newos", "x86_64-pc-newos"),
    ("x86_64-unknown-newos", "x86_64-unknown-newos"),
    ("i686-newos", "i686-pc-newos"),
):
    actual = subprocess.check_output(["sh", str(config_sub), target], text=True).strip()
    assert actual == expected, (target, actual, expected)

bad = subprocess.run(["sh", str(config_sub), "x86_64-notanewos"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
assert bad.returncode != 0, "config.sub accepted an unknown OS"

for machine, os_name, expected in (
    ("x86_64", "newos", "unix/sysv|yes"),
    ("i686", "newos", "unix/sysv|no"),
    ("x86_64", "linux", "|no"),
):
    env = os.environ.copy()
    env.update(machine=machine, os=os_name, base_os="", libc_config_ok="no")
    script = '. "$1"; printf "%s|%s\\n" "$base_os" "$libc_config_ok"'
    actual = subprocess.check_output(["sh", "-c", script, "test", str(preconfigure)],
                                     env=env, text=True).strip()
    assert actual == expected, (machine, os_name, actual, expected)

assert (root / "sysdeps/unix/sysv/newos/README").is_file()
assert (root / "sysdeps/unix/sysv/newos/x86_64/arch-syscall.h").is_file()
configure = (root / "configure").read_text(errors="replace")
assert 'ls -d $srcdir/sysdeps/*/preconfigure' in configure
print("NEWOS target config smoke test: PASS (configure/build/runtime not tested)")
