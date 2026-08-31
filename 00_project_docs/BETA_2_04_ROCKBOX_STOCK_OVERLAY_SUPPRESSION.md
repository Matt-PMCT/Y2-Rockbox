# Beta V2 Item 4 — Rockbox Stock-Overlay Suppression

Status: **V1/V2 PHYSICAL FAIL — V3 PARTIAL — V4 PHYSICAL FAIL — V5/V6 PARTIAL — V7 PHYSICAL PASS; P15 V1/V2 PHYSICAL FAIL — P15 V3 PHYSICAL PASS**

Branch: `beta2/04-rockbox-stock-overlay-suppression`

## P15 V1 integrated failure and V2 correction

P15 V1 retained P14's clean under-30-second Rockbox boot and working
sleep/wake, but failed the full USB return: upper-right vendor artifacts
remained after macOS eject/device return, and unplug produced
`Unfortunately, Y1 has stopped` before both faults cleared.

The accepted Overlay V7 USB guard is byte-identical in P14, and P12/P14 carry
the same privileged cleanup broker. The actual regression is P14's rewritten
`sbin/y2v40routeguard.sh`: unlike the accepted P12 guard, it no longer invokes
the system broker and exits at presentation release. SD request `56433856`
timed out because no privileged poller read its mailbox.

P15 V2 keeps P14's physically accepted title/animation/root path untouched
until presentation release. Rockbox and Boot Settings then remain in the same
guard process and run the current-boot-bound system broker continuously. Stock
retains its existing foreground isolation and exits. Only this guard member in
`boot.img` and `recovery.img` may change.

### P15 V2 locked candidate

- Package:
  `build-intermediates/beta2-p15-stock-overlay-regression-v2-p14-base-test.zip`
- Size: `362413946` bytes.
- SHA-256:
  `ABCC0FE6BD61BD7CCFA805E76718CACF852D867F8D85C69AFA493B405E36BAD5`
- Build source commit: `77ccfc06182e1e3770a9b3d5e5942009a31ea3ba`.
- Current local `main`: `2ce18f46ff99315360d57ab5fcc2fafd6d0a0d33`.
- Rockbox submodule: `4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab`.
- Focused validation: `20/20` passed.
- Guarded writer: `5/5` passed, twice-identical preflight.
- Manifest SHA-256:
  `3490DECD90795EB252A3FA76C21DBFE2F43F3E3FB1F8B0349B43B7C8EFA31A79`.
- Device action during build/validation: none.

The writer retains the accepted P14 five-target Download Only contract, exact
Y2 CID/geometry gate, prewrite MBR/EBR probes, and full readback verification.
It does not write the preloader, partition tables, cache, or userdata.

## P15 V1 final integrated regression

P15 reopens no implementation. It audits the accepted overlay V7 behavior after
all later Beta V2 work, including the physically passed P14 boot presentation,
has been combined. A fresh current-main build reproduced the accepted P14 APK
and every firmware payload byte-for-byte. The P15 package adds only its own
manifest and read-me metadata; the runtime delta from accepted P14 is empty.

- Candidate:
  `build-intermediates/beta2-p15-stock-overlay-regression-v1-p14-base-test.zip`
- Size: `362412840` bytes.
- SHA-256:
  `94076154E3CE383323DD3EA115FE4296E4B1B25EF0EA6AE86CB51325B2D0E467`
- Current local `main`:
  `2ce18f46ff99315360d57ab5fcc2fafd6d0a0d33`
- Build source commit:
  `58c2f436e5397d1d772cf21d580e7bfab74e4e27`
- Rockbox submodule:
  `4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab`
- Reproducibility: two complete assemblies byte-identical.
- Focused validation: `16/16` passed.
- Device action during build and validation: none.

Because the exact accepted P14 runtime is already installed, flashing the
metadata-only P15 repack would write identical bytes and is unnecessary. The
physical pass must instead exercise no-button Rockbox, the complete Rockbox USB
session latch and rearm path, Volume-Up Stock, Volume-Down Boot Settings and
saved-route dispatch. Every return must be responsive and free of Stock
overlays, upper-right artifacts, black stranding, and `Unfortunately, Y1 has
stopped` popups. P15 remains open until that combined matrix passes.

## Integrity V3 combined regression

Integrity V2 reopened this boundary only for saved-Stock plus Volume-Up
Rockbox: the wrapper could remain black or show an upper-right artifact even
though root selected Rockbox. Integrity V3 binds the mapped handoff to the
exact current boot and accepts success only after the real Rockbox activity is
foreground. The project owner then observed no artifact, black stranding or
sleep-timeout failure on that route, and USB return also remained visually
clean. V3 is the accepted P11-onward baseline.

## Observed baseline

- Stock media scanning stayed on the Stock route during the accepted item 3
  lifecycle.
- Rockbox did not show a persistent Stock media-scan screen, but a brief
  top-right SystemUI/menu artifact remained after USB storage return and cleared
  after cable removal.
- Runtime evidence contained no fatal exception, process death, or ANR.

## V1 focused change

- RockboxActivity now starts with Android's black fullscreen no-title theme.
- A black window remains behind the Rockbox framebuffer while its Surface is
  recreated.
- Immersive fullscreen ownership is reasserted on create, resume, and every
  return of window focus, preventing the USB/SystemUI edge layer from remaining
  above Rockbox.
- Stock-route media scanning and storage services are unchanged.

Only `system.img` changes from the physically accepted v6 package. Boot,
recovery, LK, logo, USB broker, cache, userdata, and partition layout are
byte-for-byte preserved.

## Locked candidate

- Package: `build-intermediates/beta2-04-overlay-v1-test.zip`
- Size: `362365839` bytes
- SHA-256:
  `CD7FE55BCDD8DB8280D39E62664EE33ACFC44D02913335CFC19C8C15AB4AFBED`
- Focused validation: `6/6` passed.
- Guarded-writer validation: `9/9` passed.
- Confirmation phrase: `FLASH OVERLAY V1`.

## Physical acceptance

1. Flash the exact locked candidate through its guarded launcher.
2. Boot no-button Rockbox and complete one USB enable, Mac eject, disable, and
   unplug return.
3. Rockbox must reclaim the full screen without a Stock prompt, top-edge/menu
   artifact, frozen background, or persistent SystemUI layer.
4. Boot Volume-Up Stock and confirm its normal media-scan/storage prompt still
   appears and can complete.

Do not close checklist item 4 until all four gates pass on hardware.

## V1 physical failure

- Rockbox boot, first USB screen, storage enable, and both Mac mounts passed.
- After both volumes were safely ejected, disabling storage remained forever
  on `Rockbox Restoring storage...`; input, cable removal, and sleep/wake did
  not restore the UI.
- SD evidence proves the route process committed `MEDIA_MOUNTED`, but the new
  Rockbox process retained a stale cross-process `MEDIA_UNMOUNTED` preference.
  Both live volumes were mounted and readable, yet the stale preference made
  all 20 Rockbox storage-gate checks fail.
- No crash, ANR, filesystem fault, or missing mount caused the failure.

Preserved evidence:
`Progress logs/beta2-04-overlay-v1-physical-failure/evidence-summary.md`.

## V2 correction

- Preserve V1's Rockbox-only black fullscreen/immersive ownership.
- Treat verified live mounted/read-write primary storage plus the expected
  readable SD volume as authoritative after USB return.
- Use the persisted return candidate when fresh, but never allow Android
  4.4's stale cross-process preference cache to deadlock a verified mount.
- Build identity: `1.0-beta2-04-overlay-v2`, version code `101`.

## V2 locked candidate

- Package: `build-intermediates/beta2-04-overlay-v2-test.zip`
- Size: `362365841` bytes
- SHA-256:
  `C244131A6FE86E0F51ADD48C59F673ECBC7F7CB79A4B6050A34EAF1B4B630C14`
- APK SHA-256:
  `A8AE5CEB569405AC7E44465A3B63D9AE1F8C1A9626D191EDB829BA0C446ADBA6`
- System SHA-256:
  `632A4D07FCA538BD2A9C33D96FA5A81414013B11A7E48E2118F01018C47CEE2E`
- Focused validation: `6/6` passed.
- Guarded-writer/launcher validation: `9/9` passed.
- Confirmation phrase: `FLASH OVERLAY V2`.

Only `system.img` changes from the physically accepted v6 package. Boot,
recovery, LK, logo, cache, userdata, preloader, partition layout, USB broker,
and Stock services remain unchanged. Physical acceptance must repeat the V1
Rockbox lifecycle through a responsive root return, then prove normal Stock
media-scan/storage behavior.

## V2 physical failure

- Guarded flash and no-button boot completed, but Rockbox required about
  64 seconds to reach its root UI. That duration is now a separate Beta V2
  release gate with a sub-10-second target and 15-second maximum.
- USB Storage appeared in about three seconds, enabled normally, and mounted
  both internal storage and `SD_CARD` on macOS. Both were safely ejected.
- Disabling storage again remained indefinitely on
  `Rockbox Restoring storage...`; cable removal did not recover it.
- Live ADB proved both volumes were mounted read/write and Rockbox's main,
  route, and boot-route processes were alive. There was no filesystem failure,
  crash, or ANR.
- The route process authenticated `rockbox` and requested the relaunch at
  `312975 ms`. The new main process then read `selected=unset`, `route=unset`,
  `rockboxLaunchAllowed=false` and denied `RockboxService` at `313621 ms`.
  The shield waited for a framebuffer that the denied service could never
  produce.
- The V2 storage repair was therefore not reached. Android 4.4's
  `MODE_MULTI_PROCESS` preference cache had overwritten a second class of
  transient state: relaunch authorization itself.

Preserved evidence:
`Progress logs/beta2-04-overlay-v2-physical-failure/evidence-summary.md`.

## V3 correction

- Keep V1's black fullscreen/immersive ownership and V2's live-mount check.
- Arm each explicit Rockbox launch through the existing boot-route
  `ContentProvider`, whose dedicated `:bootroutes` process serializes the
  authorization before `RockboxActivity` starts.
- Bind authorization to the current kernel boot ID, exact Rockbox route, and a
  15-second freshness window. A missing, stale, wrong-boot, or wrong-route
  authorization fails closed.
- Have the new Rockbox process adopt that Binder authorization before its
  launch guard runs.
- Move Rockbox process PID/health/relaunch bookkeeping into
  `y2_rockbox_process_state`, preventing main-process commits from rewriting
  route/USB preferences.
- Leave USB-return completion with the route process after the first real
  Rockbox framebuffer, so the new main process never writes stale route state.
- Build identity: `1.0-beta2-04-overlay-v3`, version code `102`.

Android source commit:
`22c886c38d20f7d574201d9011255577ad7d8654`.

## V3 locked candidate

- Package: `build-intermediates/beta2-04-overlay-v3-test.zip`
- Size: `362367717` bytes
- SHA-256:
  `DE18D37C1CFF44F509E7168FB97D334D51ADAD25393E1D8024B2B4A8A8AFF0F2`
- APK SHA-256:
  `815B4EF5AF66053034FE72D3CAB707421391C07988368CFDFAFC1F9E301E9702`
- System SHA-256:
  `31BD92E71C8C6E1E41CEB0BBFE7B6BC232D359A81218C6F71B03DC33C63AED6F`
- Focused validation: `12/12` passed.
- Guarded-writer/launcher validation: `9/9` passed.
- Confirmation phrase: `FLASH OVERLAY V3`.

Guard identities:

- manifest:
  `58034393401676D2A6FFB0FD55B4771BD618BEB2182C6DEEC7A7B4228C1D3E5B`
- binding:
  `B1EF45D8BF300398FE5845576F97447EFED2DE5E61BA89FFAF7EC549DA29CD1F`
- execution wrapper:
  `D6C458AEDB578F54A8FEE9A3DFDD4C6B9BF06624A7C0047B595B098FD0A8EE13`
- launcher:
  `D24A08AD319CF1E0504D100B7D04276FC418C6B53842FC9E8B144BA57137AB0F`

The package reproduced identically across two builds. Its legacy Android 19
source compiled cleanly, both APK readbacks from the ext4 image are exact, the
filesystem check is clean, and the sparse image contains no FILL chunks. Only
`system.img` changes from accepted v6. The guarded plan is the exact 12-entry
Download Only order, PRELOADER last, complete extracted-payload rehash, exact
Y2 CID/geometry, no whole-USER erase, no protected auxiliary resets, and no
device access during validation. A real launcher invocation was supplied `N`
and stopped after offline preflight without device access.

Physical acceptance must repeat the Rockbox enable -> Mac eject -> device
disable lifecycle and return promptly to a responsive root UI. It must then
prove Stock still receives and completes its normal media-scan/storage prompts.

## V3 physical partial pass

- The exact guarded flash completed successfully. No-button boot reached the
  Rockbox root UI.
- USB Storage enabled normally and both Mac volumes mounted and were safely
  ejected. Disabling storage showed `Rockbox Restoring storage...` for about
  three seconds, then returned to a responsive Rockbox root UI. This resolves
  the permanent V1/V2 restore deadlock.
- Volume-Up Stock completed the full USB enable, eject, disable, media-scan, and
  unplug lifecycle normally.
- Item 4 remains open because Rockbox briefly retained upper-right SystemUI
  artifacts after device-side storage disable. Cable removal produced a brief
  popup and cleared the artifacts.
- SD evidence found no crash, ANR, fatal exception, process death, or filesystem
  fault. It instead proved two ownership races: Android reset Rockbox's decor
  visibility to zero, and a stale cross-process preference snapshot hid the
  route shield before the real framebuffer was ready.

Preserved evidence:
`Progress logs/beta2-04-overlay-v3-physical-partial/evidence-summary.md`.

## V4 correction

- Retain route-process USB-return ownership when a stale main-process
  preference snapshot arrives, keeping the shield alive until a real Rockbox
  framebuffer is ready.
- Apply fullscreen/immersive flags to the route-shield window itself.
- Reapply Rockbox fullscreen ownership after `setVisible`, post-resume, focus,
  new-intent, and framebuffer lifecycle changes, with bounded settle passes.
- Record requested, observed, and window flags in the marker for exact physical
  diagnosis.
- Build identity: `1.0-beta2-04-overlay-v4`, version code `103`.

Android source commit:
`da7622311dc52591b6ad430e54d9c7f816810452`.

## V4 locked candidate

- Package: `build-intermediates/beta2-04-overlay-v4-test.zip`
- Size: `362368426` bytes
- SHA-256:
  `78E543B16209AB7D253C50DE6C259279CC7E6E0FEE53871294E86DB4E0030912`
- APK SHA-256:
  `D366AC2C5C5D63C6E86F9B5249F0733DB1F323319BE712B73826A0534F881A95`
- System SHA-256:
  `F8FAE0DF5CB5CB661B8D821B57E9E19204A211536C9DCA5B65D1E1313B3C0001`
- Focused validation: `14/14` passed.
- Guarded-writer/launcher validation: `9/9` passed.
- Confirmation phrase: `FLASH OVERLAY V4`.

Guard identities:

- manifest:
  `B2874E27E054ACEE5CA753693648013F9456CA7122801438732ED624E8F195AA`
- binding:
  `D37A98635BC77F1F3954A87D7A42EA8A04C5136B3A5E269B78CAFE19B5545D5C`
- execution wrapper:
  `9A7F76E617195F94903920F2BBB22E1BF499B51E8A8A61398B627BC8E7361C68`
- launcher:
  `4FED54F811209BC371853C15859936DB78D07D617D836D4ABA85E25736D5DABE`

Only `system.img` changes from accepted v6. Physical acceptance requires a
clean Rockbox USB return with no upper-right artifact or popup before or after
cable removal. Item 4 remains open until that exact lifecycle passes.

## V4 physical failure

- The exact guarded flash completed successfully and no-button boot reached the
  Rockbox root UI.
- USB Storage appeared in about three seconds, activated normally, and exported
  both volumes. Both were safely ejected on macOS.
- Device-side disable changed the button back to `Turn on USB storage`, but no
  restoring shield appeared. The USB screen and upper-right artifacts remained
  after ten seconds while the cable stayed connected.
- Cable removal caused a brief black screen, then returned a responsive Rockbox
  root UI and cleared the artifacts. V3's brief popup did not recur.
- V4's fullscreen repair worked: every recorded lifecycle pass observed the
  requested flags `5895`. The failure occurred earlier because Binder launch
  authorization expired without transferring USB-session readiness to the
  route process. The route process therefore ignored `MEDIA_EJECT` and
  `MEDIA_UNMOUNTED`, never armed return, and only Android's physical-unplug
  relaunch restored Rockbox.

Preserved evidence:
`Progress logs/beta2-04-overlay-v4-physical-failure/evidence-summary.md`.

## V5 correction

- Publish native Rockbox USB-session readiness to a dedicated store in the
  existing single-owner `:bootroutes` Binder provider.
- Bind that readiness to the current kernel boot ID and exact Rockbox route.
- Let the long-lived route receiver query the authority at any later USB
  export, independent of the intentionally short-lived launch authorization.
- Keep legacy SharedPreferences readiness only as a provider-failure fallback.
- Preserve all V1-V4 fullscreen, mounted-storage, launch-authorization, and
  shield-ownership repairs.
- Build identity: `1.0-beta2-04-overlay-v5`, version code `104`.

Android source commit:
`aef3961f341244ee44cc269cec91675aa792989c`.

## V5 locked candidate

- Package: `build-intermediates/beta2-04-overlay-v5-test.zip`
- Size: `362369496` bytes
- SHA-256:
  `F9426CCBEB69CAA776228D341EC7F4D529ACDF38EF9CD1A03BF2BA4CC1BB25F8`
- APK SHA-256:
  `A0E209EA40FE04C68F542609B50ABEE6DA0FC5CE5956935B72AA2EE7F2EF037D`
- System SHA-256:
  `7FF96B2A7E1E969FC687B56C75E7DE9AE4A855FA70A394C5981197392FFCFC21`
- Focused validation: `16/16` passed.
- Guarded-writer/launcher validation: `9/9` passed.
- Confirmation phrase: `FLASH OVERLAY V5`.

Guard identities:

- manifest:
  `F7758DCF409E3C90F5F1D6501EB4EE7E206D097ACE53E49D360F5CA868A02BB4`
- binding:
  `3EF630CC5B42A9F45D879E3307EEECB58CB85024B37ED24F0C63944181660BCA`
- execution wrapper:
  `9D8CAA23C0A809B6F5276B94FB1B3680342B4EDAE954632BABD5E5B77C5E09F4`
- launcher:
  `F53166A6B9A090CA903DC0BC39B9B982CB611D7A0CA896E40325D4958E1F5920`

Only `system.img` changes from accepted v6. Physical acceptance repeats the
Rockbox USB lifecycle and requires the device to leave the USB screen and
return to a clean responsive root while the cable remains connected.

## V5 physical partial pass

- Rockbox returned from `Rockbox Restoring storage...` to a responsive root in
  about three seconds while the USB cable remained connected. The V4 return
  regression is fixed.
- Upper-right vendor status artifacts remained after the return.
- Cable removal produced `Unfortunately, Y1 has stopped`; the popup and the
  upper-right artifacts then disappeared together.
- SD evidence showed the route-owned framebuffer and root-ready handoff
  completed correctly. It also showed `BatteryMonitor` redundantly relaunched
  an already foreground Rockbox activity on unplug.
- Historical V78 evidence identifies the vendor `Y1Application` startup of
  `StateBarService` and its crash path through disabled Stock activities. The
  existing root USB guard's unplug-time `am force-stop com.innioasis.y2`
  explains why both visible faults cleared together.

## V6 correction

- Add a narrow USB-cleanup request/response mailbox to the existing
  `:bootroutes` Binder provider. Requests are accepted only from Rockbox;
  responses are accepted only from root/system/shell; both are bound to the
  current kernel boot ID and exact request ID.
- Have the existing root system broker process the request with
  `am force-stop com.innioasis.y2` and acknowledge only after the command
  succeeds. The package is not disabled, so Stock, Bluetooth, and FM remain
  available.
- Keep the fullscreen Rockbox return shield present until a real framebuffer,
  Rockbox root readiness, and the matching root cleanup acknowledgement have
  all arrived.
- Skip the Android unplug relaunch when Rockbox is already the foreground
  activity, avoiding the V5 pause/new-intent/resume disturbance.
- Build identity: `1.0-beta2-04-overlay-v6`, version code `105`.

Android source commit:
`d8d95d0de1792e05ebc0f8e09bebfb5f70ca9dae`.

## V6 locked candidate

- Package: `build-intermediates/beta2-04-overlay-v6-test.zip`
- Size: `362373592` bytes
- SHA-256:
  `FEED939F3CAC7E99EF631AAD0F844DC7D9565AF243254FA7CC4C53B0E134F266`
- APK SHA-256:
  `32E98AB9D0BA964E909CD347DC885FB0F1F7236B4BD27E24F98016B8F4817D6D`
- System SHA-256:
  `7D1D0BF12106694FC216C4FB2D7AD3A59F44D30E832ACE702FEB322CE6C5A55D`
- Focused validation: `10/10` passed.
- Guarded-writer/launcher validation: `9/9` passed.
- Confirmation phrase embedded in the guarded launcher: `FLASH OVERLAY V6`.

Guard identities:

- manifest:
  `A401ED4D843322701352316DBA89E8FF8A448B6A0671ECAE6E8FCDE53A34005A`
- binding:
  `F8CA0CC86756D33090AA4B845DB24D808AD200D9597819D9167F37762D2692B9`
- execution wrapper:
  `97C923C3D3C7BA822360AC08BE1661E8843E38A9A698CB235DA3A233FA553D9B`
- launcher:
  `5CCBAB3A8923A3C0DBAD2FB9B3CFD5789DD70D3BFA7B649BEA5A46E2BB04EB9D`

Only `system.img` changes from physical V5; every non-system partition is
byte-identical. Physical acceptance is strict: after device-side USB disable,
Rockbox must return while the cable stays connected with no upper-right
artifacts. Cable removal must leave Rockbox foreground with no Y1 crash popup.

## V6 physical partial pass

- USB Storage appeared after about three seconds, enabled normally, and
  returned through the restoring shield to a responsive Rockbox root UI.
- Root acknowledged hidden-Stock cleanup request `201432` before the shield
  released. No upper-right artifact or `Unfortunately, Y1 has stopped` popup
  appeared, so V6's visual and crash-dialog suppression passed.
- The USB Storage screen then resurfaced while the same cable remained
  attached. Physical unplug returned Rockbox to the foreground.
- Root-broker evidence proved that disabling mass storage briefly cycled USB
  from `CONFIGURED` to `DISCONNECTED` and back to `CONFIGURED`. The broker
  cleared its prompt latch on the transient disconnect and mistook the
  reconfiguration for a new cable insertion.

Preserved evidence:
`Progress logs/beta2-04-overlay-v6-physical-failure/evidence-summary.md`.

## V7 correction

- Keep a Rockbox-only latch for the complete physical cable session.
- Do not reopen USB Storage when a short disconnect/reconfigure cycle occurs
  after storage is disabled; retain the completed prompt state and log the
  suppression.
- Rearm only after five consecutive disconnected polls, allowing the next real
  cable insertion to open USB Storage once.
- Preserve Stock's existing immediate prompt-reset behavior and V6's hidden
  Stock cleanup gate exactly.
- Change only `sbin/y2v39usbguard.sh` in `boot.img` and `recovery.img`. V6's
  system image, Rockbox APK, kernel, settings, music/data images, and all other
  partitions are byte-identical.

## V7 locked candidate

- Package: `build-intermediates/beta2-04-overlay-v7-test.zip`
- Size: `362376089` bytes
- SHA-256:
  `2ECCD463BECF733B2D222A23B6250DBF37403F0B8EF0B2FFF903845975CEE2EF`
- System SHA-256 (unchanged from V6):
  `7D1D0BF12106694FC216C4FB2D7AD3A59F44D30E832ACE702FEB322CE6C5A55D`
- Focused validation: `12/12` passed twice around a deterministic rebuild.
- Guarded-writer/launcher validation: `9/9` passed.
- Confirmation phrase embedded in the guarded launcher: `FLASH OVERLAY V7`.

Guard identities:

- manifest:
  `CD806FDDB2DA659FF08A1BB540942944E96ACC30F2A7049105104767FD2740D4`
- binding:
  `44FA31FD6E5582C1B287BD82C8C3DAE10B844A3AA372F4429A9344F87016D688`
- execution wrapper:
  `AF73A2910D28C913CD1C9DB5A55CC6BB2AB7B62F8C205832E28DAEFBE94952ED`
- launcher:
  `4A6F839A6F7DA356D5CFDF25838E94C430A4C9F4AE7A085485DC29FCDE766992`

Physical acceptance must complete one Rockbox USB enable/disable cycle, then
remain cable-connected for at least ten seconds without USB Storage returning.
There must be no upper-right artifact or crash popup. After a real unplug and
five-second wait, reconnecting must open USB Storage exactly once.

## V7 physical pass

- The guarded flash completed with `STEP:DONE`, `PROGRESS:100`, verified
  partition tables, and no PRELOADER rewrite because the existing image was an
  exact match.
- No-button boot reached the Rockbox root UI.
- The first cable connection opened USB Storage in about three seconds.
- Both Mac volumes mounted and were safely ejected. Turning storage off showed
  `Rockbox restoring storage...` for about six seconds, then returned to a
  responsive Rockbox root UI.
- With the cable still connected, Rockbox remained foreground for more than ten
  seconds without USB Storage returning, upper-right artifacts, or a crash
  popup.
- Physical unplug left Rockbox foreground and functional with no visible
  disturbance.
- After a stable unplug interval, reconnecting opened USB Storage once in about
  three seconds.
- SD evidence confirms the V7 broker identity, two successful `root-start`
  operations for two physical cable sessions, and exactly one rearm after five
  stable disconnected polls. There was no third launch within the first cable
  session.
- V6's cleanup request `199503` completed before the route shield was removed.
  No Rockbox/Y1 crash, actual ANR, or filesystem failure was recorded.

Preserved evidence:
`Progress logs/beta2-04-overlay-v7-physical-pass/evidence-summary.md`.

Beta V2 checklist item 4 is accepted. Further boot-duration work belongs
to checklist item 1, not this completed branch.

## P15 V3 final integrated regression candidate

The final integrated P15 V2 regression proved Overlay V7's USB return and
session latch still worked after P14, but exposed one narrower presentation
gap: upper-right vendor artifacts remained visible while Rockbox USB Storage
was actively enabled. Active Stock USB was clean. Returned evidence confirmed
the privileged post-return cleanup completed and the old Y1 crash popup was
gone.

V3 keeps that accepted return path and changes only the existing root USB guard
in boot/recovery. The guard now suppresses `com.innioasis.y2` before exposing
the SystemUI USB activity and whenever the package restarts during the complete
Rockbox-only latched cable session. Stock route behavior is untouched. The
twice-reproduced candidate SHA-256 is
`D6C9319550B681DB007CA0BD86F0AE4FA998B8B54E57DB0D66796DEB87983BA5`;
focused validation passes `19/19` and the guarded writer passes `5/5`. P15 V3
then passed the complete integrated physical matrix. Active Rockbox USB stayed
artifact-free beyond ten seconds; disable, cable-attached wait, unplug,
reconnect and the second unplug remained clean; Stock USB remained unchanged;
three consecutive cold Boot Settings entries passed; saved Stock and Rockbox
dispatch and final sleep/wake passed. Full evidence is preserved in
`Progress logs/p15-v3-physical-pass/evidence-summary.md`.

The final power-down animation was visually imperfect but shutdown completed.
The project owner accepted it for Beta V2 and explicitly assigned repeated
power-down presentation verification to Beta V3. P15 is physically passed.
