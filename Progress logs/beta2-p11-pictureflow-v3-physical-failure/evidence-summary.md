# P11 PictureFlow V3 Physical Failure Evidence

Date: 2026-08-22

Result: **Failed focused physical test; V3 superseded**

- The exact guarded V3 candidate SHA-256 was
  `6bdea5a57e7ad5a598abfffc562fe56eb6b5f30fc85ce406b64e5ed80940e9aa`.
- Flashing completed successfully with all 12 targets, final MBR/EBR
  verification, protected auxiliary resets suppressed, and the matching
  PRELOADER safely skipped.
- Normal boot reached a responsive Rockbox root UI.
- PictureFlow stopped during load stage 5 with
  `Could not load the empty slide`; Centre returned to Shortcuts.
- The internal cache was copied before alteration. `emptyslide.pfraw` remained
  a 92,168-byte legacy `192x240` file with only the old 8-byte header. It does
  not contain cache-v6 `PFR6` magic.
- `pictureflow.cfg` records `cache version: 0`, proving the upgrade reset after
  the empty-slide write failed.
- The packaged/on-device `pictureflow_emptyslide.bmp` is intact at SHA-256
  `325fd0558f16cf47448bd89add6c54078b614d4ff00efbff11a7619fae0483bf`.
  The resource itself is not missing or corrupt.
- Complete local cache and flash evidence is preserved under
  `12_build_outputs/beta2-p11-pictureflow-v3-physical-evidence/` and is not a
  release artifact.

V4 must safely replace stale derived PFRAW targets and retain a decoded
in-memory empty slide if cache persistence still fails. V3 must not be flashed
again.
