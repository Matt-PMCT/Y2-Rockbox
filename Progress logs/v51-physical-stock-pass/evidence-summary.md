# V51 Normal Stock Physical Result

Date: 2026-07-16 (Australia/Sydney)

Result: PASS, with USB storage first appearing on the second connection

User-reported sequence:

1. Stock UI booted normally.
2. The media-scan popup and language menu appeared.
3. The stock root UI appeared.
4. Idle timeout worked.
5. Short-power sleep and wake worked.
6. The three-second power menu worked.
7. USB storage appeared on the second connection.
8. After storage was turned off and the cable was unplugged, sleep/wake and the
   three-second power menu still worked.

No Rockbox, Boot Settings, held-button route, or FASTBOOT test was mixed into this V51
normal-route gate.

Interpretation: removing Rockbox's Android HOME registration corrected the stock-path
UI/power failure seen in the recent boot+system pair builds. The result does not yet
prove the restored Rockbox route or return-to-stock behavior; those are the scoped V52
questions.

The powered-off removable SD was inspected afterward. It contained only older V35/V36
evidence and no fresh V51 debug session. V51's one-shot shared-storage collector most
likely ran before the removable card was mounted. V52 replaces that design with a
persistent internal record and repeated shared-storage copies.
