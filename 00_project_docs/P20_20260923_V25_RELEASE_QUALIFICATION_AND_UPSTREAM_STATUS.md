# Beta V2.5 release qualification and upstream status — 2026-09-23

## Outcome so far

Reset RC5 is the accepted Beta V2.5 **runtime baseline**. Its exact archive is
frozen at 361,557,323 bytes with SHA-256
`eaaddacc76e8a07bddbbbc8f87867c28eabbc10b5487dfbead9cb89e77ad8bb9`.
It passed the guarded five-target write and full readback, clean Rockbox and
Stock 3.2 boots, both runtime suites, USB return, and the decisive
Stock-to-Rockbox round trip.

This does not yet approve a public installer. Runtime acceptance and delivery
acceptance are separate gates.

## Release safety acknowledgement

```text
Beta release: Y2 Rockbox Beta V2.5
Candidate source commit: b74c45ae5c118a65ece5248442347822fc747b64
Rockbox submodule commit: 5073cc9d380f8d01016ace6dceea89e0684038c1
Safety-gate document commit: eb3af6da5f07e191971e7cd2e2046e0a205cebd5
Safety-gate document SHA-256: 70ae0ba0f62e603d4324d9df2a271b2baf9b4263e2c2411436c361bcf742963b
Read by: Codex release qualification session
Read date/timezone: 2026-09-23 Australia/Sydney
Installation class: Class A update
Exact archive filename: Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-reset-rc5-TEST-ONLY.zip
Exact archive size: 361557323
Exact archive SHA-256: eaaddacc76e8a07bddbbbc8f87867c28eabbc10b5487dfbead9cb89e77ad8bb9
Updater + exact version: guarded updater source bd5fd6b6446bc7566119ce8b0b1032a9bbab9473; public updater pending
Operating system + version: macOS physical runtime pass; exact OS build to be captured in final delivery evidence
Actual format/erase/clean plan reviewed: PASS - no Format All, whole-user erase, or auxiliary runtime cleanup
Actual ordered write plan reviewed: PASS - UBOOT, BOOTIMG, RECOVERY, LOGO, ANDROID
Protected/runtime regions preserved: PASS
Offline validator result: PASS on macOS and Windows guarded release routes; 40 updater tests pass on each platform with the exact candidate injected
Exact distribution-path physical result: PENDING
First cold boot result: PASS on guarded development route, Rockbox root at 28 seconds
Second cold boot result: PASS on guarded development route
Recovery result: PASS - Stock 3.2 and Stock-to-Rockbox round trip
Catalogue download hash: PENDING
Mirror download hash or NOT ENABLED: NOT ENABLED
Known-bad hash denylist checked: PENDING final asset creation
Release owner approval: PENDING
```

No pending field is interpreted as a pass.

## Updater CE and GitHub audit

The current public discovery contract and the required safe installation
contract are not the same:

- Updater CE recognizes Y2 community firmware only when a release contains an
  asset named `rom_y2.zip`.
- Release classification comes from GitHub release metadata. A tag such as
  `v0.2.5-beta` marked as a GitHub prerelease is a prerelease; the filename does
  not make it nightly. The Updater CE UI presently groups prerelease, beta, RC,
  alpha and nightly content behind a misleading "Show nightly builds" option.
- The current community manifest routes Y2 Rockbox to the community mirror,
  not directly to `SPYCEMAGIC/Y2-Rockbox`. The mirror currently exposes Beta
  V1 assets, not this V2.5 candidate.
- Guarded-route PR `y1-community/Innioasis-Updater#45` is closed. Its discussion
  confirms that the public Windows path still expects the generic full-ROM
  contract, while update-only support is deferred.
- Updater CE 2.0.4 documents its Windows firmware route as SP Flash Tool
  `Format All + Download`. That is prohibited for this Class A update because
  the RC5 archive intentionally omits PRELOADER, partition tables, SEC_RO,
  CACHE and USRDATA and must preserve device-unique/runtime regions.
- Renaming RC5 to `rom_y2.zip` would make it discoverable but would not make the
  generic installer safe. It is therefore blocked.

Open project reports also show that users cannot currently identify a safe
Beta V2 install path. The release must not repeat that ambiguity: the eventual
V2.5 assets and notes must name an installer/version that has physically passed
the exact archive and platform route.

## Windows delegated audit

The T470 received an isolated Git bundle at commit
`73407925dda6bfcbb91dbcb5db78c8bc69291e1d` and an independent copy of the
exact RC5 archive. Windows reproduced both the 361,557,323-byte size and the
accepted archive SHA-256.

The first checkout correctly failed hash-bound validation because system Git
converted LF files to CRLF. A second isolated checkout with
`core.autocrlf=false` reproduced the pinned partition-table reference hash.
The old RC5 validator then stopped because it is coupled to macOS-only
inspected updater bytecode. That portability defect was not waived. A clean
guarded-updater checkout was built instead. An independent review then caught a
stale baseline selector: the release contract required Stock 3.2.0 while the
GUI still offered Stock 3.1.7 or old Beta V2. Commit
`bd5fd6b6446bc7566119ce8b0b1032a9bbab9473` removes those impossible choices,
requires an explicit Stock 3.2.0 confirmation in all three mirrored entry
sources, and makes the candidate fixture portable through
`Y2_V25_CANDIDATE`.

Windows byte-compiled the guarded modules, passed all 40 updater tests with its
own copied archive explicitly injected, then reproduced that archive's exact
361,550,344-byte size and SHA-256. The earlier Windows skip is no longer part
of the evidence. The copied archive also passes both the Class A validator and
update-only guard.

The resulting Mac and Windows release assets are byte-identical:

```text
Mac:     Y2-Rockbox-Beta-v0.2.5-UPDATE-ONLY.zip
Windows: Y2-Rockbox-Beta-v0.2.5-Windows-UPDATE-ONLY.zip
Size:    361550344 bytes
SHA-256: 7711d46a9ae259bf2d3960fdaabeb2c4e69fb7f450594391969028f3f9de3cf8
```

Both carry the exact six RC5 payload members. Only the deterministic release
manifest and checksum wrapper differ from the physically accepted test
archive. The guarded plan is still exactly UBOOT, BOOTIMG, RECOVERY, LOGO and
ANDROID, with MBR/EBR probes read-only and no preloader, format, whole-user
erase, userdata write or auxiliary reset.

The Mac launcher is now hash-bound to this exact RC5-derived release archive,
its eight-member sidecar manifest, and the already accepted RC5 writer chain.
Its repeatable offline physical-boundary validator passes 8/8 without device
access.

## Remaining release gates

1. Prove the macOS manual-file-selection path starts from a clean Stock 3.2
   flash and preserves all non-target partitions.
2. Run the already independently validated guarded contract on Windows, then
   repeat the clean Stock 3.2 to V2.5 physical test.
3. Re-download every proposed release asset anonymously and compare hashes.
4. Publish only after the owner fills the remaining acknowledgement fields.

Community-directory publication remains blocked until Updater CE has a
physically qualified Class A route. The safe immediate release shape, if the
platform tests pass, is explicit platform-specific `UPDATE-ONLY` assets plus a
compatible guarded updater—not a generic `rom_y2.zip`.
