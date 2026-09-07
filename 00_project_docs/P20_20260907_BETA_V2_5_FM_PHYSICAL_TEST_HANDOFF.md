# P20 Beta V2.5 FM — Physical-Test Handoff

Date: 2026-09-07 (Australia/Sydney)

Status: **V1 REJECTED — DO NOT FLASH OR PUBLISH**

Publication: **BLOCKED**
Device access: **V1 was written and read back, then failed its first boot gate**

> Superseded by
> `P20_20260907_BETA_V2_5_STAGE1_STOCK_320_PHYSICAL_HANDOFF.md`.
> The candidate and commands below are retained only as failure history.

## V1 physical failure

The V1 five-target write and full post-write readback completed, but the first
cold boot never reached Rockbox. The Y2 showed the Innioasis logo and then
looped the SPYCE animation beyond 75 seconds. At about 60 seconds the animation
briefly froze and the display dimmed before animation resumed. Power hold did
not recover it; one unplugged pinhole reset was used. No SD card was present,
so no returned runtime log exists.

V1 changed LK, boot, recovery, logo, the Android base and the Rockbox FM stack
at once. That prevented a clean root-cause attribution. It is therefore a
rejected experimental image and must not be retried. The replacement Stage 1
keeps accepted Beta V2 LK, boot, recovery, logo, APK and runtime files exactly,
and changes only the Android filesystem foundation to Stock 3.2.0.

## Purpose

Beta V2.5 is the physically accepted Beta V2 release with one feature gate:
FM radio. Its Stock side is rebased from Y2 Stock 3.1.7 to Innioasis's official
FM-capable Stock 3.2.0 build dated 2026-08-13.

No unrelated V3 features are included.

## Locked inputs

- Accepted Beta V2 update-only ZIP:
  `409ddb4d2d18111fb8c3ab619f10f04b916b6b2a3fc04d1d38011324563f326a`
- Accepted Beta V2 raw system:
  `805ed8a23e1df13867c5ee789117ca90c6680779d20dd8884ad413ddd98fb00c`
- Accepted Rockbox source parent:
  `5073cc9d380f8d01016ace6dceea89e0684038c1`
- Official FM Stock archive `y2_v3.2.0_FM-20260813.zip`:
  `a9e04111fc8b87c54324e7bc111f1a75d0080de3ea07fa48c82ec30933d833c0`
- Official FM Stock raw system:
  `1dae7a2a47a921243359ec255f0a65a0a7722687d30742fce628929f8432dc84`
- New Rockbox source commit:
  `85204b9e985123a29fcb05e8ebcc79d787e53a5d`

## Candidate identity

Candidate:

`build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-fm-stock-3.2.0-v1-TEST.zip`

SHA-256:

`96a00e71de75048f3781e1ca3561d93ee63f70f1c268cad9a9dabcdccaa2b4b4`

Important component identities:

- APK: `330d3cbcc65d11e32ccefb83f65e434ba4ecd2a81e04d283baa64cc4e67af60c`
- sparse system: `d24433a471222d164892bc20b528a2cc6f5e83a58330a0c263876035567f7c63`
- decoded raw system: `1f8497eea092d968a23622399c95135e9dc6adc74e3a71c1a984759956ac30a9`
- update manifest: `5d436406d8fb3f4e04b93a3bfda3c8aad071b769d76645d20c2d70fd622d18c8`
- writer manifest: `3f589a8122ee15ea3db588477dfae96b77063193e6e2adad6409d7aef665308e`

Current guarded-test identities:

- execution wrapper: `85c43346ebe33a51ab5bef609182aa4035098e46fa93bf5eea7e0a761d0a4c47`
- V2.5 binding: `9072ec9c74688088d10987d6c893cc847abd6b000533ec3c8dc5db0f1c93b7ca`
- focused writer: `d7eb5257c67e983d660494069d18cee6268837e8a3845b53d7eb4e7f6d27b430`
- Stock 3.2.0 table-reference manifest:
  `646aab0f9350cbd86c0dabe93233fb3ebef598674a5977d2819f7640e1981a66`

## What changed

The accepted Beta V2 behavior remains the source baseline, including its boot
presentation, sleep/wake behavior, transport keys, Centre long-press context
menu, USB storage flow, Boot Settings and stock/Rockbox routing.

The Stock environment now comes from official FM Stock 3.2.0:

- the FM 3.2.0 kernel is retained in boot and recovery;
- the signed Stock FM app and private FM activity are retained byte-for-byte;
- the 3.2.0 launcher is retained byte-for-byte;
- the 3.2.0 audio HAL and FM JNI/vendor libraries are retained byte-for-byte;
- Rockbox and its already accepted runtime files are the only declared system
  overlay.

Rockbox FM integration is deliberately narrow:

- show `FM Radio` only when the exact private component
  `com.innioasis.y2/com.innioasis.y1.fm.FMMainActivity` exists, is enabled and
  remains non-exported;
- require a wired antenna reported either by Android AudioManager or the Y2
  kernel `h2w` switch (states 1 or 2);
- use the authenticated current-boot ContentProvider mailbox;
- let the root broker launch only that exact signed Stock FM activity;
- on return to Rockbox, send the Android 4.4-compatible
  `com.mediatek.fm.STOP_FM` broadcast;
- use exact-process cleanup only if the stop operation fails.

## Failed V2 FM experiments intentionally excluded

- manual long/short antenna forcing or FM ioctls;
- manual STREAM_FM/device-128 volume writes;
- the custom FM frontend;
- FM side-key input grabs;
- MMKV, theme or global dark-mode changes;
- pre-seeded FM search/preferences;
- generic MediaTek/Android FM-app fallbacks;
- prewarm logic and the old Rockbox FM audio bridge.

Official FM Stock 3.2.0 now owns antenna selection, first-run scan, audio
routing and volume behavior.

## Flash safety contract

Exactly these five EMMC_USER targets are enabled, in this order:

1. UBOOT
2. BOOTIMG
3. RECOVERY
4. LOGO
5. ANDROID

The candidate ZIP does not contain or write PRELOADER, MBR, EBR1, EBR2,
SEC_RO, CACHE or USRDATA. Whole-USER erase, Format All, Firmware Upgrade,
automatic retry and auxiliary reset are forbidden. The guarded writer checks
the known device CID/sizes and reads MBR/EBR1/EBR2 before writing. Afterward it
reads back all five written ranges; Android uses the pinned decoded raw image.

## Offline qualification completed

- Java/native APK build: PASS
- APK signature/CRC and versionCode 128 identity: PASS
- accepted Rockbox resource archive retained: PASS
- deterministic firmware rebuild: PASS
- standard Windows update-only package validator: PASS
- ZIP hash, CRC, member allowlist and safe paths: PASS
- embedded SHA256SUMS and schema-2 manifest: PASS
- scatter exposes exactly the five allowed targets: PASS
- protected/stateful payloads absent: PASS
- boot/recovery three-way merge reproducible: PASS
- FM 3.2.0 boot/recovery kernels unchanged: PASS
- system `e2fsck` all five phases: PASS
- complete FM-system tree delta equals only the declared Rockbox overlay: PASS
- signed Stock FM app, launcher, audio HAL and FM libraries byte-exact: PASS
- obsolete FM workarounds absent from Rockbox APK and broker: PASS
- FM broker launch/stop/rejection simulation: 7/7 PASS
- guarded writer offline plan repeated byte-identically: PASS
- update-only table-reference regression (no lookup for omitted MBR/EBRs): PASS

## Physical attempt 1 — safe prewrite stop

The first connection on 2026-09-07 identified the exact expected Y2 and eMMC,
uploaded the legacy DA and reached the writer's partition-cache preparation.
It then stopped before the first partition write with:

`KeyError: "There is no item named 'MBR' in the archive"`

Cause: the inherited P14 guard tried to obtain its read-only MBR/EBR reference
bytes from the candidate ZIP. That assumption was valid for older full test
packages but invalid for this deliberately update-only candidate, which must
not include those payloads. There was no `Writing <partition>` event and no
partition write call before the exception. Bryce disconnected the Y2 once
instructed; there was no automatic retry.

Correction: the three 512-byte official Stock 3.2.0 table identities are now
stored in a separately hash-pinned reference manifest. The guard decodes and
rehashes those bytes before connection, reads the live MBR/EBR1/EBR2 for
comparison, and never adds them to the write list. A regression check also
proved the V2.5 probe path does not consult the update-only ZIP for these files.

Evidence:

- `build-intermediates/beta-v2.5-fm-stock-3.2.0-v1-offline-validation.json`
- `build-intermediates/beta-v2.5-update-only-contract.json`
- `config/y2-beta-v2.5-fm-stock-3.2.0-v1-manifest.json`
- `config/y2-beta-v2.5-fm-stock-3.2.0-v1-writer-manifest.json`

## Exact physical entry point

Do not use the public updater for this unqualified candidate. Its public guard
is correctly pinned to released Beta V2.

Start with the Y2 powered off, unplugged, SD card removed, and all updater/ADB/
fastboot/Flash Tool processes closed. Re-run the offline boundary first:

```sh
cd '/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees/P20-beta-v2-5-fm'
../../y2-rbox-toolchains/innioasis-readback-venv/bin/python -B \
  00_tools/run_y2_beta_v25_fm_stock_v1_guarded_flash.py --offline
```

Only if that passes unchanged, start the single guarded physical session:

```sh
../../y2-rbox-toolchains/innioasis-readback-venv/bin/python -B \
  00_tools/run_y2_beta_v25_fm_stock_v1_guarded_flash.py --execute
```

Stop with the Y2 still unplugged when the writer reaches its USB wait. Ask
Bryce for one physical action at a time. Never reconnect after an exit, timeout
or error without a fresh offline review.

## Physical test order and gates

The first successful write qualifies both the embedded Stock 3.2.0 environment
and the Rockbox V2.5 integration without a second flash.

1. Verify full write plus all five post-write readbacks pass.
2. Unplug, press pinhole once, and cold-boot the normal Rockbox route.
3. Require clean Rockbox root in under 30 seconds with no upper-right artifacts.
4. Require screen timeout, Centre wake, Power sleep/wake and normal playback.
5. From Rockbox, try FM without headphones. It must refuse and request wired
   headphones; it must not launch another FM app.
6. Connect wired headphones, launch `FM Radio`, and confirm the signed Stock FM
   interface becomes responsive.
7. Run the Stock first-use scan. Require at least one known local station with
   intelligible program audio. Static/noise alone is a failure.
8. Check tuning, scan, headphones, speaker output if exposed, and proportional
   volume. No manual antenna toggle is expected: Stock 3.2.0 selects it.
9. Press Back to return to Rockbox. FM must stop promptly with no leaked overlay
   or audio. Repeat launch/tune/exit three times.
10. Recheck Rockbox playback, track skip, seeking, volume long-hold, Centre
    context menu, screen timeout and sleep/wake.
11. Test USB screen, USB on/off, clean Rockbox return, and unplug return.
12. Use Boot Settings to enter Stock. Confirm the Stock UI is responsive and FM
    still finds the same real station there.
13. Return to Rockbox via Boot Settings and complete two clean cold boots.
14. Finish with a normal shutdown, powered off and unplugged.

## Mandatory stop conditions

Stop immediately and do not retry if:

- the prewrite identity/table probes fail;
- the device CID or EMMC sizes differ;
- any write target differs from the five listed above;
- the writer proposes preloader, table, SEC_RO, cache or userdata work;
- any format/erase-all/Firmware Upgrade action appears;
- the process exits, times out or loses its live wait;
- a write or post-write readback fails;
- boot loops, artifacts persist, sleep breaks, or Stock/Rockbox routing regresses;
- Stock 3.2.0 itself cannot receive a real FM station on this unit.

The last condition is important. Earlier testing on the original unit produced
only about -104/-105 dBm and invalid CQI under every tested antenna state. If
the exact signed FM Stock stack still cannot receive a real station, that is
strong evidence this Y2 hardware lacks the FM RF path; do not mask that result
with more software gain or antenna hacks.

## Recovery

The candidate preserves the preloader and device state. If Android fails to
boot but the MTK port remains available, use the already qualified Stock 3.1.7
restore or accepted Beta V2 recovery path. Use one controlled session only;
never Format All, erase NVRAM, or substitute the FM package preloader.

## Release rule

Do not rename, upload, publish, catalogue, announce or submit this candidate to
Updater CE until the entire physical matrix above passes and a new final
release candidate is built from the recorded passing bytes. V1 is test-only.
