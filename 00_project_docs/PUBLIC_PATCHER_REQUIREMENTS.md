# Public Y2 Patcher Requirements

Status: design contract; implementation follows the V82 physical and rollback
gates

## Purpose

Produce the tested Y2 Rockbox package without redistributing Innioasis
firmware. The user supplies an official Y2 3.1.7 package and receives a
separate validated output package.

## Input contract

- Accept only the official Y2 3.1.7 package shape.
- Verify the complete required-member list, byte sizes, SHA-256 hashes, scatter
  layout, MT6582 board markers, and `eastaeon82_wet_kk` identity.
- Reject Y1 packages, partial packages, renamed foreign images, unexpected
  members, and any source hash drift.
- Never modify the supplied source directory or archive.

## Build contract

- Build or consume the exact tagged GPL Rockbox source and record its source
  commit.
- Apply only reviewed, source-controlled transformations.
- Keep preloader, partition tables, security image, boot kernels, and all
  declared unchanged partitions byte-identical to the verified source.
- Use deterministic timestamps and ordering where the package format allows.
- Write only beneath an explicit new output directory.
- Fail closed on missing tools, uncertain image formats, hash mismatches, or
  validation drift.

## Output contract

- Emit the complete package expected by the proven MediaTek restore workflow.
- Include a machine-readable manifest with input hashes, source commits,
  output-member hashes, tool versions, and behavior/change boundaries.
- Include the exact install, stop-condition, and official-stock recovery
  instructions.
- Run ZIP CRC, member, partition-delta, image-structure, script-syntax, and
  generic Y2 validation before reporting success.
- Write SHA-256 checksums and a detached signature or attestation.
- Never invoke SP Flash Tool or write to a connected device.

## Distribution contract

- Publish the patcher source, exact corresponding Rockbox source, license
  files, notices, tests, CI configuration, and release manifest.
- Do not publish official or modified full firmware, partition images, vendor
  APKs, extracted vendor trees, raw device captures, or private evidence.
- A compiled Rockbox binary may be distributed only with convenient access to
  its complete corresponding source and applicable notices.

## Current development-builder boundary

`00_tools/build_y2_v82_settings_commit.py` verifies and transforms the exact
physically tested V81 development ZIP. It is appropriate for reproducibility
and release-candidate validation, but it does not yet satisfy the official
stock-to-V82 public input contract above.
