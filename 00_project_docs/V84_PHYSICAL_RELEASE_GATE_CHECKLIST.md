# V84 Physical Release Gate Checklist

Date: 2026-07-28 (Australia/Sydney)

Status: **cancelled and superseded**. Do not use this checklist or its
three-partition package with InnioasisUpdater. Use
`V84R1_RECOVERY_AND_PHYSICAL_GATE_CHECKLIST.md`.

Candidate:

```text
y2-v84-required-three-partition-update.zip
366,451,605 bytes
SHA-256 224AED552B88AFEE7ACE9D426D5F08FF8EEABB2E633138192A01878F6AFC9B81
```

V82 and V83 are rejected. Stop if the name, size, or hash differs.

## Hard safety rules

- Use only the Innioasis Y2 on official firmware lineage 3.1.7.
- Keep verified backups of both storage volumes and the complete `.rockbox`
  tree.
- Keep the verified official 3.1.7 restore package and proven recovery
  procedure ready.
- Require explicit approval before the physical flash.
- Use **Download Only**. Never use **Format All** or **Firmware Upgrade**.
- Stop on any unexpected scatter, selected row, path, checksum, connection,
  display, boot, storage, power, or route result.

## Offline gate

- [ ] `Get-FileHash -Algorithm SHA256` matches the hash above.
- [ ] ZIP extraction and CRC complete without error.
- [ ] `Progress logs/v84-offline-validation/validation.json` reports 23/23.
- [ ] Generic validation reports a valid package shape.
- [ ] Backups and the official restore package are reachable.
- [ ] The diagnostic SD has adequate free space.

## Exact three-partition flash gate

- [ ] Extract V84 to a short local path.
- [ ] Load `MT6582_Android_scatter_V84_REQUIRED.txt`.
- [ ] Require exactly three selected rows.
- [ ] Require `BOOTIMG -> V84_BOOTIMG_REQUIRED.img`.
- [ ] Require `RECOVERY -> V84_RECOVERY_REQUIRED.img`.
- [ ] Require `ANDROID -> V84_SYSTEM_REQUIRED.img`.
- [ ] Require all three paths to remain inside the same extracted V84 folder.
- [ ] Require every other partition to be unselected with filename `NONE`.
- [ ] Confirm **Download Only**.
- [ ] Flash using the proven Y2 connection procedure.
- [ ] Stop if any of the three required rows is unchecked or any path differs.

## First boot and coherence gate

- [ ] Cold boot without USB or a volume button.
- [ ] Require the normal SPYCE animation and Rockbox handoff.
- [ ] Power off fully.
- [ ] Cold boot with Volume Down to Boot Settings.
- [ ] Require `Firmware ready.` within 10 seconds.
- [ ] Require `Save & Exit` to become enabled.
- [ ] Stop on `Firmware update incomplete`, `Retry Firmware Check`, a timeout,
  or a disabled Save button.

## Save and persisted-map proof

- [ ] Set `No button=Y2 Stock`.
- [ ] Set `Volume Up=Rockbox`.
- [ ] Set `Volume Down=Boot Settings`.
- [ ] Select Save once.
- [ ] Require `Saving...`.
- [ ] Require `Saved - restarting...`.
- [ ] Require automatic restart within 20 seconds.
- [ ] No-button cold boot reaches Y2 Stock.
- [ ] Volume Up cold boot reaches Rockbox.
- [ ] Volume Down cold boot reaches Boot Settings.
- [ ] Save the same unchanged map again.
- [ ] Require the same acknowledgement and automatic restart.
- [ ] Attempt a duplicate assignment and require local rejection.
- [ ] Restore `No button=Rockbox`, `Volume Up=Y2 Stock`,
  `Volume Down=Boot Settings`.
- [ ] Cold-boot all three defaults and confirm them.
- [ ] Both-volume cold boot reaches the fixed fastboot route.

## Regression matrix

- [ ] Play known audio and confirm stable audible playback.
- [ ] Confirm wheel, previous/next, centre, Back, play/pause, and both volume
  keys.
- [ ] Complete five display sleep/centre-wake cycles.
- [ ] Confirm the normal roughly three-second power action.
- [ ] Complete two USB-storage enable/read/eject/disable/return cycles.
- [ ] Confirm theme width and persistence after cold boot.
- [ ] Confirm Y2 Stock has no Rockbox overlay and retains normal controls.
- [ ] Confirm no crash, Starting loop, framebuffer repetition, popup, or route
  leak.

## Diagnostic gate

After the final power-off:

- [ ] Remove the diagnostic SD only while the Y2 is powered off.
- [ ] Preserve `Y2_V84_DEBUG` and all V84 root markers.
- [ ] Record file count, byte count, and SHA-256 inventory.
- [ ] Verify the copy before any SD ejection.
- [ ] Require `y2-v84-stable-broker-launcher-v1`.
- [ ] Require `settings_broker=launcher-ready`.
- [ ] Require `settings_broker=ready transport=system-helper protocol=2`.
- [ ] Require one current boot ID across ready, request, and response.
- [ ] Require one non-empty request ID across received, verified,
  acknowledged, and reboot.
- [ ] Require no compatibility failure, timeout, helper-missing, query failure,
  boot-ID mismatch, verify failure, write failure, or rejection loop.

## Release decision

V84 passes only if every hard gate passes. Then preserve the evidence, perform
one confirmed official-stock rollback, and complete the separate public
fork/history/patcher/CI/release-metadata gates.
