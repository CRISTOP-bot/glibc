/* The public syscall (number, arg1, ..., arg6) entry point.  */
#include <sysdep.h>

        .text
ENTRY (syscall)
        movq %rdi, %rax          /* syscall number */
        movq %rsi, %rdi          /* arg1 */
        movq %rdx, %rsi          /* arg2 */
        movq %rcx, %rdx          /* arg3 */
        movq %r8, %r10           /* arg4 */
        movq %r9, %r8            /* arg5 */
        movq 8(%rsp), %r9        /* arg6 */
        int $0x80
        cmpq $-4095, %rax
        jae SYSCALL_ERROR_LABEL
        ret
PSEUDO_END (syscall)
