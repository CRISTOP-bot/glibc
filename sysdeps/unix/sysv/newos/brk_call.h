/* Invoke the NEWOS brk syscall.  */
#ifndef _NEWOS_BRK_CALL_H
#define _NEWOS_BRK_CALL_H 1

static inline void *
__brk_call (void *addr)
{
  return (void *) INTERNAL_SYSCALL_CALL (brk, addr);
}

#endif /* _NEWOS_BRK_CALL_H */
