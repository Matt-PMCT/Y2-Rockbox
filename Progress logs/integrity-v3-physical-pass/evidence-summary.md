# Integrity Baseline V3 Physical Evidence Summary

Date: 2026-08-21 (Australia/Sydney)

Result: **PASS**

The project owner completed the focused Integrity V3 test on the exact package
SHA-256
`0e800fdbc28231dbf3dea3b64580cd3799b03ce290396eb7b8098d21f3e9f35c`.
The Y2 was powered off and the microSD returned to the Mac before evidence
review.

## Flash evidence

- MT6582 Y2 and eMMC CID
  `4e58324d15010046e0f5444d42063522` matched.
- All 12 intended targets completed; matching PRELOADER was skipped.
- MBR, EBR1 and EBR2 readback passed.
- No protected auxiliary reset, protected-range write or whole-USER erase was
  performed.
- Flash log SHA-256:
  `cde795162afa3a54008eda798cd66652c76f9093b4ae52f6126441f43bc5a07a`.

## Physical observations supplied by the project owner

- No-button Rockbox boot passed.
- V3 clock save and cold-boot persistence passed. The immediate post-flash
  reset was expected because the complete development package rewrote
  `USRDATA`.
- Boot Settings saved Stock as normal and derived Volume Up as Rockbox.
- No-button Stock and saved-map Volume-Up Rockbox boots passed without the V2
  upper-right artifact, black stranding or sleep-timeout failure.
- Both USB volumes mounted and safely ejected; disabling USB returned cleanly
  to Rockbox; unplug retained Rockbox foreground.
- Post-USB wheel/navigation input produced no Stock key tones.
- Known-track playback and final route/power smoke checks passed.

## Session identity and portable manifest digests

Digest method:

```sh
find . -type f -exec shasum -a 256 {} + | LC_ALL=C sort | shasum -a 256
```

| Session | Files | SHA-256 |
|---|---:|---|
| `20260821-203853-rockbox-route-18d7148a-7f2a-4bec-9f0d-d14002e7190e-116` | 79 | `a4d99601689b1b99060fa53ff669905ce9897e425cc096a995456df6bae56bf6` |
| `20260821-204256-rockbox-route-42bca802-062a-43e3-9a16-95324866e8b8-116` | 83 | `96af5fa656509821f2dcb9224f28e53288f862675c66ad6f0261669cac02d7b5` |
| `20260821-204424-settings-route-b7ee1e17-5dbd-49d4-a062-2aaaafb7aaa6-108` | 87 | `5c2989646929e3f2c75c1e78f965fca3334b127c712a284e51877a66cd846456` |
| `20260821-204503-stock-route-99a2b86f-6345-4fad-9a5a-7c514bfe10ff-116` | 91 | `e8f3d85634a06b4a287201e23606e49fc81d823a60ee9e0d7bb23d10757ce0be` |
| `20260821-204608-rockbox-route-46e82c52-4eb0-444f-b958-594cb210d0d9-116` | 95 | `cbb9b3f725001c7437d48432bab3c0ab60b799fb79745566c0a2b31bbd6d739c` |

Cumulative runtime marker SHA-256:
`6cfbd4f9e5853ea6f4786a12da22d48c94fc3caa0fc0a212e111c87d432e72dc`.

## Decisive log evidence

- Every new summary identifies
  `build=y2-beta2-integrity-v3-current-boot-route-proof`.
- The second no-button boot records
  `date=Fri Aug 21 20:42:56 GMT 2026`, proving the newly saved clock persisted
  across the V3 power cycle.
- Boot Settings records
  `normalBoot=stock volumeUp=rockbox volumeDown=settings`.
- The mapped Rockbox session records physical `settings`, effective `rockbox`,
  saved `volume_up`, and exact current boot ID
  `46e82c52-4eb0-444f-b958-594cb210d0d9`.
- The route result records `dispatch=success`,
  `successful_phase=actual-target-foreground`,
  `target_foreground_validated=yes`, and
  `target_component=org.rockbox/.RockboxActivity`.
- Rockbox feedback isolation records both observed suppression values as `0`,
  `activeAfter=true`, and framebuffer input as
  `implicitHaptic=false implicitSound=false`.
- V3 current-session state records `rapidRockboxFailures=0` and
  `relaunchBlocked=false`.

The direct non-exported SystemUI USB launch logs a `SecurityException`, then
the authoritative root broker handles the request. The complete USB lifecycle
passed physically. This is accepted diagnostic fallback noise, not a failed
gate.

Raw device captures remain on the project owner's removable media/local
archive and are intentionally not committed. This summary and the session
manifest digests preserve the immutable evidence identity without adding about
100 MB of cumulative raw logs to Git.
