/* Change the data segment for NEWOS.  */
/* Copyright (C) 2026 Free Software Foundation, Inc.
   This file is part of the GNU C Library.

   The GNU C Library is free software; you can redistribute it and/or
   modify it under the terms of the GNU Lesser General Public
   License as published by the Free Software Foundation; either
   version 2.1 of the License, or (at your option) any later version.

   The GNU C Library is distributed in the hope that it will be useful,
   but WITHOUT ANY WARRANTY; without even the implied warranty of
   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
   Lesser General Public License for more details.

   You should have received a copy of the GNU Lesser General Public
   License along with the GNU C Library; if not, see
   <https://www.gnu.org/licenses/>.  */

#include <errno.h>
#include <unistd.h>
#include <sysdep.h>
#include <brk_call.h>

/* This must be initialized data because common symbols cannot have aliases.  */
void *__curbrk = NULL;

#if HAVE_INTERNAL_BRK_ADDR_SYMBOL
weak_alias (__curbrk, ___brk_addr)
#endif

int
__brk (void *addr)
{
  /* NEWOS returns the current break when a request is rejected.  Compare the
     returned value with the requested break as the Linux generic wrapper does.  */
  __curbrk = __brk_call (addr);
  if (__curbrk < addr)
    {
      __set_errno (ENOMEM);
      return -1;
    }

  return 0;
}
libc_hidden_def (__brk)
weak_alias (__brk, brk)
