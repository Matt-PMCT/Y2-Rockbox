# Beta V2.5 release qualification and upstream status — 2026-09-23

## RC6 qualification update

RC6 supersedes the rejected RC5 bytes for all further testing. The exact Mac
and Windows qualification archives are byte-identical, 361,551,368 bytes, with
SHA-256 `8fe4d258ad70994f89113a873356402712b0c8ef258f4c1f6c6d372e510bfc54`.
They are explicitly marked `QUALIFICATION CANDIDATE - NOT FOR PUBLICATION` and
`publication_authorized=false`.

RC6 changes only boot and recovery relative to RC5. It performs the bounded
seven-component early Stock isolation described in
`P20_20260923_V25_RC5_CLEAN_STOCK_FAILURE_RC6_PLAN.md`; LK, logo, system,
kernels, Rockbox and Stock 3.2 payloads remain frozen. Independent package
review, deterministic rebuild, the Mac Class A validator, 20 updater tests,
launcher preflight, helper runtime-import validation and Windows five-target
stage validation all pass offline without device access.

Frozen pins:

- firmware source commit: `ee669ca726c5d6dc20a8ffbaba818a9a19cfe6ed`;
- guarded updater source commit: `7c400bfe3f1324c1b11e71cfa18d55cac0e82737`;
- Mac helper: 19,378,800 bytes, SHA-256
  `01173c70f425a6b4ffe4b4b1ade43edbe7ac4ed03c83804bf4030504f5205c68`;
- embedded manifest: 6,324 bytes, SHA-256
  `0a460fee85e23b4361601e33b6ba3d4a3cc9c9b8a81e6e21b2be69a65602a193`.

Publication remains blocked pending genuine Stock 3.2-to-RC6 physical passes
on both macOS and Windows. The RC5 sections below are retained as historical
failure evidence and are not current release instructions.

## Outcome so far

**2026-09-23 correction:** Reset RC5 is rejected for publication. The
conditioned-device runtime pass below did not begin from a genuine Stock 3.2.0
state. The required clean-Stock manual-selection path later wrote and read back
all five targets correctly but booted with persistent upper artifacts. See
`P20_20260923_V25_RC5_CLEAN_STOCK_FAILURE_RC6_PLAN.md`. All RC5 acceptance
language below is retained as historical audit context only and is superseded
by this correction.

Reset RC5 was the provisionally accepted Beta V2.5 **runtime baseline**. Its
exact archive is frozen at 361,557,323 bytes with SHA-256
`eaaddacc76e8a07bddbbbc8f87867c28eabbc10b5487dfbead9cb89e77ad8bb9`.
It passed the guarded five-target write and full readback, clean Rockbox and
Stock 3.2 boots, both runtime suites, USB return, and the decisive
Stock-to-Rockbox round trip.

This never approved a public installer. RC5 now fails the runtime distribution
gate as well as remaining unapproved for delivery.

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
Exact distribution-path physical result: FAIL - clean Stock 3.2.0 to exact RC5 wrapper produced persistent upper artifacts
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

Live recheck on 2026-09-23 confirms that guarded Y2 Class A support is still
not public:

- `y1-community/Innioasis-Updater#45` was closed unmerged on 2026-09-15. The
  maintainer stated that current sources are driven by `slidia_manifest.xml`
  and still expect `rom_y2.zip`; update-only support remains future rewrite
  work.
- Current upstream main contains no Class A, update-only or five-full-readback
  Y2 route. Updater CE 2.0.4 remains the latest public release.
- The live manifest now routes Y2 Rockbox to
  `y1-community/rockbox-y2-rom`, not directly to the SPYCEMAGIC repository.
  The mirror currently exposes only old Beta V1 packages. The earlier comment
  on PR #44 saying SPYCEMAGIC had direct release control became obsolete when
  commit `a1e9a5a8dcf2183042c4278460898f1fe0bea6fd` restored the mirror route on
  2026-09-13.
- Public project issues #9 and #11 independently report that the documented
  installer path is unclear/unusable and that CE 2.0.4 cannot discover Beta V2
  or correctly install its manually selected update-only ZIP.
- The live Beta V2 release text still says guarded installation is pending PR
  #45, although that PR is now closed unmerged. That public copy is stale and
  must be corrected before V2.5 publication; it must not be copied into V2.5
  notes.
- CE's “Show nightly builds” control intentionally groups every GitHub
  prerelease (alpha, beta, RC and nightly) into one bucket. A filename or tag
  rename cannot make a prerelease appear in a distinct Beta group. Marking it
  stable would be inaccurate.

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

## Remaining release gates (RC5 closed; successor required)

1. Build and offline-qualify the bounded RC6 early-isolation correction; do
   not retest or publish RC5.
2. Prove the macOS manual-file-selection path starts from a clean Stock 3.2
   flash and preserves all non-target partitions.
3. Run the independently validated guarded contract on Windows, then
   repeat the clean Stock 3.2 to V2.5 physical test.
4. Re-download every proposed release asset anonymously and compare hashes.
5. Publish only after the owner fills the remaining acknowledgement fields.

Community-directory publication remains blocked until Updater CE has a
physically qualified Class A route. The safe immediate release shape, if the
platform tests pass, is explicit platform-specific `UPDATE-ONLY` assets plus a
compatible guarded updater—not a generic `rom_y2.zip`.
