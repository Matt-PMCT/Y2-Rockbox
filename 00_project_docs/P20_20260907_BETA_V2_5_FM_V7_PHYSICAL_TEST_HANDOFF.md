# P20 Beta V2.5 FM V7 — Physical-Test Handoff

Date: 2026-09-07 (Australia/Sydney)

Status: **READY FOR GUARDED MAC PHYSICAL TEST**

Publication: **BLOCKED**

## Goal and inherited baseline

Beta V2.5 keeps the physically accepted Beta V2 Rockbox behavior, replaces the
Stock side with official FM-capable Stock 3.2.0, and adds only the narrow FM
Radio gate. The Stock 3.2.0 foundation was isolated first as Stage 1 V3 R2 and
passed complete physical boot, Rockbox, USB and Stock-routing qualification.

Accepted source parent:

`5073cc9d380f8d01016ace6dceea89e0684038c1`

FM candidate source:

`e39601bb26a311f44d88029f787ed2eb14399d76`

## Exact V7 candidate

Package:

`build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-fm-stock-3.2.0-v7-TEST.zip`

- bytes: `361551680`
- SHA-256: `6ffbf2ef286b2446b6218aa9d613054cf3e4cf3cff04b0221878e92e4f7fca4f`
- APK SHA-256: `9b3338a02bf750dd03592b8f91f43998a0c53272b795c6192361379f4e37df88`
- writer manifest SHA-256: `948d6219908e8ce97ee8123f80f44f9803be6faf24e67da399051fb08e7587d1`
- decoded Android SHA-256: `5cd8a58c8a1e5684bdfb0fac8e559481ca72af0fb263db81a9e69f537138c9b6`
- writer binding SHA-256: `928d94524ff5312ea1e0b6aba732a52554597e170124c46bf9f5cfcb19198e15`
- execution wrapper SHA-256: `c5148ca4099184c4755d7b770dfac12c1eba82312c3de28a3eb8845a2ce7968a`

The rebuild was byte-identical. This identity is local test material only.

## Exact write boundary

Only these EMMC_USER targets are enabled, in order:

1. UBOOT
2. BOOTIMG
3. RECOVERY
4. LOGO
5. ANDROID

PRELOADER, MBR, EBR1, EBR2, SEC_RO, CACHE, USRDATA and protected/stateful
payloads are absent. The guard performs read-only MBR/EBR1/EBR2 identity probes
before writing and complete readback of all five written ranges afterward.
Each selected destination partition is prepared by a bounded target-range erase
immediately before it is rewritten. This is the same Download Only behavior used
by the accepted Beta V2 writer. Format All, Firmware Upgrade, whole-user erase,
any erase/write outside the five selected ranges, automatic retry and publication
are blocked.

## FM design that reached V7

- Only `com.innioasis.y2/com.innioasis.y1.fm.FMMainActivity` is allowed.
- The signed Stock 3.2 FM app, launcher, audio HAL and FM libraries remain exact.
- Both app and root require a wired antenna; root rechecks immediately before
  launch.
- Requests are protocol-, boot- and request-ID bound and idempotent.
- A durable launch intent exists before the root launch side effect.
- Interrupted or uncertain launch/stop operations retain cleanup and fail closed.
- Stop uses a package-scoped Stock broadcast plus exact-process verification.
- Automatic cleanup is limited to three attempts per burst; only explicit
  activity-return or manual-launch recovery starts a later burst.
- Response polling and consumption are serialized and bound to their originating
  operation/request/boot tuple, making stale callbacks inert.
- The exact supported process-table layouts are validated. Target PID 0/1 and
  malformed rows fail closed; the normal non-target PID-1 init row remains valid.
- The no-headphones message is created and shown on Android's main looper, which
  is safe on the Y2's Android 4.4/API 19 runtime.
- FM processing remains optional and cannot gate existing Rockbox readiness;
  established USB cleanup runs first.

## Rejected iterations retained as history

V1 combined too many changes and failed first boot. Stage 1 then isolated and
qualified Stock 3.2. V2 through V6 were never accepted for release: independent
audits found replay, cleanup, process parsing, timing, callback-race and API-19
UI defects. Each was fixed under a new candidate identity. Do not flash any FM
candidate except the exact V7 hash above.

## Offline evidence

- deterministic package rebuild: PASS
- Mac package validator: 22 checks PASS
- host root-broker simulation: 12/12 PASS
- Java/API-19 build: PASS
- independent delegated V7 source/broker audit: PASS
- Windows V7 source audit: PASS (`5b7463d73654d9e0c8e483c8eac9ded3f822c3908be3806c602b07b793428790`)
- Windows package bytes, ZIP CRC/inventory, sparse-to-raw identity, table
  references and complete guard-chain hashes: PASS
- Windows bytecode audit: pinned updater bytecode and disassembly authenticated;
  probe/write/readback order, one-total-attempt Mac path, and five-target range
  containment confirmed
- Windows R1/R2: correctly rejected incomplete audit inputs
- Windows R3: rejected the over-broad phrase “no format” after identifying the
  expected five bounded target pre-erases; this was an audit-contract wording
  error, not candidate drift
- Windows corrected R4 package/guard audit: PASS; the exact candidate is accepted
  for the guarded Mac physical test
  (`build-intermediates/windows-fm-stage2-package-v7-r4/WINDOWS_FM_STAGE2_V7_PACKAGE_AUDIT_R4.md`,
  SHA-256 `aabfa1ae1ec85a4615bec33450cec3dd52089d7e006144528c8122d744b2af34`)
- physical FM test: not started

No device was accessed during V7 offline or Windows audit work.

## Guarded entry point

Pinned Python 3.10 runtime only:

```sh
cd '/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees/P20-beta-v2-5-fm'
../../y2-rbox-toolchains/innioasis-readback-venv/bin/python -B \
  00_tools/run_y2_beta_v25_fm_stock_v7_guarded_flash.py --offline
```

After every offline and Windows gate passes, physical execution is:

```sh
../../y2-rbox-toolchains/innioasis-readback-venv/bin/python -B \
  00_tools/run_y2_beta_v25_fm_stock_v7_guarded_flash.py --execute
```

Stop at the live USB wait and request one operator action. Any process exit,
timeout, identity mismatch, unexpected target, probe/write/readback failure or
retry cancels connection authority.

## Physical test order

1. Insert the safely unmounted SD into the powered-off, unplugged Y2.
2. Start the exact guarded writer and connect once only when requested.
3. Require all identity probes, five writes and five complete readbacks to pass.
4. Unplug, pinhole once, and cold boot without buttons.
5. Require clean Rockbox root within 30 seconds, no artifacts, and working screen
   timeout, Centre wake and Power sleep/wake.
6. From Rockbox, launch FM without headphones. It must stay in Rockbox and show
   the wired-headphones message.
7. Insert wired headphones and launch FM. Require the signed Stock FM screen,
   responsive controls, a real scan and intelligible reception—not static alone.
8. Test tuning, volume, headphones and speaker output if Stock exposes it.
9. Back out to Rockbox. FM UI and audio must stop. Repeat launch/tune/return three
   times with no leaked overlay/audio or busy lockout.
10. Recheck playback, pause, track navigation, seeking, volume long-hold, Centre
    context menu, timeout and sleep/wake.
11. Test USB screen, USB on/off, clean Rockbox return and cable-unplug return.
12. Use Boot Settings to enter Stock and verify Stock UI and Stock FM reception.
13. Return to Rockbox, complete two clean cold boots, then shut down normally.
14. Recover the SD logs on Mac and compare them with the visible results.

## Current physical state

Y2: powered off and unplugged after the accepted Stage 1 test.

SD: physically in the Mac, safely unmounted after evidence recovery.

No updater, writer or device operation is active. The corrected Windows R4 audit
passed. Do not insert/connect anything until the guarded writer reaches its live
USB wait.
