# Y2 Rockbox Beta V3 Gate Feature List

Status: **PLANNED — BLOCKED ON BETA V2 COMPLETION**

This is the authoritative feature gate for **Beta V3**. **Beta V2** remains
governed by `BETA_2_RELEASE_CHECKLIST.md`. The legacy filename is retained as a
stable technical identifier; it is not the release label.

Do not begin by moving incomplete Beta V2 work into this list. Beta V2 must
first complete its existing release gates. Beta V3 must then retain that
accepted baseline and complete every checkbox below before it is published,
tagged, or described as complete.

## Community-feedback triage against Beta V2

Source: [Rockbox for the Innioasis Y2 - Public Beta V1 Reddit thread](https://www.reddit.com/r/innioasis/comments/1v9rs6u/rockbox_for_the_innioasis_y2_public_beta_v010/),
including comments reviewed on 2026-08-14.

| Community feedback | Beta V2 coverage | Beta V3 disposition |
| --- | --- | --- |
| Add track seeking | Included, physically passed, and merged as Beta V2 P10. | Do not duplicate. Retain as a Beta V3 regression requirement only. |
| Bluetooth does not work | Fully covered by Beta V2 item 7: settings, pairing, A2DP, controls, reconnect, and wired fallback. | Do not duplicate. Retain as a Beta V3 regression requirement only. |
| Missing/corrupt PictureFlow covers | Core stability is covered by Beta V2 item 8. | Keep core stability in Beta V2; add broader artwork formats, scaling, and diagnostics to Beta V3 item 5. |
| Existing music, themes, and configuration must survive | Covered by Beta V2 item 9, with rollback and release evidence in items 15-16. | Do not duplicate baseline preservation; Beta V3 item 9 adds the previously deferred update-safe public workflow. |
| Mac installation concern | Later thread feedback confirmed Mac installation works; Beta V2 final cross-platform evidence remains required. | Regression coverage only; not a new Beta V3 feature. |
| Manual theme did not appear | The reporter withdrew this after finding their own installation error. | Treat as diagnostics/documentation evidence under Beta V3 item 4, not as a confirmed loader bug. |
| Equalizer changes trigger a persistent crash/reboot loop | Not covered by Beta V2. | Beta V3 item 3. |
| Lyrics cannot be found while playing music | Not covered by Beta V2. | Beta V3 item 4. |
| Themes render at the wrong scale; users cannot tell 240p from 360p | Native theme persistence is covered, but compatibility labelling and diagnosis are not. | Beta V3 item 4. |
| Stock-visible artwork is missing in Rockbox and PictureFlow | Only the core PictureFlow stability portion is covered by Beta V2. | Beta V3 item 5 for normalization, interoperability, and diagnostics. |
| Predictable library ordering and faster large-library navigation | Not covered by Beta V2. | Beta V3 item 6. |
| Backup instructions do not clearly identify what a flash erases | Basic preservation, rollback, and final documentation are covered by Beta V2. | The update-safe installer and generated backup receipt remain Beta V3 item 9. |
| Upstream the work | Not covered by Beta V2. | Beta V3 item 10; external maintainer acceptance is not required for release. |
| Interest in PodOne and other 480x360 iPod-style themes | Not covered by Beta V2. | Beta V3 item 11. |

## Release-blocking feature gates

1. [ ] **Accepted Beta V2 baseline and non-regression**
   - Every Beta V2 release-blocking and approval checkbox is complete.
   - Start Beta V3 from the exact accepted Beta V2 source and artifact hashes.
   - Retain boot routes, USB lifecycle, Stock-overlay isolation, time/date,
     haptics, Bluetooth, PictureFlow stability, user data, controls, FM,
     rollback, guarded writing, and cross-platform reproducibility.

2. [ ] **Boot-animation presentation polish deferred from Beta V2**
   - Begin visible motion immediately with power-on feedback.
   - Remove the static first frame, excessive duration, dim phase, black gap,
     restart, title glitch, and upper-menu artifact.
   - Hand directly into Rockbox, Stock, and Boot Settings without changing the
     accepted route or fastboot safety behavior.

3. [ ] **Equalizer crash recovery and settings safety**
   - Reproduce and repair the reported crash for every EQ band, preset,
     enable/disable path, reset, Rockbox restart, cold boot, and MP3 playback.
   - Reject or repair invalid persisted DSP state.
   - Reset EQ must recover normal playback without reflashing.
   - If saved EQ state cannot load safely, playback must start with EQ bypassed
     and show a recoverable diagnostic rather than entering a reboot loop.

4. [ ] **Lyrics plus 480x360 theme compatibility and diagnostics**
   - Support and document the selected synchronized/plain-text lyric formats,
     filenames, storage paths, and Now Playing access route.
   - Clearly identify the Y2 build as native `480x360`/360p.
   - Diagnose wrong-resolution layouts, missing theme assets, incomplete
     `.rockbox` copies, and unsupported 240p assumptions.
   - Missing or malformed lyrics/themes must not affect playback or boot.

5. [ ] **Album-art normalization and PictureFlow interoperability**
   - Preserve the Beta V2 PictureFlow corruption/cache stability pass.
   - Accept common embedded artwork used successfully by Stock where memory
     and format support permit, with safe bounded scaling for oversized art.
   - Document when external `cover.jpg` is required and provide deterministic
     cache rebuild plus missing/invalid-art diagnostics.
   - Large, malformed, or unsupported artwork must not crash playback or poison
     the PictureFlow cache.

6. [ ] **Predictable library ordering and large-library navigation**
   - Qualify track number, disc number, album, artist, filename, and M3U order
     on both internal and microSD libraries.
   - Preserve selected ordering and browsing context across restart and cold
     boot.
   - Provide fast alphabetic or equivalent accelerated navigation without
     breaking normal click-wheel precision.

7. [ ] **Power-button hold/lock and deliberate wheel unlock**
   - Implement the feature deferred from Beta V2 at the app layer without
     changing the physical power-off safety path.
   - Lock must prevent accidental actions while playback continues.
   - Unlock must require a deliberate, documented full-wheel gesture and must
     not select through into the current screen.

8. [ ] **Wi-Fi settings and lifecycle qualification**
   - Open usable Wi-Fi settings without exposing or trapping the Stock launcher.
   - Prove scan, join, authentication failure, reconnect, sleep/wake, power-off,
     and coexistence with Bluetooth and playback.
   - Do not ship an unrestricted root or ADB service over Wi-Fi.

9. [ ] **Update-safe public installer, backup receipt, and recovery UX**
   - Consume an official user-supplied Y2 firmware package and verify its exact
     supported identity before patching.
   - Inventory internal storage, microSD, `.rockbox`, database, settings,
     themes, Android state, and the official recovery package.
   - Explain exactly what each operation erases or preserves and produce a
     human-readable backup/restore receipt.
   - Prove update, interrupted-update recovery, rollback, and preservation on
     both macOS and Windows without the unsafe updater path.

10. [ ] **Portable upstream contribution plan**
    - Separate generic Android/Rockbox fixes from Y2-only firmware, routing,
      hardware, and recovery policy.
    - Record the delta against the active `rockbox-y1/rockbox` lineage and
      official Rockbox, with focused tests and reviewable patch groups.
    - Submit suitable changes where maintainers consider them in scope.
      Upstream acceptance is external and is not itself a release blocker; the
      separable, documented patch plan is the gate.

11. [ ] **Community 480x360 theme channel**
    - Publish contribution rules covering resolution metadata, complete assets,
      screenshots, licensing, provenance, and supported Rockbox revision.
    - Add an automated compatibility smoke test and manual rendering check.
    - Qualify a small curated set, including community-requested minimal
      iPod-style themes where licensing permits.
    - Never overwrite or delete a user's existing themes during installation or
      resource updates.

12. [ ] **Repair the System → Restart Rockbox action**
    - Centre press must visibly acknowledge the request and restart Rockbox.
    - Return to the Rockbox root UI without a Stock foreground leak, black-screen
      deadlock, duplicate process, or loss of playback/settings state.
    - Prove the action repeatedly, after sleep/wake, and after USB storage use.
    - Keep the already accepted full power-off path unchanged.

13. [ ] **Final Beta V3 release evidence**
    - Rebuild the final candidate deterministically from pinned inputs.
    - Pass every focused gate above and the complete retained Beta V2 regression
      suite on physical hardware.
    - Complete macOS and Windows installation/update/rollback evidence.
    - Record immutable artifact hashes, source revisions, known limitations,
      recovery instructions, and project-owner approval.

## Beta V3 approval

- [ ] Beta V2 was released from its fully accepted baseline.
- [ ] Every Beta V3 gate above has physical evidence or an explicitly applicable
  documentation/reproducibility result.
- [ ] No Beta V2 release behavior regressed.
- [ ] Final hashes match the physically accepted artifacts.
- [ ] Project owner explicitly approves Beta V3 shipment.

Until all approval boxes are checked, Beta V3 remains **RELEASE BLOCKED**.
