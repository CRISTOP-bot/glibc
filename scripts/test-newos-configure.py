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
exit_source = (root / "sysdeps/unix/sysv/newos/_exit.c").read_text()
brk_source = (root / "sysdeps/unix/sysv/newos/brk.c").read_text()
brk_call = (root / "sysdeps/unix/sysv/newos/brk_call.h").read_text()
assert "__brk_call (addr)" in brk_source
assert "__set_errno (ENOMEM)" in brk_source
assert "INTERNAL_SYSCALL_CALL (brk, addr)" in brk_call
assert "INLINE_SYSCALL_CALL (exit_group, status)" in exit_source
assert "weak_alias (_exit, _Exit)" in exit_source
arch_dir = root / "sysdeps/unix/sysv/newos/x86_64"
assert (arch_dir / "arch-syscall.h").is_file()
sysdep = (arch_dir / "sysdep.h").read_text()
sysdep_asm = (arch_dir / "sysdep.S").read_text()
syscall_asm = (arch_dir / "syscall.S").read_text()
assert "int $0x80" in sysdep and '"int $0x80\\n\\t"' in sysdep
assert '#define REGISTERS_CLOBBERED_BY_SYSCALL "cc"' in sysdep
assert "DOARGS_4 movq %rcx, %r10" in sysdep
assert "cmpq $-4095, %rax" in sysdep and "jae SYSCALL_ERROR_LABEL" in sysdep
assert "int $0x80" in syscall_asm and "movq %r8, %r10" in syscall_asm
assert "neg %RAX_LP" in sysdep_asm
assert "syscall;" not in sysdep and '"syscall\\n' not in sysdep

# Keep generated syscall wrappers restricted to calls with a verified number
# and generic ABI signature.  These rows follow glibc's syscalls.list format.
rows = []
for line in (arch_dir / "syscalls.list").read_text().splitlines():
    line = line.split("#", 1)[0].strip()
    if line:
        rows.append(line.split())
expected = {"arch_prctl": "arch_prctl", "brk": "brk", "close": "close",
            "clock_gettime": "clock_gettime", "exit_group": "exit_group",
            "getegid": "getegid", "geteuid": "geteuid", "getgid": "getgid",
            "getpid": "getpid", "gettimeofday": "gettimeofday", "getuid": "getuid",
            "lseek": "lseek", "mmap": "mmap", "mprotect": "mprotect",
            "munmap": "munmap", "open": "open", "read": "read", "readv": "readv",
            "write": "write", "writev": "writev"}
assert {row[0]: row[2] for row in rows} == expected
expected_args = {"arch_prctl": "i:ii", "brk": "i:U", "close": "i:i",
                 "clock_gettime": "i:ip", "exit_group": "i:i", "getegid": "Ei:",
                 "geteuid": "Ei:", "getgid": "Ei:", "getpid": "Ei:",
                 "gettimeofday": "i:pp", "getuid": "Ei:", "lseek": "i:iii",
                 "mmap": "b:aUiiii", "mprotect": "i:aUi", "munmap": "i:aU",
                 "open": "i:siv", "read": "i:ibU", "readv": "i:ipi",
                 "write": "i:ibU", "writev": "i:ipi"}
assert {row[0]: row[3] for row in rows} == expected_args
assert not any(row[3].startswith("C") for row in rows), \
    "thread cancellation is not supported by the current NEWOS ABI"
import re
numbers = dict((name, int(number)) for name, number in
               re.findall(r"^#define\s+__NR_(\w+)\s+(\d+)",
                          (arch_dir / "arch-syscall.h").read_text(), re.M))
assert all(row[2] in numbers for row in rows)
assert numbers == {"read": 0, "write": 1, "open": 2, "close": 3,
                   "brk": 12, "lseek": 8, "mmap": 9, "mprotect": 10, "munmap": 11,
                   "readv": 19, "writev": 20,
                   "exit_group": 231, "gettimeofday": 96, "clock_gettime": 228,
                   "getpid": 39, "getuid": 102, "getgid": 104, "geteuid": 107,
                   "getegid": 108, "arch_prctl": 158}, \
    "unreviewed syscall became visible to generic wrappers"
abi_tags = []
for line in (root / "abi-tags").read_text().splitlines():
    fields = line.split("#", 1)[0].split()
    if fields:
        abi_tags.append(fields)
newos_abi = next((fields for fields in abi_tags
                  if fields[0] == ".*newos.*"), None)
assert newos_abi == [".*newos.*", "6", "0.0.0"]
assert subprocess.check_output(["expr", "x86_64-pc-newos", ":", newos_abi[0]],
                               text=True).strip() == "15"
errno_header = (root / "sysdeps/unix/sysv/newos/bits/errno.h").read_text()
errno_values = dict((name, int(value)) for name, value in
                    re.findall(r"^#define\s+(E[A-Z0-9_]+)\s+(\d+)\s*$",
                               errno_header, re.M))
for name, value in {"EPERM": 1, "ENOENT": 2, "EINTR": 4, "EIO": 5,
                    "EBADF": 9, "EAGAIN": 11, "ENOMEM": 12,
                    "EFAULT": 14, "EINVAL": 22, "ERANGE": 34,
                    "ENOSYS": 38, "EILSEQ": 84, "ECANCELED": 125}.items():
    assert errno_values.get(name) == value, (name, errno_values.get(name))
assert "#define EWOULDBLOCK EAGAIN" in errno_header
configure = (root / "configure").read_text(errors="replace")
assert 'ls -d $srcdir/sysdeps/*/preconfigure' in configure
print("NEWOS target/syscall source smoke test: PASS (configure/build/runtime not tested)")
