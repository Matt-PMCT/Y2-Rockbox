# V35 Physical Volume-Down Result

Date: 2026-07-15

## Result

V35 Test C passed:

```text
Volume Down held before/during power-on -> on-screen FASTBOOT mode
```

Read-only Windows inspection confirmed:

```text
USB\VID_0BB4&PID_0C01\MT6582_PHONE
```

- Normal ADB device list: empty, as expected outside Android.
- SDK fastboot version: `37.0.0-14910828`.
- Fastboot device list: empty because Windows has no bound driver for this PID.
- Windows PnP status: `CM_PROB_FAILED_INSTALL`.

The missing Windows fastboot driver is a host binding issue. The on-screen mode and exact stock bootloader PID prove the LK route succeeded.

## V35 Route Status

| Input at power-on | Result | Status |
| --- | --- | --- |
| No volume key | Stock Android + root ADB + diagnostics | Passed |
| Volume Up | Stock Android recovery | Passed |
| Volume Down | Stock fastboot, `0BB4:0C01` | Passed |
| Both volume keys | Volume Down priority / fastboot | Optional final test |

## Next

Use the pinhole reset to leave fastboot. The only remaining V35 behavior check is the optional both-volume-keys priority test. No later build should begin until explicitly authorized.
