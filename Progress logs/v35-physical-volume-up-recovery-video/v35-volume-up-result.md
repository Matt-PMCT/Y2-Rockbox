# V35 Physical Volume-Up Result

Date: 2026-07-15

## Result

V35 Test B passed:

```text
Volume Up held before/during power-on -> stock Android recovery
```

The supplied 40.875-second video was inspected at 15 evenly spaced points:

- `0.00 s`: Innioasis startup logo.
- `2.73 s`: stock recovery red-triangle Android is visible.
- `2.73 s` through `38.15 s`: recovery graphic remains stable.
- No stock launcher, fastboot indication, reboot loop, or corrupted display appears in the video.

After the video, a long Power hold revealed the red `Android system recovery <` header and cyan separator line. This is the stock recovery text overlay/hidden-menu state, not an LK failure or brick.

## Interpretation

The physical result proves:

1. LK reads active-low keypad matrix bit 1 as held Volume Up.
2. The V35 branch writes `RECOVERY_BOOT` (`g_boot_mode=2`).
3. LK loads and starts the stock `recovery.img` path.
4. Volume Up is independent from the proven Volume Down fastboot route.
5. V35 now has two physically proven held-key destinations plus the no-key stock route.

## Safety

Do not navigate or select recovery commands, especially wipe/factory reset. Use the pinhole reset to leave recovery because long Power is also interpreted by recovery UI and can reveal/operate its text interface.

## Preserved Evidence

- Original video: `v35-volume-up-recovery-original.mp4`
- Original image: `v35-recovery-red-header-original.jpeg`
- Extracted contact sheet: `contact-sheet.jpg`
- Extracted frames: `frame-*.jpg`
- Video metadata: `video-metadata.json`

SHA-256:

```text
video EDD85C53A465C2B478DB1CF21F5F8E5CEB6BAB5D1AECBFBA8FBA13C18B3135BE
image 3946708C3FC23F74B41A3525588A24169A8AFA50CD48DBE43FD69459800A054B
```

## Next Test

Run the isolated Volume Down regression test. Expected result: stock fastboot and USB identity `VID_0BB4&PID_0C01`.
