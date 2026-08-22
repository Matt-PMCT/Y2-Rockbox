# P12 Volume Long-Press V1 Physical Evidence

Date: 2026-08-22

Package SHA-256:
`6A6128C65664FD4391990123F5148DCC09F2AF27E38EBA936B7162F45656F5D1`

Flash result: `STEP:DONE`, `PROGRESS:100`.

Flash log SHA-256:
`E33CF240701527CE723F75C18ABFED98FA537848E8D4E5017898490C35B73367`

Physical result:

- Rockbox reached root after one post-flash pinhole reset.
- The Playback Settings option was present and defaulted to `No`.
- Disabled short presses and holds changed volume only.
- Enabled long-press skipping worked while the screen was awake.
- Enabled long-press skipping did not work while the screen was asleep,
  although short volume presses continued to change volume.

Disposition: partial pass, P12 remains in progress. V2 must cover the Android
screen-off volume path before this branch can be accepted or merged.
