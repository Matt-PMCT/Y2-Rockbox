# P14 V7 Physical Test Handoff

Status: **hash-bound candidate ready; physical gate not yet passed**

Branch: `beta2/01-boot-feedback-presentation-final`

Candidate SHA-256:
`6D498BABA0AE5A80229C0772AE5EC586553BB02DFBB80228EAE4376F718A999A`

Offline evidence:

- two complete post-source-commit package builds were byte-identical;
- focused artifact validation passes `26/26`;
- state-preserving guarded-writer validation passes `7/7`;
- the writer is pre-authorized and does not require a confirmation phrase;
- no device was accessed during build or validation.

The writer flashes only `UBOOT`, `BOOTIMG`, `RECOVERY`, `LOGO`, and `ANDROID`.
It preserves preloader, partition tables, protected regions, cache, and
userdata, and performs a full readback of all five written targets.

## One no-button boot acceptance run

Record the cold boot from Power press until Rockbox root is responsive.

Pass only if all of these are true:

1. One initial haptic accompanies first visible life.
2. SPYCE animation stays at one brightness with no dim, black gap, freeze,
   restart, or upper-right artifact.
3. A complete Rockbox title appears for approximately one second.
4. Clean, responsive Rockbox root replaces the title before 30 seconds.
5. Exactly one final haptic occurs as Rockbox root becomes ready: two total.
6. Short-Power sleep/wake and automatic timeout sleep both work.
7. Existing theme, database, date/time, haptic selection, and media remain.

After the run, return the SD card for the V7 route and presentation logs before
accepting or rejecting the gate.
