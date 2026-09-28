# Beta V2.5 RC6 end-of-day handoff

Date: 2026-09-23 (Australia/Sydney)

Status: **SUPERSEDED 2026-09-28 — macOS and Windows physical qualification passed**

> Superseding evidence:
> `00_project_docs/P20_20260928_V25_RC6_WINDOWS_PHYSICAL_PASS.md`.
> The exact RC6 archive passed both platform gates. Its embedded qualification
> manifest remains deliberately publication-disabled, so release disposition
> must be resolved without treating this older handoff as current status.

## Resume rule

Do not flash, publish, rename to `rom_y2.zip`, or use the generic public Y2
route until the exact macOS and Windows physical gates below pass. At resume,
first establish the Y2's physical state. The last explicit device report was
`connected, USB storage on`; shutdown/pinhole instructions were issued, but
completion was not explicitly confirmed before the end-of-day stop. Require
the Y2 to be powered off and unplugged before starting any updater.

## Frozen firmware candidate

- Firmware worktree:
  `/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees/P20-v25-reset-rc0`
- Branch: `feature/beta-v2-5-stock-320-reset-rc0`
- RC6 source commit: `ee669ca726c5d6dc20a8ffbaba818a9a19cfe6ed`
- Qualification/docs commit: `2b51f5387013182d5c78b59db9f064698eba14a7`
- Mac archive:
  `build-intermediates/beta-v2.5-class-a-candidate-rc6/Y2-Rockbox-Beta-v0.2.5-UPDATE-ONLY.zip`
- Windows archive:
  `build-intermediates/beta-v2.5-class-a-candidate-rc6/Y2-Rockbox-Beta-v0.2.5-Windows-UPDATE-ONLY.zip`
- Both archives are byte-identical: 361,551,368 bytes, SHA-256
  `8fe4d258ad70994f89113a873356402712b0c8ef258f4c1f6c6d372e510bfc54`.
- Embedded manifest: 6,324 bytes, SHA-256
  `0a460fee85e23b4361601e33b6ba3d4a3cc9c9b8a81e6e21b2be69a65602a193`.
- Status is deliberately `QUALIFICATION CANDIDATE - NOT FOR PUBLICATION`;
  `publication_authorized=false`.

RC6 changes only the boot and recovery ramdisk routing scripts relative to
RC5. LK, logo, system, kernels, Stock 3.2 and Rockbox payloads remain frozen.
The clean-Stock RC5 artifact failure is addressed by bounded early isolation
of exactly seven Stock components on Rockbox/Boot Settings routes and symmetric
restoration on the Stock route.

Do not stage the dirty submodule path `11_rockbox_android/rockbox-y1`. It is a
pre-existing/user-owned worktree change. Frozen Rockbox provenance is
`5073cc9d380f8d01016ace6dceea89e0684038c1`.

## Frozen guarded updater

- Updater worktree:
  `/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees/updater-v25-rc5`
- Branch: `y2-beta-v25-rc5`
- Final updater commit:
  `7c400bfe3f1324c1b11e71cfa18d55cac0e82737`
- Mac helper: 19,378,800 bytes, SHA-256
  `01173c70f425a6b4ffe4b4b1ade43edbe7ac4ed03c83804bf4030504f5205c68`.
- Helper location:
  `build-intermediates/v25-mac-helper-rc6-finaldet/dist/Y2MacClassAHelper`
- Custom launcher:
  `/Users/bryce/Developer/GitHub/RockBox Y2/.local/RockBox Y2 Beta V2.5 GUARDED TEST.app`

The stale RC5 GUI process (PID 19208) was terminated. Do not reuse an old
updater window; launch the custom guarded app fresh after verifying the device
is disconnected.

## Completed offline evidence

- Internal RC6 runtime validator: PASS 10/10.
- Mac Class A wrapper validator: PASS 8/8.
- Mac archive validator: PASS 9/9.
- Mac updater regression suite: PASS 20/20.
- Mac custom-launcher preflight: PASS.
- Mac packaged-helper runtime import check: PASS,
  `device_accessed=false`.
- Exact Windows-stage validation: PASS for UBOOT, BOOTIMG, RECOVERY, LOGO and
  ANDROID.
- Independent package review: PASS for physical-qualification staging.
- Two independent archive rebuilds reproduced the exact `8fe4d258...` bytes.
- Two deterministic helper builds reproduced the exact `01173c70...` bytes.
- No device was accessed during these offline gates.

## Windows/T470 staging

Windows work is stopped; no updater, Python, flash-tool or mtkclient process is
running and the Windows lane did not access the Y2.

- T470 staging folder:
  `C:\Users\SPYCE\Desktop\Y2-Beta-V2.5-RC6-PENDING-20260923`
- Frozen updater source archive:
  `Y2-Updater-7c400bfe3f1324c1b11e71cfa18d55cac0e82737.zip`
- Source archive size: 123,161,370 bytes.
- Source archive SHA-256:
  `98984c19791d3cac3127091acc6a75e555db6eee517aff48ecfcb34e7cec7c55`.
- Windows candidate size/hash: 361,551,368 bytes / `8fe4d258...`.
- Windows-native offline suite: PASS 48 tests in 137.837 seconds.
- `READY` marker binds the exact updater commit, filename, size and hash.
- Resume entry point: `Launch-RC6-Test.cmd`; it remains fail-closed.

The SSH address used this session was `10.44.0.174`. Treat it as LAN-local
only. Re-establish the private, source-restricted SSH session if the address or
session has expired; never expose port 22 publicly.

## Next physical gates

1. Confirm Y2 is powered off and unplugged. Confirm no updater is running.
2. Restore genuine Stock 3.2.0 using the previously verified stock package and
   updater path. Verify Innioasis first logo, media scan/language selection,
   Stock root, System version 3.2, timeout, centre wake and Power sleep/wake.
3. Power off and unplug. Launch the corrected custom guarded Mac app fresh.
4. Manually select the exact Mac `8fe4d258...` archive. Do not connect the Y2
   until the helper displays its exact safe-ready receipt: USB absent, five
   write targets and zero automatic retries.
5. Require all five complete readbacks. Then test cold Rockbox boot timing,
   title, animation, zero upper artifacts, responsive root, timeout, centre
   wake, Power sleep/wake, USB storage on/off, clean return and unplug.
6. Test Stock route (System 3.2 plus runtime controls), then Stock-to-Rockbox
   round trip and a second clean Rockbox cold boot.
7. Restore clean Stock 3.2 again and repeat the same exact candidate and gates
   through the staged Windows/T470 route.
8. Only after both platforms pass: update physical evidence, create the final
   production-labelled deterministic wrapper, re-pin both updaters, rerun all
   offline gates, anonymous-download/hash every public asset, and request owner
   publication approval.

## Public updater/community status

Updater CE 2.0.4's generic Y2 route remains unsafe for this Class A package
because it uses the full-ROM/Format All contract. The community directory's
`rom_y2.zip` discovery name does not itself provide a safe update-only route.
Do not create or publish `rom_y2.zip` until a physically qualified guarded
Class A route exists. GitHub prereleases are grouped behind the updater's
misleading “Show nightly builds” control; a filename change cannot create a
separate Beta category.
