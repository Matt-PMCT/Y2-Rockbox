# Y2 V87 Vendor-Shell Save — Build and Physical Test

## Candidate

```text
File: build-intermediates/y2-v87-vendor-shell-save-innioasis-full.zip
Size: 366,781,368 bytes
SHA-256: AE14E5091F0B39C9E10ACF5469D0B9F39C4A98E12E9E1C42ABF0AE463A06363C
Offline validation: 23/23 passed
Broker behavioral test: passed for Rockbox, Stock, errors, ack and reboot
Reproducibility: identical SHA-256 across two package builds
Physical status: not yet approved
```

This is a complete 12-partition package. InnioasisUpdater performs
`format-download`, so back up all internal files before flashing.

## Physical evidence and repair

V86 accepted four provider requests and returned `error-write-failed`. Its
hash-verified guard log records:

```text
/system/etc/y2_boot_route_broker.sh: printf: not found
```

V87 removes every `printf` from the device broker. It writes the route map with
`echo`, mode `0600`, atomic rename, exact reread, provider acknowledgement, and
then reboot. The validator now rejects `printf` and other unproven vendor-shell
commands.

## Short physical gate

1. Back up the Y2 and verify the candidate SHA-256 exactly.
2. Insert the diagnostic microSD into the powered-off Y2.
3. Flash the complete V87 ZIP. Require `S_DONE(0)` and `Download Succeeded`.
4. Cold boot with Volume Down. Require the minimal Boot Settings screen.
5. Choose **Y2 Stock** and select **Save & Restart**.
6. Require `Saving...`, `Saved - restarting...`, and an automatic reboot into
   Y2 Stock. Stop immediately if the error toast returns.
7. Cold boot normally and require Y2 Stock.
8. Cold boot with Volume Up and require Rockbox.
9. Cold boot with Volume Down, choose **Rockbox**, save, and require automatic
   reboot into Rockbox.
10. Return to Boot Settings and save the unchanged Rockbox choice. It must
    still verify and reboot successfully.
11. Power off, remove the microSD, insert it into the PC, and preserve its
    complete diagnostic files before further work.

The full release gate still requires both save directions, unchanged-save,
normal/Volume Up/Volume Down routes, fastboot safety, stock rollback, and
release-asset preparation.
