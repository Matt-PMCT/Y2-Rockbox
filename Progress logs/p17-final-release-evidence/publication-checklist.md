# Beta V2 Publication Checklist

Date: 2026-09-01

## GitHub release

- [x] Final Centre-wake and Now Playing input regression recorded.
- [x] P17 accepted, source/docs committed, and branch merged to `main`.
- [ ] Final source archive rebuilt from the exact release commit.
- [x] Release directory validator passes `12/12` on the merged-source
  prepublication assembly; repeat after the immutable release commit.
- [ ] Draft tag/release `v0.2.0-beta` created as a prerelease.
- [ ] Upload both firmware formats, source, installer, checksums, license,
  notice, install guide, release notes, public packaging manifest, and social
  PNGs.
- [ ] Verify the published asset names, byte sizes and GitHub SHA-256 digests.

## Issues

- [ ] #1: record final integrated Bluetooth lineage and close as released in
  Beta V2.
- [ ] #2: record final integrated time/date lineage and close as released in
  Beta V2.
- [ ] #4: point compatibility testing to the new Beta V2 tracker; retain or
  close the Beta V1 tracker intentionally.
- [ ] #5: publish the Beta V2 release link and close the Beta V1 umbrella.
- [ ] #6: publish both package hashes, explain the sparse/raw distinction,
  link the Updater CE manifest PR, and close only after direct discovery is
  represented upstream.
- [ ] #7: notify the reporter that the public Beta V2 retest package is
  available; keep open with `awaiting-retest` until reporter confirmation.
- [ ] Create the Beta V2 feedback/compatibility tracker.

## Updater CE catalogue

- [x] Fork `y1-community/Innioasis-Updater` if required.
- [x] Change only the Y2 Rockbox manifest entry from the mirror repository to
  `SPYCEMAGIC/Y2-Rockbox`.
- [x] Validate the XML and submit draft upstream pull request #42 linking issue
  #6 and the exact `rom_y2.zip` identity. Mark it ready after publication:
  <https://github.com/y1-community/Innioasis-Updater/pull/42>.

## Discussions and social

- [ ] Update discussion #8 from “getting close” to the public release, with the
  release URL, exact highlights and new artwork.
- [x] Preserve Reddit copy and square PNG under the local release folder.
- [x] Preserve Ko-fi copy and portrait PNG under the local release folder.
- [ ] Publish Reddit and Ko-fi posts when authenticated access is available,
  then record the final URLs.
