# P14 V8 Physical Test Handoff

Status: **physically passed; approved and merged**

Branch: `beta2/01-boot-feedback-presentation-final`

Source commit: `e6e78426c5fc463f583612c57e7e8ccf518248b0`

Rockbox submodule commit: `4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab`

Candidate SHA-256:
`3FEB37A830A10B9677145B4282415F46A5017F475D69A6629E7848D0BE91E689`

Offline evidence:

- two complete post-source-commit builds are byte-identical;
- focused artifact validation passes `27/27`;
- state-preserving guarded-writer validation passes `7/7`;
- accepted Integrity V3 evidence remains `20/20` at exact baseline SHA-256
  `0E800FDBC28231DBF3DEA3B64580CD3799B03CE290396EB7B8098D21F3E9F35C`;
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
3. A complete Rockbox title is visibly readable for approximately one second.
4. Clean, responsive Rockbox root replaces the title before 30 seconds.
5. No title pixels remain in the root screen.
6. Exactly one final haptic occurs as Rockbox root becomes ready: two total.
7. Short-Power sleep/wake and automatic timeout sleep both work.
8. Existing theme, database, date/time, haptic selection, and media remain.

After the run, return the SD card for the V8 route and presentation logs before
accepting or rejecting the gate.

## Physical result

Passed on 2026-08-29 using the exact candidate above.

- First visible SPYCE: 2.9 seconds.
- Animation begins: 10.8 seconds.
- Complete Rockbox title: 25.8–27.9 seconds.
- Clean responsive Rockbox root: 28.0 seconds.
- No dim, black gap, freeze, restart, artifact, or title contamination.
- Root navigation and two short-Power sleep/wake cycles pass.
- SD logs authenticate the title-to-root path, record the one-shot final
  haptic and no rapid failure, and confirm preserved user state.

The title remains visible for about 2.1 seconds rather than exactly one second.
The project owner accepted that readable dwell because the presentation is
clean and the root remains inside the hard 30-second limit.
