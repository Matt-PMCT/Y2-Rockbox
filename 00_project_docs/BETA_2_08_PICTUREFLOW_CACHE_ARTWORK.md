# Beta V2 Item 08 — PictureFlow Artwork Interoperability and Cache Stability

Date: 2026-08-22

Branch: `beta2/08-pictureflow-cache-artwork`

Status: **Ready for physical test — V7 keeps the current cover plus three
covers per side resident and adds the SPYCE missing-art cover**

## Current integration setup

Current priority P11 remains on its dedicated branch and primary worktree:

- branch: `beta2/08-pictureflow-cache-artwork`;
- worktree: `/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox`;
- accepted integration baseline: `main` at
  `496810fb3d1c7392ab2eb10fc85f221ba08fb7f6`;
- committed V1 implementation: `dac003273860d51d46b45c42f6f6b1e7c4df4c42`;
  and
- V7 build parent: `b4b5ddd9d66f56278d2cef1cea42ebb1347903df`;
  and
- integrated Rockbox submodule: `f8348ad4842b7e5c71b5bbc36aa101f87527efd7`.

V1 and V2 predate the accepted Integrity V3 baseline. V3 used the correct
baseline but failed physically on the stale empty-slide cache. Their evidence
remains useful, but none may be flashed. V4 uses exact Integrity V3 as its
firmware input and contains current main's Centre-context runtime.

## Acceptance gate

- PictureFlow opens and remains responsive with the existing database and music.
- The first launch completes its cache-version rebuild without corrupt art.
- Every visible album keeps its real cover while scrolling, after scrolling away
  and back, and after revisiting it repeatedly.
- Fast scrolling does not expose narrow glitched pixels, stale textures, or an
  ordinary cache-miss placeholder.
- A genuinely missing or unreadable cover may use the clean SPYCE artwork, but a
  temporary RAM/disk miss may not be stored as missing art.
- Rebuild Cache and corrupt-cache recovery complete safely.
- PictureFlow exits cleanly to Rockbox and remains stable after restart.
- Representative artwork already visible in Stock is also exercised in
  PictureFlow, including common embedded art supported by the Rockbox decoder,
  oversized art requiring bounded scaling, and an external `cover.jpg` case.
- Missing, malformed, oversized, or unsupported artwork never crashes
  playback, poisons the cache, or becomes a persisted false-missing
  placeholder.
- The accepted embedded/external artwork rules and recovery path are clear
  enough to document for Beta V2 users.

## Evidence and root cause

The V98 video and image showed two related failures:

- one album surface rendered as narrow random pixels, including its reflection;
- valid covers disappeared during carousel movement and returned only after the
  album was revisited or the loader caught up.

The prior implementation had three concrete failure paths:

1. A PFRAW file contained only width and height metadata. Plausible dimensions
   could therefore pass even when the pixel payload was corrupt.
2. A missing or corrupt per-album PFRAW returned the shared empty-slide handle.
   The loader then recorded that placeholder as a successful cache entry for the
   album, even when the real artwork was available.
3. The background loader could evict and move buflib handles while the
   foreground traversed and rendered the same cache without holding its mutex.
   That allowed a renderer to retain a surface pointer whose handle had just
   been freed or reused.

V99 added short-read checks, atomic writes, and a fixed number of preload
attempts, but it did not verify payload content, distinguish transient misses
from confirmed missing art, prove that every visible index was resident, or
serialize a full rendered frame against background eviction.

## V1 implementation

- Bump the derived cache to version 6 and give every PFRAW a format magic,
  dimensions, exact payload byte count, and CRC32.
- Keep atomic `.tmp` writes; reject and remove any derived file whose header,
  length, payload read, or CRC is wrong.
- On a missing/corrupt derived file, resolve and decode that album's real cover
  immediately. Use its RAM copy for the current frame even if rewriting the
  derived file fails.
- Use the clean shared placeholder only after the database lookup or decoder
  confirms there is no usable cover.
- Check the exact visible index range around the centre album and keep loading
  until every in-range index is resident or the bounded loader reports failure.
- Preserve the complete visible window when the background disk-cache scan
  completes instead of evicting every adjacent cover.
- Coalesce stale loader wakeups.
- Hold the buflib mutex for the complete rendered frame, preventing concurrent
  handle eviction/reuse.
- Write bounded exit diagnostics to
  `.rockbox/rocks/demos/pictureflow/pictureflow-cache-v1.log`, including corrupt
  files, on-demand covers, preload failures, and render misses.
- Recover a bad shared empty-slide cache automatically.

## V1 candidate

```text
build-intermediates/beta2-08-pictureflow-v1-test.zip
size: 362391777 bytes
SHA-256: 3A5D25B63C579E2414F07A976BC74066C5CF2B07C8015B7E738B97A06EF911EB

Rockbox APK SHA-256:
84D9D5014A826F92F8AD85373AF963C13106D98441DBC7D883B6A097E9D6556E

PictureFlow plugin SHA-256:
31C86FD1223EE565FBB0287812F5D0723678E98B451F65AD998E7B85A041D41B
```

This is an internal focused test image, not a Beta release.

The V1 package is superseded by V2 and must not be flashed.

## Offline evidence

- Legacy Android 19 compilation succeeds at the Y2's native 480×360 geometry.
- Focused validation passes `19/19`.
- Candidate partition delta from physically accepted Bluetooth V2 is
  `system.img` only.
- Inside the APK, only the Android build identity and `libmisc.so` resource
  archive change, excluding signatures. The only Rockbox resource delta is
  `.rockbox/rocks/demos/pictureflow.rock`.
- Accepted Rockbox core, codecs, boot, recovery, partition tables, user data,
  themes, and all other resources remain byte-identical.
- The packaged sparse system converts to the exact validated raw filesystem;
  filesystem validation passes stages 1–5.
- Guarded writer and launcher validation passes `9/9`. Both offline preflights
  bind the exact package, use the 12-entry single-process writer with PRELOADER
  last, perform no whole-USER erase or auxiliary reset, and access no device.

## V2 integrated candidate

V2 retains the V1 PictureFlow implementation and rebuilds it over the accepted
P01–P09 integration baseline. The exact repeat-built candidate is:

```text
build-intermediates/beta2-p10-pictureflow-v2-integrated-test.zip
size: 362350842 bytes
SHA-256: 55B99D276A81AD2EB8FCB51A2E40E2F5B7A65F78FA29220D738094A8D673E159

Fresh integrated source package SHA-256:
98A1677F25D8DEC55F2F68D82E3D86E00D896B06EB0DCEE277FD1AED4A29E883

System image SHA-256:
517E357F4D028BBDF458BC7DD858811F407F05F53838DD2A6E716901BD1274D8

Rockbox APK SHA-256:
84D9D5014A826F92F8AD85373AF963C13106D98441DBC7D883B6A097E9D6556E

PictureFlow plugin SHA-256:
31C86FD1223EE565FBB0287812F5D0723678E98B451F65AD998E7B85A041D41B
```

Build-time branch head was
`47231162032149be0802253549a9a14ca46728c6`; accepted `main` was
`3c1c0ba2454f09303642b81b4d39c8db2ef2522f`, and the required ancestry check
passed immediately before the repeat build.

## V2 integrated offline evidence

- Two complete legacy-container builds reproduced the APK, system image,
  integrated source package, and final P10 package byte-for-byte.
- The exact candidate differs from the physically accepted P09 package
  `C292903F...B97E0E` only at `system.img`.
- A complete extracted-filesystem comparison found only
  `/system/app/Rockbox.apk` and its mirrored `/system/lib/libmisc.so` resource
  archive changed. All other 1,615 filesystem entries remained exact.
- Inside the APK, accepted core/codec native libraries remain exact. The only
  resource change is `.rockbox/rocks/demos/pictureflow.rock`; the other APK
  changes are the expected Android manifest/build identity and `classes.dex`.
- The system filesystem passes `e2fsck` stages 1–5.
- Focused integrated validation passes `16/16`.
- The P10 package manifest and guarded single-process writer binding pass
  `7/7`: 12 ordered writes, PRELOADER last, no whole-user erase, no auxiliary
  reset, and no protected-range overlap.
- The approval-gated execution wrapper passes `7/7` offline checks, rejects all
  unapproved paths, and did not access or write the Y2.

## V3 Integrity candidate

P10 V3 intentionally integrates the PictureFlow source onto accepted Rockbox
submodule commit `fc7e079...` instead of selecting either divergent submodule
pointer. The resulting submodule commit is `13c3310...`; relative to Integrity
V3 it changes only the Android build identity and PictureFlow plugin source.

The exact repeat-built candidate is:

```text
build-intermediates/beta2-p10-pictureflow-v3-integrity-test.zip
size: 362408161 bytes
SHA-256: 6BDEA5A57E7AD5A598ABFFFC562FE56EB6B5F30FC85CE406B64E5ED80940E9AA

Accepted Integrity V3 input SHA-256:
0E800FDBC28231DBF3DEA3B64580CD3799B03CE290396EB7B8098D21F3E9F35C

System image SHA-256:
B84B91D51485814BCC1E8647A8E7D204A522EDBEF41513579D5338AAA98F694C

Rockbox APK SHA-256:
96AA3AFD2F109B07BC2A46260B3624114A035528AB6BFC5B9B2A7E549517FA77

Rockbox resource archive SHA-256:
DFFF7F87076FC025C528AF8F0F56946A1003EE80942A4A42C8CE18B83E8670E2

PictureFlow plugin SHA-256:
24B76792DAFE1A512F2C6DE5333AFC00E957CEE4B8EA4D49F6894ADA6BC5705B
```

Build source was parent commit `1dad22b2ebfa27d96e0cfd943931d7b2a2fa5ef8`;
latest accepted `main` was
`fed352f5a92ae01df98d900242ae5aa2bde1666c`; the required ancestry check
passed immediately before both builds. The local untracked
`00_project_docs/IMG_1980.jpg` remains an untouched PictureFlow reference and
is not part of the firmware or Git history.

## V3 offline evidence

- Two clean legacy-container builds reproduced the APK, resource archive,
  system image, and complete firmware ZIP byte-for-byte.
- The accepted Integrity V3 input re-passed its complete `20/20` validator.
- P10 focused validation passes `17/17` and proves all non-system partitions,
  including V3 boot and recovery, are byte-identical to Integrity V3.
- Complete filesystem comparison found only `/system/app/Rockbox.apk` and the
  mirrored `/system/lib/libmisc.so` resource archive changed.
- Inside the APK, every accepted native core/codec remains exact and all V3
  route, clock, Bluetooth, USB, feedback and wheel contracts remain compiled.
  The only Rockbox resource delta is PictureFlow.
- The no-FILL sparse system filesystem passes `e2fsck` stages 1–5.
- The guarded writer passes `7/7`: 12 ordered targets, PRELOADER last, no
  whole-user erase, no auxiliary reset, and no protected-range overlap.
- The approval-gated execution wrapper passes `7/7`, rejects unapproved paths,
  and confirms no updater, writer, MediaTek USB device, or device access.

## V3 physical failure, V4 repair, V5 deployment, and V6 recovery

V3 flashed successfully and booted to a responsive Rockbox root UI, but the
first PictureFlow launch stopped at load stage 5 with `Could not load the empty
slide`. The complete internal cache was preserved before alteration. Its
`emptyslide.pfraw` was exactly 92,168 bytes: an old 8-byte `192x240` header plus
pixels, with no cache-v6 `PFR6` magic. The bundled empty-slide BMP was present,
intact and byte-exact to the build source. This isolates the failure to stale
PFRAW replacement/persistence, not a missing resource.

V4 now:

- tries the ordinary atomic rename first;
- if Android/FAT refuses to replace an existing derived-cache target, verifies
  that exact target, removes only it, and retries the rename;
- keeps the successfully decoded bundled empty slide in RAM even if cache-file
  persistence still fails; and
- records atomic replacement, decode, write and RAM-fallback counters in the
  bounded PictureFlow diagnostic log.

The exact repeat-built V4 candidate is:

```text
build-intermediates/beta2-p11-pictureflow-v4-integrity-test.zip
size: 362408628 bytes
SHA-256: 188CDA9F6BE48F3A9AE39CE011BD8D064F7CFF1D421986D00F660BC0BD7236BB

Accepted Integrity V3 input SHA-256:
0E800FDBC28231DBF3DEA3B64580CD3799B03CE290396EB7B8098D21F3E9F35C

System image SHA-256:
F9A146C81C648E30A5A1D7887C65872BD78443DB5C3E0B3394A8E794DD41F484

Rockbox APK SHA-256:
4DF76812C1D07B8D28185505D811AF60E2569E0A8F9F73E70BC2311DBCB7145D

Rockbox resource archive SHA-256:
FE723AF8CC996670B60AF0BE8D4847E6709A0E5DF3D440AAE085EE801A7E219A

PictureFlow plugin SHA-256:
523ECAAD81D05D6D0F5EDC10427B82D6076B87B88A3E7AC55DC13F15157355E5
```

Two clean legacy-container builds reproduced the APK, resource archive,
PictureFlow plugin, sparse/raw system images and complete firmware ZIP exactly.
Integrity V3 re-passes `20/20`; focused P11 validation passes `18/18`; the
guarded writer and approval-gated execution wrapper pass `7/7` each. Only
`system.img` differs from Integrity V3, and no device was accessed while
building or validating V4.

The repeated stage-5 error after flashing V4 was not a valid execution of its
repair. Read-only mounted-storage inspection found installed
`.rockbox/rocks/demos/pictureflow.rock` SHA-256
`405D1815B9338BF578B1F730BA58C738C3523AA4DFB9D66AEA6BA1E654361AF5`,
which matches the older V99/Integrity-era plugin rather than V4 SHA-256
`523ECAAD...55E5`. `RockboxService` still used resource marker version 25, so
the persistent marker caused extraction to be skipped even though the firmware
APK and resource mirror contained V4. V4 therefore never ran on the device.

V5 changes the deployment identity to resource marker version 26 while
retaining the V4 PictureFlow repair. Rockbox startup must now refresh packaged
resources and replace the installed plugin. The resource archive contains
neither `.rockbox/config.cfg` nor `.rockbox/rocks.data/`, so this refresh does
not package-overwrite the user's Rockbox configuration or existing PictureFlow
cache state.

The exact repeat-built V5 candidate is:

```text
build-intermediates/beta2-p11-pictureflow-v5-integrity-test.zip
size: 362408688 bytes
SHA-256: D7BACE0D7356B876126CC66A0530DED17E38C9DD797E64B5AE324561450B453A

Accepted Integrity V3 input SHA-256:
0E800FDBC28231DBF3DEA3B64580CD3799B03CE290396EB7B8098D21F3E9F35C

System image SHA-256:
3D76C57D3947ABEAB5FB6F998077FABF012A83CD3B5AA7BDB7BD674FA3559ABA

Rockbox APK SHA-256:
1FA5CBA4B68EA13073F212C9F24268ABC4ABD6F63A411B75F610E8700C0CDF35

Rockbox resource archive SHA-256:
6DC8E5DFA520D82DEFB2703FC512C7294C656B669C3E8E6685FBA265C52931C6

PictureFlow plugin SHA-256:
51DAA68DD0A80707E7087DC89138D40CC120A57AFEC08500FF38BC9479CD82CC
```

Two clean builds reproduced the package, APK, resource archive, sparse/raw
system images, core library and PictureFlow plugin byte-for-byte. Integrity V3
passes `20/20`; V5 focused validation passes `19/19`; the guarded writer and
execution wrapper pass `7/7` each; and the offline execution plan reproduced
identically twice without device access.

V5 physically proved that resource marker 26 deployed the exact plugin, but it
still stopped at stage 5. Its bounded device log records
`empty_slide_decode_failures=1` with no PFRAW read, write, or memory-fallback
activity. The old 92,168-byte file begins with untouched target dimensions
`192x240` followed by arbitrary cache memory—the exact pattern produced when
older PictureFlow ignored an early BMP open/decode failure and serialized the
unchanged target buffer. V5 did not record the decoder return code, and the
Android required-resource list checked only `pictureflow.rock`, not the two
companion bitmaps, so their runtime presence could not be guaranteed.

V6 closes both failure paths:

- resource marker 27 forces a refresh and treats `pictureflow.rock`,
  `pictureflow_emptyslide.bmp`, and `pictureflow_splash.bmp` as mandatory;
- cache version 7 / `PFR7` rejects every older derived placeholder;
- the plugin records the resource-presence check, size-probe result, decoder
  return, and album-art buffer size; and
- if the bundled bitmap still cannot decode, PictureFlow creates a
  deterministic black native slide rather than aborting or exposing
  uninitialised pixels.

The exact repeat-built V6 candidate is:

```text
build-intermediates/beta2-p11-pictureflow-v6-integrity-test.zip
size: 362409459 bytes
SHA-256: C27250CB88A9CA170C9EF1BBB3DF40E53FD92846274C950C28EAC31E53CA859F

System image SHA-256:
5397EDC80CA6BF6679E33D41B658400F4B61FCF32ABA6D748CE1E9D0EE4B5790

Rockbox APK SHA-256:
EBB0D6235CA16D0E7817BDA920D129E330ADBA2948B0C7B69F23EB89C3732CD6

Rockbox resource archive SHA-256:
1DA22896C89075C0ED57CB2E241D403D0E3BEE567205863DB3E568D565E334B3

PictureFlow plugin SHA-256:
6792D38BEA367C655155694FC3250B8661E45A69A45F84AB24330B135D2AD496
```

Two post-commit package builds reproduced V6 exactly. Integrity V3 passes
`20/20`; focused V6 validation passes `19/19`; guarded writer and execution
wrapper pass `7/7` each. Only `system.img` differs from Integrity V3.

V6 then passed stage 5 and opened the carousel, proving the resource and
empty-slide recovery. Its plain black missing-art slide was clean, but the main
cache gate still failed: moving from the first album to approximately the
fourth evicted the first decoded cover, and scrolling back briefly rendered a
blank slot before the disk PFRAW reloaded. The derived disk cache was valid;
the limiting factor was the Android port's historical 512 KiB plugin buffer.
PictureFlow reserved one quarter for decoding and had only enough remaining RAM
for a few 192-pixel covers.

V7 implements the physically requested window: the current album and exactly
three albums to its left and right are protected and loaded before their
carousel position is presented. The Android plugin buffer is 4 MiB. On the
Y2's 480x360 Rockbox geometry, seven worst-case 192x240 RGB565 covers require
645,120 bytes, while the nominal slide allocation is 3,145,728 bytes. This is
nearly five times the required window and is not dependent on favorable cover
dimensions. Cache version 8 / `PFR8` refreshes derived data, and diagnostics now
record the visible radius, complete slide-buffer size, evictions, preload
failures, render misses, and maximum resident-slide count.

The user-supplied flat red-on-black SPYCE artwork is deterministically resized
to 192x192 and packaged as the missing-art bitmap. It is used only after the
database/decoder confirms that an album has no usable cover; it is not a
loading placeholder for a real cover. Resource marker 28 forces deployment of
both the V7 plugin and this new bitmap.

The exact repeat-built V7 candidate is:

```text
build-intermediates/beta2-p11-pictureflow-v7-integrity-test.zip
size: 362413883 bytes
SHA-256: F623EDAD471B2014800CCC1FFA4A38F6BFFF281BF6404CB0E81306D08494D1B3

System image SHA-256:
F23105B760A1796236369A8C4DBE88F15533B7D483CD40703CB76EE3586B7DD7

Rockbox APK SHA-256:
8583BD93DA6B2E135617583486FD09C5F85DD1C5D5176D554617A68D3950A004

Rockbox resource archive SHA-256:
F24CD856C1159FE421D0A63DCDE1D15103749552DE63FA79C300A10934834478

PictureFlow plugin SHA-256:
E93797C2609D36816FEE77F3D22566D322976FCC7E80E1A9D708370C1E2B9CF4

SPYCE missing-art BMP SHA-256:
C3ADD4C69308370E2DEC3E87326CBE77DFEF2B1C77CB4AE5CC920D31C9D6FE30
```

Two package builds reproduced V7 exactly. Focused V7 validation passes `20/20`;
guarded writer and execution wrapper pass `7/7` each. Only `system.img` differs
from accepted Integrity V3, the extracted filesystem changes only Rockbox APK
and its mirrored resource archive, and no device was accessed during V7 build
or validation.

## Current handoff

- Priority/original gate: P11 / Gate 08. Historical P10 labels remain only in
  older artifacts.
- Branch/worktree: `beta2/08-pictureflow-cache-artwork` at
  `/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox`.
- Accepted firmware input: Integrity V3 SHA-256 `0e800f...f35c`.
- Runtime implementation: Rockbox submodule commit `f8348ad`.
- Exact physical candidate: P11 V7 SHA-256 `f623edad...d1b3`.
- Physical result: not yet tested.
- Integration status: **Ready for test**. Do not merge or mark passed until the
  complete focused physical order below succeeds and SD/cache evidence is
  reviewed.

## Focused physical test order

1. Boot normally to a responsive Rockbox root UI and allow resource extraction
   to complete.
2. Before launching PictureFlow, connect USB storage and verify internal
   `.rockbox/y2_resource_version.txt` contains `28` and installed
   `.rockbox/rocks/demos/pictureflow.rock` has SHA-256
   `E93797C2609D36816FEE77F3D22566D322976FCC7E80E1A9D708370C1E2B9CF4`.
   Turn USB storage off and return cleanly to Rockbox.
3. Launch PictureFlow from Shortcuts with the failed V3 cache still present.
   Require load stage 5 and the complete cache-version-8 rebuild to finish
   without `Could not load the empty slide`; do not interrupt it or remove
   power.
4. Find albums with known covers, including the album that previously showed
   narrow glitched pixels.
5. Include representative artwork already visible in Stock: at least one
   supported embedded cover, one oversized cover that requires bounded
   handling, one external `cover.jpg`, and one deliberately missing, malformed,
   or unsupported cover. Record which case each album exercises.
6. Scroll slowly across at least ten albums. Confirm the current cover and the
   three covers on each available side remain artwork rather than placeholders
   or blank slots.
7. Scroll away from a known cover, continue several albums, then scroll back.
   Repeat in both directions. The same cover must already be present immediately.
8. Scroll quickly forward and backward through a longer range. Stop on several
   albums and require stable, correct artwork with no glitched pixels.
9. Hold centre for one second, open `PictureFlow Main Menu`, run `Rebuild Cache`,
   and repeat the scroll-away/scroll-back check after it completes.
10. Exit PictureFlow normally, reopen it, and repeat the revisit check.
11. Restart the Y2, reopen PictureFlow, and confirm the same artwork remains
   stable without an unexpected rebuild or corruption.
12. Power off and return the SD card for diagnostic and cache-file verification
    before the branch can pass.

Stop the focused test if cache rebuilding freezes, artwork becomes narrow random
pixels, a known cover becomes a placeholder/blank slot, a cover appears only
after revisiting or waiting, PictureFlow becomes unresponsive, or an accepted
baseline feature regresses.

## V7 physical result and revised Beta 2 scope

V7 physically completed initialization and opened a fundamentally functional
carousel. It did not display the supplied SPYCE missing-art cover: genuinely
missing artwork remained plain black. Real covers also continued to load more
slowly than requested while moving through the carousel.

The project owner changed the Beta 2 scope after this test:

- PictureFlow's fundamental launch and carousel behavior are accepted.
- The SPYCE image must replace the plain-black missing-art cover in Beta 2.
- Faster adjacent-cover loading and preload-window tuning are deferred to Beta 3.

The V7 bitmap was an opaque 192x192 image stored in an alpha-capable 32-bit
extended BMP container. Rockbox did not produce a usable slide from that decode
path and `create_empty_slide()` correctly selected its emergency black fallback.
V8 preserves every supplied visual pixel while dropping only the unused alpha
byte and extended header. The resulting asset is an uncompressed top-down
192x192 24-bit Windows BMP:

```text
SPYCE missing-art BMP SHA-256:
B7FE4948C4EDC3094150580C705B90F90EF6D6007C6A93283A8B947B8D76197C

dimensions: 192x192
depth: 24-bit RGB
compression: none
decoded native bytes: 73,728
PictureFlow slide buffer: 92,160 bytes
```

Cache version 9 / `PFR9` prevents reuse of V7's derived black
`emptyslide.pfraw`. Android resource marker 29 forces the replacement bitmap and
V8 plugin to be extracted without packaging user configuration or cache state.
No carousel-loading logic changed between V7 and V8.

The exact repeat-built V8 candidate is:

```text
build-intermediates/beta2-p11-pictureflow-v8-integrity-test.zip
size: 362413309 bytes
SHA-256: 227C3EDED0EEE1E90D5DBFE9E56F979AA4AECB2FFC25619D4510810F15557768

System image SHA-256:
6BCC68B7982E06ECC905140292E9CC3CA73358BAD66D9F5D37C2F93BF6C66CA2

Rockbox APK SHA-256:
6051FA4D9643179E3E1F148792BDC0E120D09CE71B4BEEAAE92339EDCA8379C0

Rockbox resource archive SHA-256:
AD5C3E365C54A60473122BA58B91F670E35FA5BB7D9E28B92F7973389FA14491

PictureFlow plugin SHA-256:
ED3C27E3CA83EFAECCAE1F5FAF5F490BCBB8CA3F2EBACDDC7974C97E66D18ADB
```

Two package builds reproduced V8 exactly. Focused validation passes `21/21`;
guarded writer and execution wrapper pass `7/7` each. Only `system.img` differs
from accepted Integrity V3, and the extracted filesystem delta is limited to
Rockbox APK and its mirrored resource archive.

## V8 current handoff

- Branch: `beta2/08-pictureflow-cache-artwork`.
- Rockbox submodule source: `6af0c77`.
- Exact physical candidate: P11 V8 SHA-256 `227c3ede...7768`.
- Integration status: **Ready for test**. Do not merge or mark passed until the
  short placeholder-focused physical test succeeds.
- Superseded: the earlier V7 handoff and its twelve-step cache-speed test order.

## V8 placeholder-focused physical test

1. Boot normally to a responsive Rockbox root UI.
2. Launch PictureFlow and allow the cache-version-9 rebuild to finish without an
   empty-slide error or freeze.
3. Navigate to at least one album known to have no artwork. It must display the
   flat red-on-black SPYCE cover, never the emergency plain-black slide.
4. Confirm an album with real artwork still settles on its real cover and the
   SPYCE art is not used as a transient loading placeholder.
5. Exit PictureFlow, reopen it, and confirm the SPYCE missing-art cover remains.
6. Restart once and repeat the missing-art check. Cover preload speed is not a
   failure condition for this Beta 2 test; it is recorded for Beta 3.

## Final Beta 2 disposition

V8 flashed successfully with `STEP:DONE` and `PROGRESS:100`. Rockbox reached a
responsive root UI and PictureFlow opened its functional carousel. The SPYCE
missing-art slide still rendered as plain black.

The project owner accepted P11 as **Passed for Beta 2** and authorized merging
all branch work into `main`. The earlier V8 placeholder-focused test order is
closed by that explicit scope decision. The following are deferred to Beta 3:

- replace the plain-black missing-art slide with the supplied flat SPYCE art;
- preload adjacent real covers quickly enough that scrolling never exposes a
  temporary blank slide.

Preserved physical evidence:

```text
12_build_outputs/beta2-p11-pictureflow-v8-physical-evidence/evidence.json
flash log SHA-256:
7B922AE67586A5D0ADD6DFA941ECF241FF93ECB4FCD7124A102DDD32C231806E
```

Integration status: **Passed; merged into main**.
