.syntax unified
.thumb
.global _start

_start:
    b.w target
    .space 0x7e
target:
    nop
