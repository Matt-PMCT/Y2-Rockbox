# P20 Beta V2.5 FM V8 — Physical-Test Handoff

Date: 2026-09-08 (Australia/Sydney)

Status: **READY FOR GUARDED MAC PHYSICAL TEST**

Publication: **BLOCKED**

## Purpose

Beta V2.5 keeps the accepted Beta V2 Rockbox experience, replaces the Stock
side with official FM-capable Stock 3.2.0, and adds only the Rockbox-to-Stock FM
Radio gate. V8 is a corrective candidate produced after the V7 physical test
showed that selecting FM briefly opened Stock and then returned to Rockbox.

## V7 physical failure and confirmed cause

V7 did not fail because the signed Stock FM application was missing. Live ADB
diagnosis proved that the exact Stock FM activity could launch and remain open.
Two integration faults prevented it from working through Rockbox:

1. The init-side route broker did not export Stock 3.2.0's `BOOTCLASSPATH` and
   `BOOTCLASSPATH_EX`. Android content-provider clients aborted with exit 134,
   so the automatic FM mailbox was not serviced.
2. While USB was connected for diagnosis, the inherited Stock-suppression guard
   immediately force-stopped `com.innioasis.y2` after FM launched.

V7 also selected the Stock 3.2.0 LK and logo. That caused the Innioasis-first
boot presentation and removed the accepted Beta V2 first-sign-of-life behavior.

## V8 corrections

- The init broker and presentation guard export the exact Stock 3.2.0 Android
  runtime class paths before using framework clients.
- Every broker `content` invocation is bounded. Timeout handling escalates from
  TERM to KILL and cannot enter an unbounded `wait`.
- The FM allowance is accepted only from a current-boot root-owned mode-0600
  session file naming the exact Stock FM component.
- A completed launch is accepted only while the exact FM activity is visible in
  Android's `mFocusedActivity` record. Stale history and component-name suffixes
  do not count. A missing task, wrong boot/component, malformed file, wrong
  owner/mode, expired intent or cleaned session fails closed.
- Launch-intent request IDs are canonical positive decimal values and are valid
  for no more than 15 seconds, covering the narrow launch race without granting
  a general Stock-package exception.
- The accepted Beta V2 LK and logo are restored byte-for-byte. Stock 3.2.0
  boot/recovery kernels and Stock-derived system remain in use.
- Root-side FM diagnostics are copied to mounted SD roots for post-test review.

## Exact V8 candidate

Package:

`build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-fm-stock-3.2.0-v8-TEST.zip`

- bytes: `361565983`
- SHA-256: `1c1bc384691d2bc8b4f910446738b7ad6d2a48ef1e77e06629c280c74cf342a2`
- Rockbox candidate commit: `6b8a338b2f60c80c05ca778fde405950e41c53e6`
- Rockbox parent commit: `e39601bb26a311f44d88029f787ed2eb14399d76`
- APK SHA-256: `3cd848bc3af38b48f048ed7f0ab5a22529914d3d89f5e209e507daaa5a55bf51`
- writer manifest SHA-256: `996a1f09469c2a9e933b18a3dbfcb88e5472a06cb40e5c69d5040badb79d1b7e`
- decoded Android SHA-256: `aa75d7783c7c9ebc982dc133f75c8a99b03658586c48ace3477d070474e65dff`
- offline writer binding SHA-256: `675e55afa7833436ba613d83c39e10c2e3e7bb836e9f0b46786d8f5d686ff58b`
- execution wrapper SHA-256: `4fd5e12791e95773f219c6f2d983737e5bce8bc99d9f3c8de598d57bee517f3d`
- accepted Beta V2 LK SHA-256: `bd001af26174188ab34bb908b5b99e2bc128aa71299905c27353c67bb84d9664`
- accepted Beta V2 LOGO SHA-256: `b1d37ff6c4b4868fe62fb97e662fba768699d0c27219e2199ee816bf643a1a2d`

Only this exact identity may proceed to the V8 physical test. V1 through V7 are
rejected development history and must not be flashed or published.

## Write and safety boundary

The writer enables exactly five EMMC_USER targets, in order:

1. UBOOT
2. BOOTIMG
3. RECOVERY
4. LOGO
5. ANDROID

PRELOADER, MBR, EBR1, EBR2, SEC_RO, CACHE, USRDATA and protected/stateful
payloads are absent. Before writing, the guard performs read-only MBR/EBR1/EBR2
identity probes. It then uses the accepted bounded Download Only behavior for
the five selected target ranges and reads back all five ranges completely.
Format All, Firmware Upgrade, whole-user erase, writes outside those five
ranges, automatic retry and publication remain blocked.

## Completed offline evidence

- package validator: PASS, 32 checks
- broker host simulation: PASS, 15/15
- USB/FM exception policy matrix: PASS, 14/14
- Python compilation: PASS
- shell syntax checks: PASS
- repository diff whitespace check: PASS
- guarded writer offline contract: PASS
- exact package/manifest/source transfer to Windows: hashes match
- final Windows exact-byte audit: PASS, 67/67; no required package changes
  (`WINDOWS_FM_V8_FINAL2_EXACT_AUDIT.md`, SHA-256
  `1c6ef818a81720c76ad1cc424dd06c62cfe2e09c57b6dedb8c7ba477ff82b328`)

No V8 firmware write has occurred. The physical-test entry gate is open; the
publication gate remains closed.

## Guarded execution

Working directory:

`/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees/P20-beta-v2-5-fm`

Offline gate:

```sh
../../y2-rbox-toolchains/innioasis-readback-venv/bin/python -B \
  00_tools/run_y2_beta_v25_fm_stock_v8_guarded_flash.py --offline
```

Physical execution, only after the final Windows audit passes:

```sh
../../y2-rbox-toolchains/innioasis-readback-venv/bin/python -B \
  00_tools/run_y2_beta_v25_fm_stock_v8_guarded_flash.py --execute
```

Stop at the live USB wait and request one operator action. Any process exit,
timeout, identity mismatch, unexpected target, probe/write/readback failure or
retry cancels connection authority.

## Physical qualification order

1. Ensure the SD card and wired headphones are in the Y2. Power the Y2 off and
   unplug USB.
2. Start the exact guarded writer. Connect the powered-off Y2 once, without
   pressing buttons, only at its live USB wait.
3. Require all table probes, five writes and five full readbacks to pass.
4. Unplug, press pinhole once, then cold boot normally.
5. Require accepted Beta V2 presentation: no Innioasis-first screen, expected
   first-sign-of-life feedback, no upper artifacts, and Rockbox root in about
   28 seconds.
6. Require screen timeout, Centre wake and Power sleep/wake.
7. Open FM Radio with headphones already inserted. Require the signed Stock FM
   screen to remain foreground, then scan/tune and confirm intelligible audio.
8. Test tuning, volume, headphone output and speaker output if Stock exposes it.
9. Back out once. Require clean Rockbox return and stopped FM audio. Repeat
   launch/tune/return three times with no overlay, audio or busy-state leak.
10. Remove headphones and launch FM. Require the no-antenna message while
    Rockbox remains stable; reconnect headphones and confirm FM works again.
11. Recheck Rockbox playback, pause, navigation, seeking, volume long-hold,
    Centre context menu, timeout and sleep/wake.
12. Test USB screen, USB on/off, clean Rockbox return and cable-unplug return.
13. Route to Stock and verify Stock UI plus Stock FM. Return to Rockbox.
14. Complete two clean cold boots and a normal shutdown.
15. Safely move the SD to the Mac and archive/review V8 boot, broker and FM logs.

## Current device state

The Y2 is running the failed V7 diagnostic candidate, connected to the Mac, with
the SD and headphones inserted. During diagnosis the in-memory USB suppression
guard was stopped and Stock FM was launched directly. A reboot restores the
guard. Before V8 flashing, exit FM if necessary, power the Y2 off normally and
unplug it. Do not connect it again until the guarded writer is visibly waiting.
