/* NEWOS x86_64 syscall error helper.  NEWOS syscalls return -errno.  */
#include <sysdep.h>

#ifndef PIC

#undef CALL_MCOUNT
#define CALL_MCOUNT /* Do not clobber the error value in %rax.  */

        .text
ENTRY (__syscall_error)
        neg %RAX_LP

#define __syscall_error __syscall_error_1
#include <sysdeps/unix/x86_64/sysdep.S>

#endif /* !PIC */
