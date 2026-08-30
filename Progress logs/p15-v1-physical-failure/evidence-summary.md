# P15 V1 Physical Failure — USB Return Cleanup Broker Removed

Date: 2026-08-30

Candidate runtime: physically accepted P14 V8, SHA-256
`3FEB37A830A10B9677145B4282415F46A5017F475D69A6629E7848D0BE91E689`

P15 V1 metadata package: SHA-256
`94076154E3CE383323DD3EA115FE4296E4B1B25EF0EA6AE86CB51325B2D0E467`

Result: **physical failure; do not merge or reuse P15 V1**

## Physical result

- No-button boot retained P14's clean under-30-second presentation.
- Rockbox root navigation and short-Power sleep/wake passed.
- USB Storage opened once and exported both expected macOS volumes.
- After macOS safely ejected the volumes, Rockbox returned but retained the
  upper-right vendor artifacts for more than ten seconds.
- Physical cable removal produced `Unfortunately, Y1 has stopped`; the popup
  and artifacts then disappeared together.
- Stock and Boot Settings sections were not run after this release-blocking
  failure.

## SD chronology

Current boot ID:
`32fe75bb-892f-4152-be1f-8485da4632af`

The route process correctly owned an earlier USB return and submitted hidden
Stock cleanup request `56433856`. Rockbox produced a real framebuffer and root
readiness, but no privileged acknowledgement arrived. The route shield logged:

- `SystemControl:USB cleanup request submitted id=56433856`
- `SystemControl:hiddenStockUsbReturnCleanup completed=false`
- `Y2RouteShieldService:hidden Stock cleanup timed out; using bounded fail-open`

The shield then exposed Rockbox with the vendor process still alive. The later
direct Rockbox resume occurred with the route shield idle, so its framebuffer
signal was correctly ignored as an unowned launch. Cable removal then allowed
the vendor process/popup path to surface.

## Exact regression

The privileged system broker in `system.img` is byte-identical between P12 V5
and P14 V8:

`AE81C389B30D3461D21301E37432DACA2C048F48411BF9BE684580F2B04C4B56`

The accepted Overlay V7 USB guard is also byte-identical through P14:

`65F7473717721F6A10DAB6D31CE37BAA22614F2B150C2DF4083C15051C3E81F1`

P14 replaced `sbin/y2v40routeguard.sh`. The accepted P12 guard continuously
called `/system/etc/y2_boot_route_broker.sh ready|poll`; P14's replacement
contains no broker helper and exits immediately after presentation release.
The V6 hidden-Stock cleanup protocol therefore remained present in both the
APK and system image but had no privileged process polling its mailbox.

This is the root cause of both the six-second cleanup timeout and the visible
artifact/Y1 popup. The USB session latch itself is not the regression.

## V2 correction boundary

P15 V2 must retain P14 V8's physically accepted boot presentation until title
release, then keep the same guard alive for current-boot-bound system-broker
polling on Rockbox and Boot Settings routes. Stock must retain its existing
foreground isolation and exit. Only the identical presentation-guard member in
`boot.img` and `recovery.img` may change.
