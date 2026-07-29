# V88 Physical Saved-Route Readback Result

Date reviewed: 2026-07-29

Result: **PASS for the V88 saved-route readback repair.**

The returned `SD_CARD` evidence proves that V88 read the saved normal-boot map
instead of falling back to built-in defaults. The user also reported that
changing the no-button boot choice repeatedly remained functional.

## Preserved evidence

The seven V88 route sessions, the V88 root marker/snapshot, and the current
`y2_v81_*_latest.txt` route pointers were copied from the SD card to the local
ignored `raw-evidence/` directory.

```text
Source files compared: 457
Source bytes: 54,128,766
SHA-256 copy mismatches: 0
```

The copied raw set contains 458 files because it also includes the generated
`SHA256SUMS.txt` manifest. Raw device evidence remains ignored by Git; this
summary is the tracked record.

Root evidence hashes:

```text
86EF3B80749C0E0E11CA28AB39E8AE9806E995CF6BB067F4330BC86784BEE37B  y2_rockbox_v88_route_readback_repair_marker.txt
4250BD6FF250614AA64200D7854B5ACDF26E80ED73478683025D28B764390DDD  y2_rockbox_v88_route_readback_repair_snapshot.txt
```

## Route evidence

| Boot ID | Map key | Effective route | Map source | Result |
| --- | --- | --- | --- | --- |
| `5b8da52a-9d1b-49e7-8e6d-b973dd97429e` | `no_button` | Rockbox | `built-in-defaults` | Expected first-post-flash default; dispatch succeeded |
| `f6865b54-67a8-49df-878d-0a1c25a4768e` | `volume_down` | Settings | `built-in-defaults` | Boot Settings dispatch succeeded |
| `5e9135a6-ec4f-40e8-ab25-a8e1ea2e9262` | `no_button` | Stock | `saved-settings` | First saved-Stock boot succeeded |
| `48b87d15-f246-46c8-ae77-4b3d5f6e7534` | `no_button` | Stock | `saved-settings` | Repeated saved-Stock boot succeeded |
| `65d33d99-ad80-496f-b2b4-623f457347d8` | `volume_up` | Rockbox | `saved-settings` | Opposite-player route under saved Stock map succeeded |
| `15385561-eeaf-4f8e-a37c-14ceb7a4b605` | `volume_down` | Settings | `saved-settings` | Boot Settings remained reachable under saved map |
| `26fc8bd7-ad14-4001-bb1b-4809889b8339` | `no_button` | Rockbox | `saved-settings` | Saved-Rockbox automatic restart/boot succeeded |

Every session's `08-route-dispatch.txt` records `Status: ok`,
`dispatch=success`, and no wrapper error.

## Save evidence

The V87-named save broker is intentional: V88 reuses the exact V87 broker that
had already passed physically and changes only the separate readback paths.

Stock request `31296`:

```text
save_broker=received normal_boot=stock derived_volume_up=rockbox
save_broker=verified no_button=stock volume_up=rockbox volume_down=settings
save_broker=acknowledged status=ok
save_broker=reboot
```

Rockbox request `29938`:

```text
save_broker=received normal_boot=rockbox derived_volume_up=stock
save_broker=verified no_button=rockbox volume_up=stock volume_down=settings
save_broker=acknowledged status=ok
save_broker=reboot
```

The V88 application marker independently records both
`BootSettings:saved` events with the same effective maps.

## Stability observations

- Both captured Rockbox snapshots reached `RockboxService:healthy-20s`.
- Both storage roots were readable and writable in the snapshots.
- The V88 marker contains zero `UNCAUGHT_EXCEPTION` events.
- It contains zero nonzero `rapidRockboxFailures`, zero
  `relaunchBlocked=true`, and no save timeout or save-failure record.
- One first-post-flash Rockbox session recorded a route-shield readiness
  timeout followed by its designed single bounded retry. The same boot later
  recorded successful dispatch and a healthy 20-second Rockbox snapshot, so it
  is not a route-readback failure.
- Boot Settings provider health polling produced transient not-ready messages
  during Android startup, then reached `provider-query-ok` before each save.
  Both subsequent transactions completed normally.

## Scope still open

This evidence passes the defect-specific V88 gate: both saved maps were read
by the early router, and repeated no-button boots followed the saved choice.
It does not by itself prove the remaining release checks:

- saving the already-selected Rockbox choice;
- Volume Up -> Stock after Rockbox is selected;
- the fixed both-volume fastboot route;
- full playback, controls, sleep/wake, power, USB, SD, and theme regressions;
- one successful official-stock rollback;
- public packaging and redistribution/licensing readiness.
