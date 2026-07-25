# V49 Physical Boot+System Stock-Power Failure

Date: 2026-07-16 (Australia/Sydney)

V49 contains exact verified V42 `boot.img` and `system.img`; LK, recovery, and every
other required firmware file are exact official stock.

Test-condition correction: the removable SD was not installed during this run. This
differs from the intended controlled condition and can change storage broadcasts and
timing. The observations below are retained but are provisional pending a repeat of the
identical V49 image after a passing stock baseline with SD installed.

Physical result:

- Normal no-button boot eventually reached stock UI but took longer than expected.
- Short-power sleep/wake was broken on the stock UI.
- Testing stopped at the first failure.
- USB, Rockbox, Boot Settings, Volume-key routes, FASTBOOT, and another reboot were not
  tested.

Control comparison:

- V42 boot only: complete stock gate passed.
- V42 system only: UI readiness failed; power behavior remained functional.
- V42 LK only: complete stock gate passed.
- V42 boot+system: delayed UI and broken sleep/wake.

Provisional conclusion: V42 boot+system interaction remains the leading explanation for
the critical power failure, but the no-SD run does not yet prove sufficiency or exclude
LK/recovery. Repeat from a passing stock baseline with SD installed before proceeding to
a corrective build.

## Controlled SD-installed repeat

The removable SD was installed, official stock was restored, and the complete factory
baseline passed. The identical verified V49 image was reflashed and reproduced the same
stock UI problem and broken short-power sleep/wake. Testing again stopped before USB or
an alternate route.

Final conclusion: exact V42 boot+system is sufficient for the critical normal-stock
power failure with official LK, recovery, and all other packaged files. The missing SD
did not account for the first failure.

## Removable-SD evidence inspection

The powered-off card was mounted as `D:` and inspected without modification. The
`Y2_V36_DEBUG` stock sessions 1485, 1492, 1481, 1167, and 1165 were each byte-identical
to already archived V36, V37, or V38 captures. No fresh V49 session exists, so nothing
was copied or relabelled as V49 evidence. The boot collector most likely completed its
one-shot removable-storage copy attempt before the SD mount was available.

This does not weaken the controlled physical comparison, which used the SD throughout
and began from a passing official-stock baseline. It does mean the runtime mechanism is
not marker-confirmed. Offline image and APK analysis identifies the leading interaction:
V42 boot publishes route `stock`; the V42 system's high-priority HOME activity responds
by starting the stock splash and immediately finishing, allowing Android to resolve that
same HOME again and potentially loop stock-task relaunches. This mechanism accounts for
the V46 boot-only pass, V47 system-only power pass, and V49 pair failure.
