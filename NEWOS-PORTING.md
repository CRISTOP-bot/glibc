# NEWOS glibc port — status and acceptance plan

**Status: NOT PORTED.** This file records the first compatibility audit for the proposed port. No glibc build, target configuration, runtime test, or NEWOS boot test has been completed by this change.

## First code milestone: target triplet recognition

`newos*` is now accepted by `scripts/config.sub`, which allows glibc's build tooling to normalize names such as `x86_64-newos` to `x86_64-pc-newos`. This was tested with the checked-in `config.sub` for `x86_64-newos`, `x86_64-unknown-newos`, and `i686-newos`.

This is only target-name plumbing. glibc `configure` does not yet select a NEWOS sysdeps layer; no configuration, compilation, libc artifact, runtime test, or NEWOS boot test has been completed. The next code milestone must add an explicit `sysdeps/unix/sysv/newos` layer and prove its configure selection without borrowing Linux implementations that NEWOS does not provide.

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
