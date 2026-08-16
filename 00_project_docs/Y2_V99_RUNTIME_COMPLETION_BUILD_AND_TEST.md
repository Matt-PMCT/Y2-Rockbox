# Y2 V99 Runtime-Completion Build and Test

Date: 2026-08-13

Status: deterministic build and all offline gates passed; no V99 device access;
awaiting the operator for the physical guarded flash

## Implemented V99 scope

- Package current native language binaries so menu labels and actions align.
- Move Volume Long-Press Track Skip to Playback Settings.
- Bind FM Radio and Bluetooth to explicit activities and delay launch until the
  triggering button is released.
- Make wheel vibration `0 ms` actively cancel pending Rockbox vibration.
- Save Time & Date through a validated current-boot root broker when Android
  denies the legacy app's direct `SET_TIME` request.
- Validate and atomically write PictureFlow PFRAW files, reject corrupt/short
  entries, and synchronously preload visible carousel art.
- Repair Stock first-connect USB prompting and suppress the sequence-specific
  hidden Stock-process crash/duplicate recovery on Rockbox disconnect.
- Preserve the user's current Rockbox configuration and selected theme while
  refreshing corrected resources.
- Restore accepted V88 LK behavior and add bounded boot/ready haptics at the
  earliest safe init/Android points. Immediate pre-kernel haptic and a fully
  seamless animation cannot be certified offline.

Deferred unchanged: Wi-Fi; public update-safe installer; power-button
hold/lock plus full-wheel unlock.

## Exact artifacts

```text
build-intermediates/rockbox-android-y2-v99-runtime-completion/rockbox-y2-v99-runtime-completion.apk
SHA-256: C41C8ADAC17BB75AA0718EE0F4EC5A96F120FBEECF30A5E7FC2D97A66CF7A36B

build-intermediates/y2-rockbox-system-prototype-v99-runtime-completion/system.img
SHA-256: F3D8200ABF4F4254AF05AD06F5D26FB593F795FEB76296FB9BB631953571CA2D

build-intermediates/y2-v99-runtime-completion-innioasis-full.zip
size: 362342141 bytes
SHA-256: 259CFE66B178B90C405BF2408C4CEC92A90BDE8C6014E66E39139E27BE59EB81
```

The package differs from accepted V88 only in `boot.img`, `recovery.img`,
`logo.bin`, and `system.img`. LK is byte-identical to accepted V88.

## Offline gates

- Runtime/source/APK/system/package: `9/9` passed.
- Proven guarded-writer binding: `7/7` passed.
- Execution wrapper and launcher: `7/7` passed.
- No device access and no physical execution occurred.

Exact launcher:
`../y2-rbox-toolchains/Launch Y2 V99 Guarded Flash.command`

## Next physical action

Advance one step at a time. The immediate step is to confirm the Y2 remains
fully off and disconnected, then launch the exact V99 guarded launcher. Stop at
the first `Arm the guarded V99 writer? [Y/N]` prompt and report that prompt.
Do not connect the Y2 yet.

After the guarded flash is separately approved and completes, first qualify a
no-button boot and identify the actual saved normal route before testing the
remaining V99 fixes individually. The previous V98 session last saved Stock as
the normal route, while the development package includes userdata; do not
assume the first no-button route without observing it.
