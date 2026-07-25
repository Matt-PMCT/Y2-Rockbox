# V45 Clean-Stock Power Failure

Date: 2026-07-16 (Australia/Sydney)

## Physical result

Official stock was restored immediately before V45 and the user confirmed the complete
factory baseline passed: stock UI, short-power sleep/wake, idle timeout, USB storage,
long-power menu, and post-USB sleep/wake.

V45 was then flashed with the manual `Download Only` workflow. The first no-key boot
reached the stock root UI, but short-power sleep/wake still failed. A three-second power
hold continued to open the normal power menu. Testing stopped before Rockbox or USB.

## SD capture boundary

The card initially contained two fixed-name V35 collector sessions. They were preserved
and then reversibly renamed on-card to `Y2_V35_DEBUG_PRE_V45_20260716` to force a fresh
destination. A controlled V45 no-key repeat still created no new `Y2_V35_DEBUG` folder.

The inherited collector runs once at `sys.boot_completed=1` and copies only when the SD
mount is present at that exact moment; it has no retry loop. Therefore no current V45
shared-storage capture exists. The earlier V44 snapshot must not be relabelled as V45.

## Decision

V45 failed Gate A and is rejected. Its exact V42 `system.img` did not restore clean
stock power behavior, so the V43 system rollback hypothesis is disproven as an immediate
fix. The next narrow A/B is a full restored-stock baseline followed by the exact original
V42 package, testing only the first no-key stock gate. No V42 alternate route may run.
