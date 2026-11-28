/* NEWOS x86_64 syscall numbers.
   Derived from CRISTOP-bot/NEWOS-kernel include/abi/syscall_abi.h at
   059a2b126d1dd9b880aac210d6ebba3d398fafdd.  This is a number map only;
   it does not promise Linux-equivalent semantics for every operation.  */
#ifndef _NEWOS_X86_64_ARCH_SYSCALL_H
#define _NEWOS_X86_64_ARCH_SYSCALL_H 1

#define __NR_read             0
#define __NR_write            1
#define __NR_open             2
#define __NR_close            3
#define __NR_stat             4
#define __NR_fstat            5
#define __NR_lstat            6
#define __NR_poll             7
#define __NR_lseek            8
#define __NR_mmap             9
#define __NR_mprotect         10
#define __NR_munmap           11
#define __NR_brk              12
#define __NR_ioctl            16
#define __NR_readv            19
#define __NR_writev           20
#define __NR_access           21
#define __NR_pipe             22
#define __NR_select           23
#define __NR_madvise          28
#define __NR_dup              32
#define __NR_dup2             33
#define __NR_getpid           39
#define __NR_exit             60
#define __NR_uname            63
#define __NR_fcntl            72
#define __NR_fsync            74
#define __NR_fdatasync        75
#define __NR_truncate         76
#define __NR_ftruncate        77
#define __NR_getcwd           79
#define __NR_chdir            80
#define __NR_rename           82
#define __NR_mkdir            83
#define __NR_unlink           87
#define __NR_readlink         89
#define __NR_chmod            90
#define __NR_fchmod           91
#define __NR_chown            92
#define __NR_fchown           93
#define __NR_umask            95
#define __NR_gettimeofday     96
#define __NR_times            100
#define __NR_getuid           102
#define __NR_getgid           104
#define __NR_geteuid          107
#define __NR_getegid          108
#define __NR_getppid          110
#define __NR_getdents64       217
#define __NR_clock_gettime    228
#define __NR_exit_group       231
#define __NR_newfstatat       262
#define __NR_pselect6         270

#endif /* _NEWOS_X86_64_ARCH_SYSCALL_H */
