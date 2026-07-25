# Y2 V38 physical no-key route — pass

Date: 2026-07-16

## Observed result

- The complete V38 ZIP was flashed using the established updater workflow.
- The first no-key boot showed the normal logo and splash sequence, media-scan popup,
  language-selection menu, and stock Y2 UI.
- Root ADB serial `0123456789ABCDEF` was online in state `device`.
- USB storage exposed both internal storage and the SD card.

## Live ramdisk and route evidence

The active normal ramdisk contained:

```text
/init.rc: service y2v36stockroute ... stock
/factory_init.rc: service y2v38setroute ... settings
```

The current diagnostic session `20220101-000006-stock-1481` reported `route=stock`,
`sys.boot_completed=1`, `ro.bootmode=unknown`, and `ro.factorytest=0`. Both mounted
volumes contained the V36-named stock marker. The ADB, internal-storage, and SD-card
copies of all 11 diagnostic files are byte-identical by SHA-256.

## Live partition verification

Read-only root ADB hashing of the complete 16 MiB slots matched the expected padded V38
images exactly:

```text
recovery live/expected MD5 = 3f76052e9c4459cc13c1bb73ae413ebc
boot live/expected MD5     = 9a07cb015701602115214b5982d5f198
```

V38 physical Test 1 passes. The next isolated test is held Volume Down, which should
select the recovery image and register/start the shortened `y2v38rbroute` service.
