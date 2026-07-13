# Public Install Strategy

Date: 2026-07-14

## Current Position

The current install path is a development-only firmware-package method for the Innioasis Y2. It uses the official Y2 firmware layout, changes `system.img`, and flashes through the MediaTek restore lane.

This is not ready for public release yet.

## Public Release Requirements

Before a public tool or guide exists, the project needs:

- A readable and usable Rockbox UI on physical Y2 hardware.
- Basic input validation for wheel, previous/next, center, back, play/pause, and volume.
- Storage browsing for internal storage and microSD.
- At least one real audio playback pass.
- A tested restore path back to official stock firmware.
- A package validator that refuses Y1 payloads, critical-file changes, and unexpected firmware shapes.
- Clear warnings that the current full-restore flow can erase user data.

## Flasher Direction

Do not start by building a custom flasher.

Near-term public use should prefer a patcher/packager that:

- asks the user to provide their own official Y2 firmware package,
- verifies hashes and expected Y2 markers,
- injects Rockbox into `system.img`,
- emits a validated modified package,
- instructs the user to use the existing vendor/MediaTek restore workflow.

A custom flasher only makes sense after the package format, restore path, and device detection are boring and repeatable. Until then, wrapping flash writes increases risk without solving the current Rockbox integration blockers.

## Legal And Identity Hygiene

Repository files and generated public docs should avoid personal names, local usernames, home directories, and machine-specific paths.

Public release artifacts should avoid redistributing Innioasis firmware unless there is a clear legal basis. A user-side patcher is safer because it can transform firmware the user already has instead of hosting vendor images.

Do not describe the method as an exploit in public-facing docs unless there is a concrete vulnerability being disclosed. The current method is better described as a firmware-package modification using the vendor restore path.

## Open Questions

- Whether Innioasis firmware redistribution is permitted.
- Whether a minimal patch bundle can be generated against stock `system.img` instead of distributing a whole modified `system.img`.
- Whether the final install flow should preserve user data or continue using the full restore package shape.
- Whether future builds can use a stock launcher entry instead of delayed auto-launch.
