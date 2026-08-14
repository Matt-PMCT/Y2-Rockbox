.syntax unified
.thumb
.section .text.boot_feedback_v2, "ax", %progbits
.global boot_feedback_v2_patch
.type boot_feedback_v2_patch, %function

/* Make PC-relative branch encodings match their final V88 file offsets. */
.org 0x0836

/*
 * Fixed-size replacement for V88 LK offsets 0x0836..0x087b.
 *
 * The original range contains platform-init profiling calls, the verified
 * backlight call, the conditional fastboot notice, and the function epilogue.
 * The normal boot path has already rendered logo slot 0 before reaching here.
 * Preserve the backlight/fastboot behavior and epilogue while using the
 * profiling space for one 60 ms MT6323 vibrator pulse.
 */
.thumb_func
boot_feedback_v2_patch:
    /* Configure the Y2 vibrator rail for the board's verified 2.8 V value. */
    movw r0, #0x0544
    movs r1, #5
    movs r2, #7
    movs r3, #5
    /* bl 0x782c from final LK file offset 0x0840 */
    .hword 0xf006, 0xfff4

    /* Start the first haptic immediately before enabling the backlight. */
    movw r0, #0x0542
    movs r1, #1
    movs r2, #1
    movs r3, #15
    /* bl 0x782c from final LK file offset 0x084e */
    .hword 0xf006, 0xffed

    /* bl 0x117f0; bl 0x04a0 */
    .hword 0xf010, 0xffcd
    .hword 0xf7ff, 0xfe23

    movs r0, #60
    /* bl 0x8dac (mdelay); 0x8db0 is udelay */
    .hword 0xf008, 0xfaa6

    /* End the bounded pulse before leaving LK platform initialization. */
    movw r0, #0x0542
    movs r1, #0
    movs r2, #1
    movs r3, #15
    /* bl 0x782c from final LK file offset 0x086a */
    .hword 0xf006, 0xffdf

    add sp, #12
    pop.w {r4, r5, r6, r7, r8, r9, r10, r11, pc}

    /* The replacement range is exactly 70 bytes. */
    nop
    nop
    nop
    nop

.size boot_feedback_v2_patch, . - boot_feedback_v2_patch
