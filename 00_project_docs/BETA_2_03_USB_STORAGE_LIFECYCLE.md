# Beta 2 Item 3 — USB Storage Lifecycle

Status: **FOCUSED PHYSICAL PASS — P13 FINAL INTEGRATED REGRESSION OPEN**

The original result remains accepted evidence. Later integrated changes must
repeat this gate on the exact release candidate before final closure; see
`BETA_2_GATE_EXECUTION_ORDER.md`.

Branch: `beta2/03-usb-storage-lifecycle`

## Acceptance evidence

- Stock enabled mass storage and exposed both `NO NAME` and `SD_CARD` on the
  Mac. Both volumes ejected cleanly before storage was disabled.
- Stock returned through its expected media-scan prompt and then to its root
  UI. Cable removal returned to Stock without a crash, freeze, lost storage, or
  second-connection requirement.
- Rockbox enabled mass storage and exposed both volumes. Both volumes ejected
  cleanly before storage was disabled.
- Rockbox showed its short `restarting storage` screen, rebuilt storage, and
  returned to the Rockbox root UI. Cable removal left Rockbox stable.
- The post-test SD filesystem passed a read-only FAT32 verification with no
  orphaned clusters or filesystem error.
- The runtime marker contains no Rockbox/Stock fatal exception, process death,
  ANR, or crash dialog during the tested lifecycle. Its SHA-256 is
  `AA6FA0B6818FFDC2F86C61059D18976878A4FBE85C41593F5A61D3D0053B243`.

## Follow-up ownership

- A short-lived top-edge/menu artifact is assigned to item 4, Rockbox-only
  suppression of unwanted Stock overlays.
- Feedback beeps that appeared after USB activity are assigned to item 6,
  wheel vibration intensity and input-feedback control.
- A very brief self-clearing message after Rockbox cable removal was not a
  crash dialog: the runtime stayed healthy and no fatal system event was
  recorded.

The accepted v6 baseline satisfies the complete lifecycle gate without a new
runtime image, so this branch records and freezes the physical result.
