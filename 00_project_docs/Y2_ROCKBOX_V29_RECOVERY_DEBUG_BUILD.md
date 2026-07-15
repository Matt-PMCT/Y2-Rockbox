# Y2 Rockbox V29 Recovery Debug Build

Date: 2026-07-15

## Reason For Build

V28 failed physically: after flashing, the Y2 could not be powered on normally. The user is restoring stock firmware before testing another build.

V29 is a recovery-safe debug build. It removes all pre-Android patching and restores stock boot-chain files while keeping a Rockbox Android layer that writes explicit V29 marker/debug files.

## V28 Self-Review

V28 changed LK at a boot-critical point:

- It replaced the known-good inline V26/V27 delay patch with a branch to a late zero-filled LK region at `0x399e0`.
- It executed a new Thumb thunk from that region.
- It directly read keypad MMIO at `0x10011004` through `0x10011014`.

The offline checks proved only that the package shape and bytes were correct. They did not prove that:

- the late zero-filled region is mapped and executable at runtime,
- no loader/BSS/relocation behavior overwrites or invalidates that region,
- direct keypad MMIO reads are safe before the relevant clock/peripheral setup,
- a failed MMIO read would return safely instead of stalling or faulting LK.

Likely failure causes:

1. Branching into the LK code cave entered memory that was not safe to execute at that point in boot.
2. The raw keypad MMIO read caused an early LK fault or stall.
3. Both risks may have contributed.

Corrective rule:

Do not place new LK code in a cave or read raw MMIO in the boot-critical path until there is a safer proof method. Prefer inline replacement at proven executable addresses, or use stock routines already called by LK/preloader.

## V29 Build

- Flash package: `12_build_outputs/y2-rockbox-v29-recovery-debug.zip`
- SHA-256: `937C67E99418017F58B1C6EC32C4D06E73A39DC116FC01DB43C74F9C6CE4C411`
- Build scripts:
  - `00_tools/build_rockbox_y2_v29_recovery_debug_wsl.sh`
  - `00_tools/build_y2_rockbox_v29_recovery_debug.sh`
  - `00_tools/build_y2_v29_recovery_debug_package.py`
- Validation report: `12_build_outputs/y2-rockbox-v29-recovery-debug-validation.md`
- Package shape validation: passed.

Intentional stock differences:

- `system.img` only.

Stock boot-chain files:

- `preloader_eastaeon82_wet_kk.bin`
- `lk.bin`
- `boot.img`
- `recovery.img`
- `secro.img`
- `logo.bin`
- `MBR`, `EBR1`, `EBR2`

## Marker And Debug Files

V29 APK writes:

- `y2_rockbox_v29_recovery_debug_marker.txt`
- `y2_rockbox_v29_recovery_debug_snapshot.txt`

The debug snapshot includes:

- event name,
- wall clock and elapsed realtime,
- external storage state,
- storage path status for common Y2 paths,
- Android model/device/product/manufacturer/release/sdk,
- current Y2 boot state.

DEX verification found the V29 marker/debug names in `classes.dex` and did not find the old V25 marker filename.

## Test Plan

After stock restore, flash V29 with the normal Y2 flasher.

Expected:

- Device powers on normally because preloader and LK are stock.
- Rockbox launches via the Android-hosted route.
- Storage contains the V29 marker/debug files after boot.

Do not use V29 to judge early held-button routing. Held MENU/Centre are still expected to resolve too late or not at all because V29 intentionally has no LK/preloader routing patch.

Next technical direction after V29:

- Collect V29 marker/debug files first.
- If V29 boots cleanly, the V28 approach is rejected as unsafe.
- Future LK work should use an inline patch at proven executable code, or hook an existing stock LK/preloader key routine rather than adding a code-cave thunk plus raw MMIO reads.

