# V84R1 Recovery and Physical Gate Checklist

Date: 2026-07-28 (Australia/Sydney)

## Current state

- [x] The failed V84 session formatted the complete 7.29 GiB eMMC.
- [x] The retry enumerated as raw BROM `0E8D:0003`.
- [x] The selective V84 package is rejected for InnioasisUpdater.
- [x] Original SP Flash Tool logs are preserved and hash-verified.
- [ ] The Y2 remains disconnected pending an explicitly approved recovery.

## Official-stock recovery gate

- [ ] Obtain explicit approval for the real device write.
- [ ] Use only `Y2 - Stock/y2_v3.1.7-20260601.rar`.
- [ ] Verify SHA-256:
  `55BDFDE4DC034C945699DFF47FB6C0E7BA132687C4FFDFD58F0DCC12499CD46D`.
- [ ] Confirm the extracted package contains the official
  `preloader_eastaeon82_wet_kk.bin`.
- [ ] Do not select the V84 three-partition ZIP.
- [ ] Use the proven official Innioasis recovery flow without changing its
  package, DA, or scatter.
- [ ] Stop on any mismatch, new error code, repeated disconnect, or failure.
- [ ] On success, disconnect USB and cold boot normally.
- [ ] Require the normal Innioasis stock UI.
- [ ] Record whether internal storage, SD storage, controls, audio, power, and
  USB behave normally.

## Post-recovery decision gate

Do not flash Rockbox immediately after stock recovery.

- [ ] Preserve the stock-recovery SP Flash Tool logs.
- [ ] Confirm whether the owner wants a genuine Download Only selective test
  or the full V84R1 combined restore/test package.
- [ ] If using a selective lane, prove from the pre-device command/config that
  SP Flash Tool will create `download-only`, not `DLPlugFmtAll`.
- [ ] Abort before device connection if output contains `format-download`,
  `DLPlugFmtAll`, `Format_ALL`, or any format command.

## V84R1 identity

```text
y2-v84r1-innioasis-updater-full.zip
366,783,952 bytes
SHA-256 5E503D03E4615F14AE4EE307DBED14172A2240379CBD1AD89418F35DFE78A263
```

- [ ] Re-run the 12/12 offline validator.
- [ ] Require the official full scatter and 12 selected restore partitions.
- [ ] Require the preloader, partition tables, secro, cache, and userdata to
  match official stock exactly.
- [ ] Require a normal first boot and then run the existing V84 Boot Settings,
  route, playback, control, power, USB, theme, diagnostic, and rollback gates.

V84R1 remains unapproved until every relevant physical and release gate passes.
