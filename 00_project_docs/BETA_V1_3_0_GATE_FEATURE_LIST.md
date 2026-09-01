# Y2 Rockbox Beta V3 Gate Feature List

Status: **PLANNED — BLOCKED ON BETA V2 COMPLETION**

This is the authoritative feature gate for **Beta V3**. **Beta V2** remains
governed by `BETA_2_RELEASE_CHECKLIST.md`. The legacy filename is retained as a
stable technical identifier; it is not the release label.

Beta V3 must start from the exact accepted Beta V2 source and artifact hashes.
Incomplete Beta V2 work must not be moved here merely to make Beta V2 appear
complete.

## Scope decisions

- The external-microSD database comment is not a Beta V3 gate. The expected
  user flow is `Settings -> General Settings -> Database -> Initialize Now` or
  `Update Now`, followed by a Rockbox restart. Reopen this only if the failure
  reproduces on a current build after that complete flow.
- The equalizer crash/reflash report came from one Reddit comment and has not
  been independently reproduced. Retain it as background feedback only. Do not
  schedule it as a Beta V3 gate unless repeated reports or a current-build
  reproduction establish a pattern.
- Track numbers and durations in Database results are controlled by
  `.rockbox/tagnavi.config` formatting, not by the active theme. Playlist Viewer
  separately exposes `Show Indices` and `Track Display`. Beta V3 item 6 will
  investigate both surfaces and provide a supported user-facing presentation
  choice without treating the behavior as a theme defect.
- Broader artwork handling and Stock/PictureFlow interoperability now belong to
  Beta V2 P11. They are not duplicated in Beta V3.
- Startup presentation and duration remain owned by Beta V2 P14. A separate
  power-down presentation regression was observed after the passing P15 matrix:
  shutdown completed, but the expected animation did not render cleanly. Beta
  V3 gate 1 therefore repeats the cross-route shutdown checks and qualifies the
  power-down animation without reopening P14 or P15.
- Wider Bluetooth-device compatibility, including AirPods, may be investigated
  after Beta V2. It carries no compatibility promise and is not a Beta V3
  release blocker.
- Output-volume-range calibration is not planned as a Beta V3 gate.
- Updater CE packaging was implemented during Beta V2 release preparation as a
  deterministic `rom_y2.zip` alongside the previous-release package type.
  Catalogue follow-up remains in GitHub issue #6 and does not become a Beta V3
  feature gate.
- Power-button hold/lock and wheel-unlock work is cancelled.
- Wi-Fi work is parked indefinitely. Retain the research, but do not schedule
  implementation until community demand justifies it.
- The established Y1 theme channel is sufficient. Do not create a separate Y2
  theme-channel project.
- Video playback remains a Stock feature. Shuffle is already supported and
  needs regression coverage only.

## Release-blocking feature gates

1. [ ] **Accepted Beta V2 baseline and non-regression**
   - Every Beta V2 release-blocking and approval checkbox is complete.
   - Start Beta V3 from the exact accepted Beta V2 source and artifact hashes.
   - Retain the complete accepted Beta V2 behavior and safety contracts.
   - Repeat the final P15 Rockbox, Stock and Boot Settings route matrix and
     explicitly verify every operator-requested shutdown. The power-down
     animation must render cleanly and consistently before the screen turns
     off, without a missing animation, glitch, stale UI frame, unintended wake
     or route-specific difference.

2. [ ] **Lyrics plus 480x360 theme compatibility and diagnostics**
   - Support and document selected synchronized/plain-text lyric formats,
     filenames, storage paths, and the Now Playing access route.
   - Clearly identify the Y2 build as native `480x360`/360p.
   - Diagnose wrong-resolution layouts, missing theme assets, incomplete
     `.rockbox` copies, and unsupported 240p assumptions.
   - Missing or malformed lyrics/themes must not affect playback or boot.
   - Reuse the existing Y1 theme channel rather than creating a separate one.

3. [ ] **High-resolution FLAC stability**
   - Reproduce the reported failure on long-running high-resolution FLAC,
     including the reported 192 kHz case.
   - Record codec, container, bit depth, sample rate, channel count, file hash,
     failure time, and runtime diagnostics.
   - Supported formats must play through complete tracks without crash,
     restart, truncation, or corrupted output.
   - Unsupported combinations must fail truthfully and safely rather than
     crashing after playback begins.

4. [ ] **DAC and wired-audio path qualification**
   - Identify the actual Android/MediaTek audio path used by Rockbox and Stock.
   - Determine whether direct access to the Y2 DAC is technically available
     without weakening route, volume, power, or recovery safety.
   - Compare supported wired playback against Stock using repeatable files and
     output hardware.
   - If direct DAC access is not safely achievable, document the verified audio
     path and limitation rather than claiming unsupported hardware control.

5. [ ] **Settings action audit and Restart Rockbox repair**
   - Inventory every Y2-visible Rockbox Settings action and record whether it
     is functional, intentionally unsupported, or misleading on this target.
   - Remove or clearly label entries that cannot safely work on the Y2.
   - Repair `System -> Restart Rockbox`: Centre must acknowledge the request and
     return to Rockbox without a Stock leak, black-screen deadlock, duplicate
     process, or loss of playback/settings state.
   - Prove the restart repeatedly, after sleep/wake and after USB storage use.

6. [ ] **Database and Playlist track-line presentation controls**
   - Identify the exact Database and Playlist Viewer surfaces that prepend
     track numbers and append duration.
   - Separate Database `tagnavi.config` formatting from Playlist Viewer
     `Show Indices` and `Track Display` behavior.
   - Provide a supported user-facing way to choose among plain title, track
     number plus title, title plus duration, and the combined presentation
     where each surface supports it.
   - Preserve the selected presentation across Rockbox restart and theme
     changes without altering tag metadata, database order, playlist order, or
     playback behavior.
   - Verify long titles remain readable at 480x360 and document any format that
     still requires `tagnavi_user.config` rather than a normal Settings toggle.

7. [ ] **Final Beta V3 release evidence**
   - Rebuild the final candidate deterministically from pinned inputs.
   - Pass every focused gate above and the complete retained Beta V2 regression
     suite on physical hardware.
   - Record immutable artifact hashes, source revisions, known limitations,
     recovery instructions, and project-owner approval.

## Beta V3 approval

- [ ] Beta V2 was released from its fully accepted baseline.
- [ ] Every Beta V3 gate above has physical evidence or an explicitly
  applicable documentation/reproducibility result.
- [ ] No Beta V2 release behavior regressed.
- [ ] Final hashes match the physically accepted artifacts.
- [ ] Project owner explicitly approves Beta V3 shipment.

Until all approval boxes are checked, Beta V3 remains **RELEASE BLOCKED**.
