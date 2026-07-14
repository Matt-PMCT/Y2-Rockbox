# Y2 Rockbox System Prototype V20 Theme Candidates

Date: 2026-07-14

Status: planning only; no V20 build started.

## Purpose

Capture theme candidates for build V20 after the V18/V19 iClassic testing.

The current visible issue is that the iClassic-derived menu layout uses a left menu plus right-side art/status panel, matching later iPod Classic firmware more than the older iPod Video/5th gen full-width list style. The user prefers a 5th gen-like full-width menu without the right-side current-track art panel and without theme edition/changelog notes in normal browsing.

## Theme Source Folder

Use the same local y1-community theme checkout already used for V16/V18/V19 theme packaging:

```text
13_external_tools/y1-community-themes
```

The requested SNAZZ3 theme is already present locally:

```text
13_external_tools/y1-community-themes/SNAZZ3_360p/.rockbox
```

The best-fit 5th gen-like candidate found in the same folder is:

```text
13_external_tools/y1-community-themes/PodOne_360p/.rockbox
```

Remote references:

```text
https://github.com/y1-community/themes/tree/main/SNAZZ3_360p
https://github.com/y1-community/themes/tree/main/PodOne_360p
```

Local theme checkout commit at review time:

```text
b026e4e55889800bd742dbae85f298698ab702f1
```

## Requested Theme To Package

SNAZZ3 should be packageable/selectable in V20.

Inventory:

```text
.rockbox/themes/SNAZZ3.cfg
.rockbox/wps/SNAZZ3.wps
.rockbox/wps/SNAZZ3.sbs
.rockbox/wps/SNAZZ3/*.bmp
.rockbox/fonts/*KodeMono*.fnt
```

Config references:

```text
wps: /.rockbox/wps/SNAZZ3.wps
sbs: /.rockbox/wps/SNAZZ3.sbs
font: /.rockbox/fonts/35-KodeMono-SemiBold.fnt
```

Notes:

- SNAZZ3 is CC-BY-SA 4.0 according to the theme header.
- SNAZZ3 is useful as a selectable theme, but it is not the best match for the requested 5th gen iPod layout.
- Its SBS menu viewport is centered/narrower (`%Vi(menuViewport,30,103,420,195,4)`), so it still does not use the entire 480px screen width.
- Its WPS uses album art (`%Cl(0,0,105,105,c,c)` and `%Cd`), so it does not satisfy the no-album-art preference for the active Now Playing screen.

## Recommended 5th Gen-Like Candidate

Use `PodOne_360p` as the V20 theme candidate for the preferred iPod Video/5th gen-style layout.

Inventory:

```text
.rockbox/themes/PodOne.cfg
.rockbox/wps/PodOne.wps
.rockbox/wps/PodOne.sbs
.rockbox/wps/PodOne.fms
.rockbox/wps/PodOne/*.bmp
.rockbox/fonts/*ChicagoFLF.fnt
.rockbox/icons/Barebones-4x14.bmp
```

Config references:

```text
wps: /.rockbox/wps/PodOne.wps
sbs: /.rockbox/wps/PodOne.sbs
fms: /.rockbox/wps/PodOne.fms
font: /.rockbox/fonts/29-ChicagoFLF.fnt
iconset: /.rockbox/icons/Barebones-4x14.bmp
viewers iconset: /.rockbox/icons/Barebones-4x14.bmp
```

Why this is the better match:

- The menu UI viewport is full width: `%Vi(-,0,43,480,313,-)`.
- The WPS is text/progress based and does not define album-art draw tags (`%Cl`/`%Cd`).
- It is visually closer to the older iPod list UI than the current iClassic-MOD split menu.
- It avoids the right-side current-track art panel during menu/database browsing.

Known caveat:

- While browsing themes, `PodOne.sbs` shows `PodOne r75` as the title for the theme menu. That is not a persistent right-side edition panel, but it may still be worth removing in a local V20-derived variant if the user wants no theme-version text anywhere.

## V20 Packaging Direction

When creating V20 scripts, define all theme dirs explicitly:

```bash
ICLASSIC_THEME_DIR="$WINDOWS_REPO/13_external_tools/y1-community-themes/iClassic_v1.2_360p"
SQUARE_THEME_DIR="$WINDOWS_REPO/13_external_tools/y1-community-themes/iClassic_Square_Reworked_360p"
SNAZZ3_THEME_DIR="$WINDOWS_REPO/13_external_tools/y1-community-themes/SNAZZ3_360p"
PODONE_THEME_DIR="$WINDOWS_REPO/13_external_tools/y1-community-themes/PodOne_360p"
```

Then overlay each complete `.rockbox` subtree into `rockbox-full.zip` before `make apk`:

```bash
(cd "$ICLASSIC_THEME_DIR" && zip -q -r "$BUILD_DIR/rockbox-full.zip" .rockbox)
(cd "$SQUARE_THEME_DIR" && zip -q -r "$BUILD_DIR/rockbox-full.zip" .rockbox)
(cd "$SNAZZ3_THEME_DIR" && zip -q -r "$BUILD_DIR/rockbox-full.zip" .rockbox)
(cd "$PODONE_THEME_DIR" && zip -q -r "$BUILD_DIR/rockbox-full.zip" .rockbox)
```

Recommended V20 default test config:

```text
wps: /.rockbox/wps/PodOne.wps
sbs: /.rockbox/wps/PodOne.sbs
fms: /.rockbox/wps/PodOne.fms
font: /.rockbox/fonts/29-ChicagoFLF.fnt
iconset: /.rockbox/icons/Barebones-4x14.bmp
viewers iconset: /.rockbox/icons/Barebones-4x14.bmp
backdrop: -
statusbar: off
ui viewport: -
```

Keep `iClassic-MOD`, original `iClassic`, and `SNAZZ3` packaged as selectable fallbacks unless payload size becomes a problem.

## V20 Acceptance Checks

After flashing V20:

1. Confirm `Settings -> Theme Settings -> Browse Themes` lists `PodOne`, `SNAZZ3`, `iClassic-MOD`, and `iClassic`.
2. Confirm the default menu uses full screen width, not the split iClassic left-list/right-art layout.
3. Confirm Database browsing does not show current-track album art on the right side.
4. Confirm Now Playing does not show album art in the default `PodOne` theme.
5. Confirm text remains readable on the Y2 physical display.
6. Confirm switching back to `iClassic-MOD` still works if the user wants the V18 artwork-fix theme.
