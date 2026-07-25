# V69 Route Ownership Candidate

Status: built and 23/23 offline checks passed. Physical validation required.

## Artifact

- ZIP: `12_build_outputs/y2-v69-route-ownership.zip`
- SHA-256:
  `2A74CE99B413270BEAA033C3F043A6E1361A24731E831FC156EAB15078574134`
- Flash mode: complete ZIP, Download Only. Never Format All.

Only `recovery.img` and `system.img` differ from V68. LK, boot, userdata,
recovery kernel/init/environment, stock APK, and V65 native playback libraries
are unchanged.

## Test focus

1. Cold Rockbox route: the shield must cover stock HOME and both vendor popup
   producers until the first real Rockbox frame.
2. USB: direct broadcast launch should show the storage activity in under one
   second; one coordinator must return to the persisted theme with no stock
   window.
3. Device-wide center wake and fail-safe stock restoration: center must wake
   from stock, SystemUI and Rockbox in under one second, and a following stock
   boot must remain fully functional.

## Stop conditions

Stop and collect the SD card if any of these occur:

- stock root UI or stock scan/storage popup becomes visible on the Rockbox route;
- a persistent black screen, title-screen loop, or upper-row artifact appears;
- USB activity exceeds one second after the cable is recognized;
- Rockbox launches more than once after USB disable;
- center does not wake in under one second;
- the stock baseline fails after a Rockbox boot.

The next decision must be based on the V69 `Y2_V69_DEBUG` timeline, especially
`11-stock-component-policy.txt`, route-shield markers, focus transitions, mount
events, and first-frame markers.

## Update and naming model

This work is best described as a **Rockbox port with a firmware-integration
patch**, distributed as **custom firmware**. It is not principally a jailbreak.

Keep four versioned layers:

1. verified official stock/vendor base;
2. Y2 integration delta: LK selection, recovery route scripts, keylayout and
   route owner;
3. independently replaceable Rockbox APK/native/runtime payload;
4. persistent user settings, themes, playlists and databases on data/storage.

That separation supports Rockbox-only updates, integration-only updates,
stock-base rebases with compatibility checks, and a full official restore.
Changing the default route or adding boot art before fixing V68 would preserve
its failures. With V69 ownership physically proven, the no-button Rockbox
default and custom boot art belong to the route owner and do not require
coupling stock and Rockbox application updates.
