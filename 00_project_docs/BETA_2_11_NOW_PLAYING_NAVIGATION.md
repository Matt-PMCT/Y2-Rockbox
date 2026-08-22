# Beta V2 Gate 11: Now Playing Navigation

Date: 2026-08-22

Current priority: `P03`

Original gate: `11`

Branch: `beta2/11-now-playing-navigation`

Worktree: `/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees/P04-now-playing-navigation`

Status: **ORIGINAL GATE MERGED; CENTRE-CONTEXT EXTENSION OFFLINE-PASSED — PHYSICAL REGRESSION OPEN**

The evidence-only branch was merged into local `main` at merge commit `575b76f`.
It adds no runtime delta. The inherited behavior must still be preserved and
rechecked on the final integrated candidate.

On 2026-08-22, a follow-up runtime extension added long-Centre access to the
Now Playing context menu while retaining short-Centre play/pause. Its complete
mapping and test contract are recorded in
`BETA_2_NOW_PLAYING_CONTEXT_AND_BUTTON_MAPPING.md`.

Historical entries below retain the former `P04` label and worktree directory;
the execution-order table is authoritative for the current `P03` label.

## Acceptance contract

- A short press of the Y2's physical Back/Menu key while Now Playing is open
  returns directly to the Rockbox root.
- A long press returns deliberately to the browser context that preceded Now
  Playing.
- Each gesture performs exactly one navigation action. A long press must not
  also trigger the short action when the key is released.
- A short Centre press toggles play/pause and a one-second Centre hold opens
  the Now Playing context menu exactly once.
- Releasing Centre after the long press must not also toggle play/pause.
- Playback continues and unrelated Now Playing controls do not regress.

## Source finding

The assigned parent baseline is commit
`0f9e71264acdceb9115327ec54da5974f1afd2c4` and its Rockbox submodule baseline
is `b5ceaa250ce987808b0026d96bcfbd8919d04f37`.

The required runtime implementation is already present in that submodule
baseline at `apps/keymaps/keymap-android.c`:

- `BUTTON_BACK | BUTTON_REL`, with `BUTTON_BACK` as its prerequisite, maps to
  `ACTION_WPS_MENU`;
- the first `BUTTON_BACK | BUTTON_REPEAT`, with `BUTTON_BACK` as its
  prerequisite, maps to `ACTION_WPS_BROWSE`;
- the release after a repeat does not satisfy the short-press prerequisite;
- the WPS dispatch in `apps/gui/wps.c` maps those actions to `GO_TO_ROOT` and
  `GO_TO_PREVIOUS_BROWSER`, respectively.

The Y2 has one physical Back/Menu control. Android keycode `4` is translated to
`BUTTON_BACK`, so the Back mappings are the hardware acceptance path. Separate
Menu mappings remain as compatibility behavior, but a distinct long-Menu
hardware test is not required.

That evidence-only finding remains true for the original P03 Back/Menu gate.
The 2026-08-22 follow-up intentionally adds a separate runtime delta in
`apps/keymaps/keymap-android.c`: long Centre now maps to `ACTION_WPS_CONTEXT`,
and short Centre uses an exact prerequisite so it cannot fire on release after
the hold. Android emits the Centre repeat after one second. The WPS context
dispatch reaches Rockbox's standard Onplay menu, including Bookmarks.

## Offline validation

Run from the P04 parent worktree:

```sh
python3 00_tools/validate_y2_beta2_now_playing_navigation.py
```

The validator is read-only and checks:

1. the exact and exclusive short/long Back mappings;
2. the compatible short/long Menu mappings;
3. modeled short-press and long-press event sequences;
4. suppression of short-action release-through after a long press;
5. the WPS root and previous-browser destinations;
6. Android Back-key translation;
7. Rockbox's prerequisite-matching contract; and
8. the exact short-Centre play/pause and long-Centre context mappings;
9. modeled Centre sequences and release-through suppression;
10. Android Centre translation and one-second repeat dispatch;
11. WPS context dispatch; and
12. bookmark-menu availability from that context.

Result on 2026-08-22: **12/12 passed**. No device was accessed and no firmware,
package, or flash artifact was created.

## Provisional pass evidence and current limit

V98 previously passed the focused physical behavior: a short press from Now
Playing reached the Rockbox root, while a long press returned to the prior
Files album list. That evidence is recorded near the top of
`00_project_docs/PROGRESS.md` under `V98 Installed; Now Playing Navigation
Passes`.

The project owner confirmed that V98 is the latest focused Back/Menu test. The
current source retains those physically passed mappings, while the new Centre
context route has passed its expanded `12/12` offline contract only.

This is not a final pass. Earlier V98 evidence cannot close the gate for a later
combined release candidate.

## Required final regression after integration

Only the integration owner may prepare and authorize the physical candidate.
On its exact recorded hash:

1. Start a known track from a Files album list and open Now Playing.
2. Short-press the physical Back/Menu key once. Require the Rockbox root, one
   action only, uninterrupted playback, and no context menu.
3. Reopen Now Playing and long-press the same key. Require the prior Files
   album list, one action only, uninterrupted playback, and no root flash on
   release.
4. Repeat from a Database browsing context and require the corresponding prior
   Database context on long press.
5. Confirm short Centre toggles play/pause exactly once.
6. Long-press Centre for one second. Require the Now Playing context menu once,
   no play/pause action on release, and working Bookmarks create/list access.
7. Confirm previous/next, seeking, volume, the dedicated Play/Pause control,
   Centre screen wake, and ordinary non-WPS Back behavior remain unchanged.

P04 becomes **Final pass** only after the same behavior passes on the final
integrated release candidate with recorded evidence.

## Handoff

- Files changed by the follow-up: this gate record, the dedicated mapping
  record, the read-only validator, and the Rockbox Android WPS keymap.
- Runtime code changed by the follow-up: the Centre mappings in
  `apps/keymaps/keymap-android.c`; the original Back/Menu mappings are
  unchanged.
- Artifacts and hashes: none.
- Physical testing during this P04 session: none; the latest V98 focused test
  is retained as the provisional pass evidence.
- Known failures: none found offline; hardware acceptance remains open.
- Integration state: the Centre-context extension is merged into local `main`
  at `369006dcd6d000d69dd09f3f7d46538486b551dd`, with Rockbox submodule
  `1dc8d4b0ac4e926d7e4536de723b435739b2bbbd`. A new P11-based test build is
  required before physical acceptance.
