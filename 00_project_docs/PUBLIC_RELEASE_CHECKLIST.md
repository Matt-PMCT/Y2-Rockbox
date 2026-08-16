# Public Release Checklist

Date: 2026-07-26 (Australia/Sydney)

> **Historical V82 checklist. Do not use it to approve a current release.** A
> new checklist must be generated from the selected immutable profile and the
> current cross-platform roadmap, with separate Windows and Mac physical gates.

This checklist separates work that can be completed offline from actions that
require the physical Y2 owner or an explicit public-account decision.

## Completed locally

- [x] Parent Git worktree has no staged, unstaged, untracked, or stashed work.
- [x] Rockbox submodule has no staged, unstaged, untracked, or stashed work.
- [x] Complete parent and Rockbox Git bundles were created outside the working
  repository and verified.
- [x] V82 reproduced byte-for-byte.
- [x] V82 passed 13/13 dedicated offline checks and generic package validation.
- [x] Parent original code and documentation are licensed GPL-2.0-or-later.
- [x] Vendor firmware, generated images, private evidence, local toolchains, and
  build outputs are ignored.
- [x] Known personal workstation paths were removed from the tracked snapshot.
- [x] An operator-ready V82 physical release checklist exists.

## Physical owner gate

- [ ] Verify the V82 ZIP hash immediately before extraction.
- [ ] Complete every hard gate in
  `V82_PHYSICAL_RELEASE_GATE_CHECKLIST.md`.
- [ ] Power off and capture the complete diagnostic microSD evidence.
- [ ] Confirm one complete official Y2 3.1.7 stock rollback after the V82 pass.
- [ ] Return the result sheet and copied evidence for release analysis.

These actions cannot be safely automated because they require button timing,
screen and audio observations, cable handling, removable-media handling, and
the owner's approval for flash writes.

## Repository publication gate

- [x] Public GitHub owner selected and connected: `SPYCEMAGIC`.
- [ ] Confirm the proposed parent name `SPYCEMAGIC/Y2-RockBox`.
- [ ] Create the public parent only after the physical and rollback gates pass.
- [ ] Create or fork `SPYCEMAGIC/rockbox-y1` only when it is ready to be public.
- [ ] Create a public Rockbox fork and push the 17 local Y2 commits.
- [ ] Change `.gitmodules` to the reachable fork URL.
- [ ] Create a curated public parent repository from a new clean history.
- [ ] Include only source, patch/build tools, validators, public documentation,
  tests, and concise non-private validation summaries.
- [ ] Exclude vendor firmware, generated firmware packages, partition images,
  vendor APKs, device dumps, raw captures, private evidence, toolchain binaries,
  personal paths, and the private development history.
- [ ] Run secret, personal-path, license, and large-object scans on the exact
  public history.
- [ ] Add CI validation and branch protection.
- [ ] Tag the physically tested source commit.
- [ ] Publish the patcher, exact corresponding source, checksums, signed
  manifest, release notes, install guide, and recovery guide.

## Public distribution model

The public source should be open and auditable. The downloadable installer
should be a user-side patcher that:

1. accepts an official Y2 3.1.7 package supplied by the user;
2. verifies exact input hashes and Y2 device markers;
3. applies only the reviewed Y2 Rockbox modifications;
4. validates every emitted partition and package member;
5. writes a new package to a separate output directory; and
6. never bundles or uploads the vendor-derived full firmware.

The existing V82 development builder is not this public patcher. It starts
from the locally retained, physically tested V81 package and must not be
presented as a stock-to-V82 end-user tool.
