/* NEWOS x86_64 syscall numbers enabled for the initial glibc wrapper set.
   Values verified against CRISTOP-bot/NEWOS-kernel include/abi/syscall_abi.h
   at 059a2b126d1dd9b880aac210d6ebba3d398fafdd.  Keep this list deliberately
   narrow: generic glibc syscalls.list files can generate wrappers whenever a
   __NR_* macro is visible.  Add each call only with a reviewed ABI wrapper.  */
#ifndef _NEWOS_X86_64_ARCH_SYSCALL_H
#define _NEWOS_X86_64_ARCH_SYSCALL_H 1

#define __NR_read   0
#define __NR_write  1
#define __NR_open   2
#define __NR_close  3
#define __NR_brk 12
#define __NR_lseek 8
#define __NR_mmap 9
#define __NR_readv 19
#define __NR_writev 20
#define __NR_exit_group 231
#define __NR_gettimeofday 96
#define __NR_clock_gettime 228
#define __NR_getuid 102
#define __NR_getgid 104
#define __NR_geteuid 107
#define __NR_getegid 108
#define __NR_mprotect 10
#define __NR_munmap 11
#define __NR_getpid 39
#define __NR_arch_prctl 158

#endif /* _NEWOS_X86_64_ARCH_SYSCALL_H */
