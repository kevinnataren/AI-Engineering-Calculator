# Rev A validation record

[Virtual fit review](FIT_REVIEW.md) found a 0.25 mm projected overlap. The revised Pi position leaves 0.225 mm minimum nominal clearance. Physical clearance is unverified.

Electronic design checks passed on 2026-12-15. Physical sign-off pending.
The design has never been measured in a closed donor or tested under load here.
Record operator, date, board revision, instrument and results next to each physical check.

- [x] KiCad 10.0.8 ERC and DRC, no violations, no unrouted pads and no schematic mismatch.
- [x] All 50 contact pairs, 15 GPIO assignments, power nets, UART pads, hole centers and outline compared to design tables.
- [x] Both PlatformIO environments compiled. Host tests cover all 86 switch positions across both maps, bounce, rollover and chords.
- [ ] Measure the donor, shell ribs, post diameters and board thickness. Correct the drawing and recheck the 1:1 paper template against **all** carbon pills including arrows.
- [ ] Use a rigid mockup. Verify fastener clearances, contact pressure, key travel, camera field of view, screen window and every cable bend. Check rear clearance around U1 and converter without forcing the case.
- [ ] Review footprints against purchased MPNs, pin-one markings, LDO stability, capacitor bias, UART voltage and test access. Recheck stock thickness and inside cut radii with the fab.
- [ ] Qualify the proposed off-board supply separately on a dummy load. Size fuse, switch, low-voltage cutoff and wire from measured current and approved cell data. Keep the battery harness disconnected until qualified.
- [ ] Retest ERC, DRC with parity and design-table audit after corrections. Approve prototype plots only after all pre-fabrication checks above.

Release signed:

## After plot generation

Inspect both copper layers, mask clearances, cutouts, edge and drills in a second viewer. Confirm mask opens both electrodes per key and no paste is requested on switches. Treat any generated files as review copies until inspected. The manual order is a separate decision.

## After assembly

1. Inspect for bridges and exposed-pad wetting. With no sources attached, test resistance to ground, continuity J1→J2 and J3→J4, and isolation of BAT from V5.
2. Leave Pi and battery unplugged. Power J3 only with a current-limited 5 V bench supply. Verify TP1, EN and all signal voltages. Check for heating. Flash over J6 and check each key against the CSV.
3. Power off before attaching the Pi. Test the complete stack on regulated power. Capture three pages, solve once, switch modes during the request and verify clear and timeout. Test without Wi-Fi and after reboot.
4. Measure current and voltage at the Pi through boot, screen brightness changes, capture and Wi-Fi bursts. Record peak current, minimum voltage and temperatures. Check for throttling and resets. Repeat in the shell.
5. Only with independently qualified protection, repeat on the battery path. Measure runtime to safe shutdown. Reject any cell reversal, overheating, undervoltage or reboot. Never charge cells through this PCB.
