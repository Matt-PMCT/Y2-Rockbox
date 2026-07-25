# V47 Physical Stock-UI Readiness Failure

Date: 2026-07-16 (Australia/Sydney)

V47 is exact official stock for every required firmware file except exact verified V42
`system.img`.

Physical sequence:

1. Normal no-button boot showed a logo.
2. The display then remained black except for the top-right menu affordance.
3. Idle timeout worked.
4. Short-power sleep/wake worked but returned to the black surface.
5. USB storage worked after a second cable insertion.
6. Turning USB storage off exposed language selection and then the stock root UI.
7. After unplugging, the stock UI remained visible and sleep/wake worked.
8. The three-second power menu and idle timeout worked.
9. Rockbox, Boot Settings, Volume-key routes, and FASTBOOT were not tested.

Decision: V47 failed at stock-UI readiness. The V42 system image alone is sufficient for
that regression but not for the complete V42 timeout/sleep failure when boot, LK, and
recovery are official. Power off for evidence recovery; do not reboot before preserving
any fresh removable-SD capture.

## SD result

The powered-off removable card was inspected read-only. It contained only the preserved
`Y2_V35_DEBUG_PRE_V45_20260716` archive and old root marker files. No fresh
`Y2_V35_DEBUG` directory existed. The one-shot collector missed the external-card mount,
and no old session is attributed to V47.
