# Beta 2 Gate 11: Now Playing Navigation

Date: 2026-08-21

Priority: `P04`

Original gate: `11`

Branch: `beta2/11-now-playing-navigation`

Worktree: `/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees/P04-now-playing-navigation`

Status: **READY FOR PHYSICAL TEST — PROVISIONAL BEHIND P01–P03**

## Acceptance contract

- A short press of the Y2's physical Back/Menu key while Now Playing is open
  returns directly to the Rockbox root.
- A long press returns deliberately to the browser context that preceded Now
  Playing.
- Each gesture performs exactly one navigation action. A long press must not
  also trigger the short action when the key is released.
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

No runtime source change is necessary on P04. Adding another implementation
over the inherited mapping would duplicate already physically exercised code
and increase integration risk.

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
8. retention of Centre-button play/pause.

Result on 2026-08-21: **8/8 passed**. No device was accessed and no firmware,
package, or flash artifact was created.

## Retained physical evidence and current limit

V98 previously passed the focused physical behavior: a short press from Now
Playing reached the Rockbox root, while a long press returned to the prior
Files album list. That evidence is recorded near the top of
`00_project_docs/PROGRESS.md` under `V98 Installed; Now Playing Navigation
Passes`.

The authoritative P04 status nevertheless remains open until this branch is
integrated after P01–P03 and the exact rebuilt candidate passes again. Earlier
V98 evidence is not a final pass for a later combined release candidate.

## Required physical test after integration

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
5. Confirm Centre still toggles play/pause and that previous/next, volume, and
   ordinary non-WPS Back behavior remain unchanged.

A successful focused run advances P04 to **Focused pass**. It becomes **Final
pass** only after the same behavior passes on the final integrated release
candidate with recorded evidence.

## Handoff

- Files changed: this gate record, the read-only P04 validator, and the latest
  progress entry.
- Runtime code changed: none; the required mapping is inherited from the exact
  Rockbox submodule baseline above.
- Artifacts and hashes: none.
- Physical testing in this branch: none.
- Known failures: none found offline; hardware acceptance remains open.
- Integration state: safe to review, but provisional behind P01–P03 and not
  eligible for physical acceptance until the accepted baseline reaches P04.
