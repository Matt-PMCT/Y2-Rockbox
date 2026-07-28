# V83 Physical Release Gate Checklist

Date: 2026-07-28 (Australia/Sydney)

Candidate:

```text
y2-v83-boot-settings-ipc.zip
366,782,130 bytes
SHA-256 C704816312BDC4D156B493D3ED4E319DC225D7CED2934408D28880EF8CEEB63F
```

V82 is rejected. Stop if the candidate name, size, or hash differs.

## Hard safety rules

- Use only an Innioasis Y2 on official firmware lineage 3.1.7.
- Back up music, the full `.rockbox` tree, settings, playlists, themes, and
  both storage volumes.
- Keep a verified official Y2 3.1.7 restore package and the proven restore
  procedure ready.
- Charge the Y2 and use the known-good cable and SP Flash Tool setup.
- Use **Download Only**. Never use **Format All** or **Firmware Upgrade**.
- Load every target from one extracted V83 directory. Do not mix versions.
- Do not proceed without explicit approval for the physical flash.
- Stop on any unexpected scatter, checksum, connection, display, boot, power,
  storage, or route result.

## Pre-flash offline gate

- [ ] `Get-FileHash -Algorithm SHA256` matches the hash above.
- [ ] ZIP extraction and CRC complete without error.
- [ ] `Progress logs/v83-offline-validation/validation.json` reports 18/18.
- [ ] Generic Y2 validation reports a valid package shape.
- [ ] The official restore package and backups are reachable.
- [ ] The diagnostic microSD has enough free space and no unpreserved V83
  namespace.

## Flash and first boot

- [ ] Extract V83 to a short local path.
- [ ] Load its `MT6582_Android_scatter.txt`.
- [ ] Confirm every selected path stays inside the extracted V83 directory.
- [ ] Confirm **Download Only**.
- [ ] Flash using the already proven Y2 procedure.
- [ ] Cold boot without USB and without a volume button.
- [ ] Require continuous SPYCE animation through the haptic cue.
- [ ] Require Rockbox without a persistent black screen or stock overlay.
- [ ] Confirm first-post-flash storage/resource initialization completes.

## Boot Settings save gate

- [ ] Power off fully.
- [ ] Hold Volume Down, press Power, and release after the haptic cue.
- [ ] Require direct Boot Settings handoff.
- [ ] Set `No button=Y2 Stock`.
- [ ] Set `Volume Up=Rockbox`.
- [ ] Set `Volume Down=Boot Settings`.
- [ ] Select Save once.
- [ ] Require `Saving...`.
- [ ] Require `Saved - restarting...`.
- [ ] Require automatic restart within 20 seconds.
- [ ] Stop on a timeout, old map, missing restart, or repeated Save attempt.

## Persisted-map proof

- [ ] No-button cold boot reaches Y2 Stock.
- [ ] Volume Up cold boot reaches Rockbox.
- [ ] Volume Down cold boot reaches Boot Settings.
- [ ] Save the same map again.
- [ ] Require the same success states and automatic restart.
- [ ] Attempt a duplicate assignment.
- [ ] Require local rejection with the prior valid map unchanged.
- [ ] Restore the default map:
  `No button=Rockbox`, `Volume Up=Y2 Stock`,
  `Volume Down=Boot Settings`.
- [ ] Cold-boot all three default inputs and confirm them.
- [ ] Both-volume cold boot still reaches the fixed fastboot safety route.

## Regression matrix

- [ ] Play a known audio file and confirm stable audible playback.
- [ ] Confirm wheel, previous/next, centre, Back, play/pause, and both volume
  keys.
- [ ] Complete five display sleep/centre-wake cycles.
- [ ] Confirm the normal roughly three-second power action.
- [ ] Enable USB storage, read both exposed volumes, eject safely, disable USB
  storage, and require Rockbox to return.
- [ ] Repeat the USB round-trip once.
- [ ] Confirm the chosen theme remains full-width and persists after cold boot.
- [ ] Confirm Y2 Stock has no Rockbox overlay and its normal controls still
  work.
- [ ] Confirm there is no crash dialog, starting loop, repeated framebuffer,
  stock popup, or route leak.

## Diagnostic evidence gate

After the final power-off:

- [ ] Remove the diagnostic microSD only while powered off.
- [ ] Copy the complete `Y2_V83_DEBUG` folder and all V83 root markers.
- [ ] Record file count, byte count, and SHA-256 inventory.
- [ ] Verify the copy before ejecting the card.
- [ ] Require one non-empty request ID across:
  `received`, `verified`, `acknowledged`, and `reboot`.
- [ ] Require `transport=content-provider`, `query_exit=0`, and
  `fields=valid`.
- [ ] Require no app timeout, query failure at save time, repeated malformed
  provider output, response mismatch, verify failure, or rejection loop.

## Release decision

V83 passes only if every hard gate above passes. Then:

1. Preserve the complete physical evidence and release scorecard.
2. Perform one confirmed official Y2 3.1.7 rollback.
3. Do not publish the vendor-derived firmware ZIP.
4. Complete the reachable Rockbox fork, clean public parent history,
   user-supplied-firmware patcher, CI, and signed/attested release metadata.
