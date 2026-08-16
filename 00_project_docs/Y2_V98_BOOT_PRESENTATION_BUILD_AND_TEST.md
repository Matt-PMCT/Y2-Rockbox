# Y2 V98 Focused Boot-Presentation Build and Test

Date: 2026-08-10

Status: offline gates passed; no V98 device access; Y2 fully off and
disconnected

## Purpose

V98 is a focused response to V97's failed first-boot presentation gate. It is
intended to show the normal-brightness SPYCE animation as the first visible
content and hand directly to the selected UI, without an initial lit-black
interval, dimming, a black gap, a static SPYCE frame, or a Rockbox title.

It does not change the three deferred items: power-button hold/lock with
full-wheel unlock, Wi-Fi, and the public update-safe installer.

## Implemented repair

- Suppress exactly two early LK backlight-enable calls so black normal-logo
  slots do not appear as a lit-black screen.
- Start the Rockbox Android route before boot completion while retaining the
  writable-storage readiness gate.
- Decode all 39 animation frames before the Android overlay is attached.
- Keep the boot overlay visible through native Rockbox startup and remove it
  only after the root menu's first completed draw.
- Suppress native Rockbox boot/title rendering on Android.
- Preserve the fixed Volume-Down Boot Settings route, Volume-Up Stock route,
  both-volume fastboot safety, charging/error logo slots, and accepted kernels.

## Exact artifacts

```text
build-intermediates/rockbox-android-y2-v98-boot-presentation/rockbox-y2-v98-boot-presentation.apk
SHA-256: ADCE6DC18BFF0B288BE76012D6E5823111971A0D8DE8458C7C68D175DEE761C7

build-intermediates/y2-rockbox-system-prototype-v98-boot-presentation/system.img
SHA-256: 27248737C177634C132B02E8ED46045D9A3CABA9459687379C184316F6FF171E

build-intermediates/y2-v98-boot-presentation-innioasis-full.zip
size: 362,338,595 bytes
SHA-256: 32500A9CAA3F86FBB02B68388F8CD3A20186EF8CDD5D4A0B6ED4B50D5D1C7237
```

Relative to accepted V88, the full package differs only in `lk.bin`,
`boot.img`, `recovery.img`, `logo.bin`, and `system.img`. The LK difference is
exactly eight bytes across two NOP patches. The boot and recovery kernels both
remain exact with SHA-256
`B026B2859E9BF977ECA0B5F8506F67024143FBADB18E9C28C23F5E7B6A51118D`.

## Offline gates

- Focused source, image, identity, and package validation: `9/9` passed.
- Guarded-writer binding and fail-closed validation: `9/9` passed.
- Execution wrapper and launcher validation: `10/10` passed.
- Exact package-member manifest SHA-256:
  `01BC0B48C9DB4A2B6B1E288214DE00CFF31BA19B08FC1CCEA261EFCEE7B222A7`.
- Exact execution wrapper SHA-256:
  `F2422BFCF8BC1D2D1515D565DAF890D6F442C89E17C3D70E6EF961F6F25F3444`.
- Exact launcher SHA-256:
  `9DF9A7E4A2BF74906C04DDC4741C33EB367A751D86D5643AD1587529BE5F34A7`.

The guarded plan writes the same 12 entries in the proven order with
PRELOADER last, exact CID/geometry checks, complete extracted-payload rehash,
no whole-user erase, and no protected auxiliary reset. The ordinary
InnioasisUpdater is forbidden.

## Physical acceptance sequence

Advance only one operator step at a time and record the result before exposing
the next step.

1. With the Y2 fully off and disconnected, run the exact V98 launcher through
   offline preflight to its first arm prompt.
2. After explicit operator confirmation, arm the launcher; connect the still
   powered-off Y2 only when the launcher instructs.
3. Require `STEP:DONE`, `PROGRESS:100`, and `Flash complete!`, then disconnect.
4. Cold-boot with no button and judge only the visual gate first: the first
   visible content must be the smooth, standard-brightness animation, followed
   directly by the Rockbox root UI.
5. If that passes, separately cold-boot Volume Up and require the same direct
   animation-to-Stock handoff.
6. If both presentation gates pass, resume the remaining non-deferred V97/V98
   physical feature checklist. Any static, dim, black-gap, title, or menu
   artifact frame fails the gate and pauses further qualification.

No physical V98 step had started when this record was written.
