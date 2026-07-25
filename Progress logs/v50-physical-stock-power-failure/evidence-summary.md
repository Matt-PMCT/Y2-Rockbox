# V50 Physical Stock-Power Failure

Date: 2026-07-16 (Australia/Sydney)

## Observation

- V50 was flashed and booted through the normal no-button route.
- A black screen with artifacts in the upper-right corner appeared first.
- The media-scan popup and language-selection screen followed.
- The stock root UI then loaded.
- Short-power sleep/wake did not work.
- Testing stopped before USB or an alternate route.

## Boundary

V50 differs functionally from V42 at the firmware HOME lifecycle: it remains resident
after launching stock instead of calling `finish()`. Because the stock power fault still
reproduced, HOME activity residence is not a sufficient correction.

The brief black/top-right surface is consistent with the V47 custom-HOME presentation
failure, but V50 eventually completed the stock handoff. V51 therefore tests the broader
boundary by removing the firmware HOME intent filter while preserving exact V42 boot,
compiled V42 HOME code, and all native libraries.
