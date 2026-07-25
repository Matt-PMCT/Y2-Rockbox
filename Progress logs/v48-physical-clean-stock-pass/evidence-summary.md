# V48 Physical Clean-Stock Pass

Date: 2026-07-16 (Australia/Sydney)

V48 is exact official stock for every required firmware file except exact verified V42
`lk.bin`.

Physical results:

- Normal no-button stock UI readiness: pass.
- Idle timeout: pass.
- Three short-power sleep/wake cycles: pass.
- Three-second power menu: pass.
- Stock USB storage on/off: pass.
- Sleep/wake after USB and after unplugging: pass.
- Rockbox, Boot Settings, Volume-key routes, and FASTBOOT: not run.

Conclusion: V42 LK alone is not sufficient to reproduce the complete V42 power failure
or V47's UI-readiness failure against all other official images. The next pairwise test
uses exact V42 boot+system with official LK/recovery.
