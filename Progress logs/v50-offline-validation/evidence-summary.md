# V50 Offline Evidence Summary

V50 is the corrective test for the controlled V49 boot+system interaction failure. It
uses exact V42 boot, a V42 system whose APK no longer finishes its HOME activity after
launching stock, and exact official stock for every other packaged firmware file.

Canonical complete-ZIP SHA-256:
`8CE425C02C73E356D8B0F03BD4D840BE7F1DD6E7D6475CFD4BEB0BE74AE36EB0`

The APK, sparse system image, and complete ZIP were each rebuilt twice with identical
hashes. Dedicated structural validation passed 26/26 and generic Y2 package-shape
validation passed. Compiled-code comparison found exactly two changed classes versus
V42: `Y2FirmwareHomeActivity` and diagnostic-only `Y2Marker`. The V42 HOME `finish()`
instruction is absent, all other compiled classes are exact, and all 42 native libraries
are byte-identical.

Physical testing remains blocked on a newly restored and fully passing official-stock
baseline with the removable SD installed. The V50 gate is normal no-button stock only
and must stop at the first failure.
