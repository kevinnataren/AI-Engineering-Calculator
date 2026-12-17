# Project state · 2026-12-15

**Next decision: validate the physical design.** Rev A is on branch `rev-a-zero2w`, based on the project knowledge base at `8b193ff`. The earlier Pi prototype is preserved at `67294bd`. See [decisions D018–D022](DECISIONS.md).

| Area | Evidence | Outstanding |
|---|---|---|
| Desktop prototype | Owner reported working Pi 5 / 3 A+, Waveshare touch, camera, solver and USB keypad before Rev A | Regression on actual devices after the new app changes |
| Python | [Offline integration tests](TESTS.md) exercise math, navigation and OpenAI request construction | Live API access, final LCD layout, camera focus and Zero 2 W memory use |
| ESP32-S3 | Both firmware profiles compile. Host tests exercise 50 + 36 positions. | Flash and scan a real assembled board |
| PCB | [KiCad 10 sources](../pcb/README.md), routed two layers, ERC and DRC clean under project rules | Measure actual TI donor, membrane, holes, component heights and cables |
| Power | Separate raw and regulated pads, off-board converter proposed | Qualify protection, startup peak, rail stability, heat and runtime |

The compact target uses **Zero 2 W**, direct CSI, mini HDMI and OTG touch. The 3 A+ remains a fallback. Four AAA cells are a proposed experiment only. No fabrication order, battery approval, deployment, live API call or on-device test was performed in this revision.

[Virtual fit review](FIT_REVIEW.md) corrected the Pi projection. Only 0.225 mm of nominal clearance remains, excluding cable and fastener volumes.

Read [hardware](hardware.md) and [software](software.md) before testing. Record measurements in [validation](VALIDATION.md). The [printable overlay](../pcb/mechanical/fit-letter.pdf) is a verification tool. Do not upload it as production data.
