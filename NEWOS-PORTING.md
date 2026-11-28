# NEWOS glibc port — status and acceptance plan

**Status: NOT PORTED.** This file records the first compatibility audit for the proposed port. No glibc build, target configuration, runtime test, or NEWOS boot test has been completed by this change.

## First code milestone: target triplet recognition

`newos*` is now accepted by `scripts/config.sub`, which allows glibc's build tooling to normalize names such as `x86_64-newos` to `x86_64-pc-newos`. This was tested with the checked-in `config.sub` for `x86_64-newos`, `x86_64-unknown-newos`, and `i686-newos`.

This was only target-name plumbing. A subsequent configure-discovery milestone now selects an explicit x86_64 NEWOS sysdeps path; see below. No full glibc configure, compilation, libc artifact, runtime test, or NEWOS boot test has been completed.

## Repositories and audited revisions

- glibc working fork: `https://github.com/CRISTOP-bot/glibc`
- GitHub source mirror used to create the fork: `https://github.com/bminor/glibc` (`master` at `04e750e75b73957cf1c791535a3f4319534a52fc`). The GitHub mirror identifies itself as unofficial and is archived; verify/sync against the canonical Sourceware repository before basing long-lived port patches on this snapshot.
- NEWOS: `CRISTOP-bot/NEWOS`, `main` at `226a15538563a85a0284ad40bffc85bd33fcb99d`
- Kernel: `CRISTOP-bot/NEWOS-kernel`, `main` at `059a2b126d1dd9b880aac210d6ebba3d398fafdd`
- Ports integration repository: `CRISTOP-bot/NEWOS-ports`, `main` at `324b6b81d1023fcd5be6cdceb0c93a4e3b4a25a8`

The observations below are tied to those revisions and must be rechecked when the ABI changes.

## Verified starting point

- NEWOS is currently x86_64. Its user/kernel interface has a Linux-numbered syscall compatibility subset plus NEWOS-specific calls.
- The kernel can load static `ET_EXEC` ELF64 images. It rejects `ET_DYN`, PIE, shared objects, and images with `PT_INTERP`; it has no dynamic loader or shared-object relocation support.
- The ABI documentation says `fork` and `execve` are not implemented. `kill` does not deliver normal signals, and signal setup is mostly a no-op.
- The syscall set includes file I/O, pipes, `mmap`, `munmap`, `mprotect`, `brk`, clocks, `arch_prctl`, and `set_tid_address`, but several semantics are documented as subsets. Most errors on the Linux-compatibility path are currently reported as generic `-1`, rather than reliable negative errno values.
- The native NEWOS userland uses a freestanding syscall/helper library, not glibc. Existing Linux-userland compatibility examples are static musl binaries; these do not demonstrate a glibc port.
- `NEWOS-ports` is the integration location for port assets and staged packages. Its README explicitly distinguishes a pinned source integration from a runnable port.

## Blocking work before a usable glibc

1. **Freeze a libc ABI contract.** Specify syscall numbers, argument/return conventions, errno mapping, fd semantics, `stat`/directory layouts, terminal behavior, and time structures. Reconcile documentation that describes both generic `-1` and negative errno returns.
2. **Finish and test process semantics.** glibc programs and utilities expect a coherent process lifecycle. Implement and test `execve` and `fork` (or define and validate a compatible spawn/exec model), wait semantics, process groups, and delivered signals; do not paper over missing calls with success-returning stubs.
3. **Implement threads and TLS.** `arch_prctl`/`set_tid_address` alone do not provide POSIX threads. Define thread creation, thread exit, synchronization primitives such as futex-equivalent behavior, per-thread TLS/TCB, and cancellation/signal interactions; add kernel tests first.
4. **Build a static-only first milestone.** Add a genuine glibc target/sysdeps port and the required startup objects, syscall wrappers, errno handling, and static linking rules. The first acceptance target is a static x86_64 C program that NEWOS can load and run—not a fake libc shim or a host executable.
5. **Add dynamic linking only as a separate milestone.** Implement `ET_DYN` loading, `PT_INTERP`, relocation handling, and the glibc runtime loader (`ld.so`) in the kernel/userland contract before claiming shared-library or PIE support.

## Proposed implementation sequence

- [ ] Record a reproducible upstream glibc revision and preserve all upstream copyright/license notices.
- [ ] Agree on and document NEWOS syscall errno and POSIX data-layout contracts; add ABI conformance tests.
- [ ] Implement missing kernel prerequisites and test them in the kernel/NEWOS repositories.
- [ ] Add the glibc target configuration and `sysdeps/newos` port layer; build libc and CRT objects with a real x86_64 cross-toolchain.
- [ ] Link and run static smoke tests on NEWOS: startup/exit, errno, file I/O, allocation, clock, and environment/argument handling.
- [ ] Add process, signal, pthread/TLS, and dynamic-loader milestones only after their contracts pass tests.
- [ ] Integrate the tested source pin and package recipe in `NEWOS-ports`; verify the actual NEWOS package/build and boot path.

## Acceptance rule

A configure/build success on the host is not a port. Do not mark a milestone complete until its target binary is produced with the NEWOS toolchain and the corresponding behavior is exercised in NEWOS. Keep host-only tests, static-link tests, and QEMU boot/runtime tests reported separately.

## Configure discovery milestone

`sysdeps/newos/preconfigure` now selects `base_os=unix/sysv` and enables the configure platform gate only for x86_64 NEWOS. That lets the normal sysdeps resolver discover `sysdeps/unix/sysv/newos`; it does not imply the sysdeps are implemented or that `configure` completes. `scripts/test-newos-configure.py` checks triplet normalization, the preconfigure decisions, and required path presence. It is a smoke test, not a glibc configure/build/runtime test.

The x86_64 `arch-syscall.h` number map is derived from the NEWOS kernel ABI pinned by the NEWOS superproject. It deliberately omits calls whose signatures or behavior do not match Linux, including nanosleep, fork/execve, signal delivery, and POSIX sockets. Even for the Linux-numbered subset, the current kernel syscall layer returns generic `-1` for most failures rather than a specific negative errno. Correct errno behavior is a blocker for a reliable glibc port; the number map alone is not a working syscall layer.


## x86_64 syscall entry milestone

The branch now contains `sysdeps/unix/sysv/newos/x86_64/sysdep.h`, `sysdep.S`, `syscall.S`, and an explicit `arch-syscall.h` table. The low-level path uses NEWOS `int $0x80`, the documented register order (`rax` number; `rdi`, `rsi`, `rdx`, `r10`, `r8`, `r9` arguments), and the kernel's negative-return error check. An initial audit checked 53 compatible-number candidates against the kernel header; the active header was then narrowed to a reviewed allowlist because glibc can generate generic wrappers whenever `__NR_*` macros are visible. The allowlist now contains eleven calls: `read`, `write`, `open`, `close`, `getpid`, `arch_prctl`, `mmap`, `mprotect`, `munmap`, `exit_group`, and `brk`. `arch_prctl` supports initial FS-base setup only, not POSIX threads; the VM calls cover only the kernel's anonymous mapping subset. The low-level errno trampoline follows glibc's negative-errno convention; because NEWOS still collapses most failures to `-1`, those failures will currently appear as `EPERM`. That is explicitly a kernel ABI blocker, not solved by this glibc code.

Those earlier smoke commits checked target naming and syscall-source shape only. Later CI, detailed below, ran glibc configure, generated syscall rules, and assembled the generated wrapper objects with host tools. It has not built a complete libc or run anything in NEWOS.

## Current blockers and next milestones

- The generic Unix syscall wrapper list must be reconciled with the exact NEWOS call surface; unsupported operations need deliberate `ENOSYS` stubs, not Linux number assumptions.
- The kernel issue [NEWOS-kernel #3](https://github.com/CRISTOP-bot/NEWOS-kernel/issues/3) records the required specific negative-errno contract.
- glibc still needs errno headers, startup/CRT integration, a supported syscall-wrapper set, and actual build-system integration. The current sysdeps directories include scope notes and low-level syscall code only.
- The kernel lacks fork/execve, delivered signals, POSIX threads, file-backed mmap, and dynamic loading. A fully functional glibc port cannot be claimed until its required process/thread ABI is implemented or a genuinely supported static-only scope is proven.
- No local compiler, Make, Autoconf, or Git is available in this workspace. No glibc configure/build or NEWOS runtime test has been run here.


## Preventing accidental generic syscall exposure

The first ABI audit found 53 candidates with matching numbers, but matching numbers alone do not prove data-layout or error-semantics compatibility. Because glibc can generate stubs from generic `sysdeps/unix/syscalls.list` when `__NR_*` names exist, `arch-syscall.h` now exports only names in the eleven-call reviewed wrapper allowlist. This intentionally defers all other numbers until their wrappers and layouts are implemented. CI checks the active macro set equals that allowlist.


## ABI-note and generated-wrapper build milestones

Added `abi-tags` entry `.*-.*-newos.* 6 0.0.0` so glibc can generate the startup ELF ABI note; tag 6 is NEWOS's private OS identifier after the six tags present in the audited upstream table. This is metadata for ELF notes, not proof the kernel interprets or validates this note. The existing `shlib-versions` file declares glibc's libc/libm ABI SONAME numbers for internal build metadata only; no shared-library or dynamic-loader support is claimed.

A CI run completed actual glibc `configure` and generated `build-newos/sysd-syscalls`. The generated list includes `arch_prctl=158`, `brk=12`, `close=3`, `exit_group=231`, `getpid=39`, `mmap=9`, `mprotect=10`, `munmap=11`, `open=2`, `read=0`, and `write=1`, matching the allowlist. CI assembles eleven `.o` wrapper stubs reconstructed from glibc-generated `sysd-syscalls`; `objdump` confirms each contains `int $0x80`, and `nm` confirms the expected symbols. This is a host-compiler assembler smoke test only, not a libc archive build or NEWOS runtime test.

A `make all` attempt reached `csu` and failed while generating TLS/rtld offsets: glibc expects `struct pthread`, `pthread_mutex_t`, and thread runtime support that NEWOS does not provide. This is an actual blocker, not a passing build. CI uses host `gcc`, not an `x86_64-elf` NEWOS cross compiler, and has not produced a target binary or run NEWOS.


## `arch_prctl`, memory, process-exit wrappers and latest CI

Added syscall number 158 and a non-cancellable generic `arch_prctl(int, unsigned long)` wrapper. NEWOS kernel ABI implements FS-base get/set, which glibc x86_64 uses when initializing its initial thread pointer. This makes low-level FS setup available; it does not add thread creation, pthread synchronization, per-thread errno, or cancellation.

`mmap`, `mprotect`, and `munmap` wrappers use glibc generic signatures and match NEWOS's anonymous-map subset; file-backed mappings remain unsupported. `exit_group=231` and a NEWOS-specific `_exit.c` route `_exit`/`_Exit` through the kernel process-exit syscall, with a nonreturning fallback if the syscall unexpectedly returns. `brk=12` is exposed as the raw syscall used by a NEWOS `brk_call.h`; the `brk.c` wrapper updates `__curbrk`, compares the kernel-returned break with the request, and sets `ENOMEM` if NEWOS kept the old break. That logic matches the kernel contract in source, but has not passed a compiled libc or runtime test.

The latest successful CI at `fc619f044c24f54ecf04cee7a6f8b1f46cc6d896` ran configure for `x86_64-pc-newos`, generated `sysd-syscalls`, reconstructed ten stub sources directly from that output, assembled them, verified the `int $0x80` opcode and symbol tables, and checked the exact object count. The later CI run at `46202261443` also passed with the eleven-wrapper allowlist including `brk`. These remain assembler smoke tests using host GCC; full `make all` failed at TLS/rtld offsets as described above, and the standalone `_exit.c` Make attempt failed on glibc recursive-build prerequisites before compiling it.


## `brk` wrapper

Added syscall 12 and its reviewed wrapper signature, plus `brk_call.h` and a NEWOS `brk.c`. The kernel returns its current break on a rejected request rather than a negative errno; the libc wrapper treats a returned break below the requested address as failure and sets `ENOMEM`. The committed test asserts this contract in source and validates the syscall number/signature. CI currently verifies the generated assembler stub for `brk`, not the C wrapper compilation, heap expansion, allocator behavior, or runtime error handling.
