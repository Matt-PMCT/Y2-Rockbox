# V46 Physical Clean-Stock Pass

Date: 2026-07-16 (Australia/Sydney)

V46 was a complete standard firmware ZIP containing exact official stock for every
required file except the exact verified V42 `boot.img`.

Physical results:

- Idle timeout: pass.
- Short-power sleep/wake: pass.
- Three-second power menu: pass.
- Stock USB storage: pass.
- Sleep/wake after the USB-storage cycle: pass.
- Sleep/wake after unplugging: pass.
- Rockbox/alternate route: not run.

Conclusion: exact V42 `boot.img` alone is not sufficient to reproduce the complete V42
first-stock failure when every other packaged firmware image is official stock. The next
isolation package substitutes only exact V42 `system.img` into the complete official
image set.
