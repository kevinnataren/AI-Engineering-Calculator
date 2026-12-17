# AI Engineering Calculator · Rev A

**Prototype for fit and bench review. Fabrication on hold.** Open [Keystone.kicad_pro](Keystone.kicad_pro) with KiCad 10. Keep both KEY libraries and the two library tables next to it. [Schematic PDF](checks/schematic.pdf) · [Print at 100% on Letter](mechanical/fit-letter.pdf) · [BOM](BOM.csv) · [Wiring](../docs/hardware.md)

| Front • membrane | Rear • components, viewed from behind |
|---|---|
| ![Front](checks/top.png) | ![Rear](checks/bottom.png) |

The images show bare copper and mask renders. They do not simulate component heights. The two-layer layout has an estimated 70.8 × 114.55 mm envelope, 1.2 mm trial stock, 1 oz copper, 0.20 mm signal tracks, 0.18 mm clearance, 0.70/0.30 mm vias and two ground fills. The 2.5 mm battery, 5 V and return trunks are provisional. Review their temperature rise and voltage drop with the harness and loads attached.

## Geometry and fabrication

See the [virtual fit review](../docs/FIT_REVIEW.md) for the corrected Pi body position, photo comparison and clearance limits.

The keypad occupies the lower bay. The top stays open for the existing HDMI controller, display and direct CSI cable. A rear keep-out reserves a 65 × 30 mm projection for a Pi. It provides no allowance for cable protrusion. There is no claim that the Pi, display, converter and cells all fit with the cover closed.

The [50 contact centers](mechanical/keys.csv) and [profile](mechanical/profile.json) are in mm from a common front-view datum at KiCad (65,40). The front is F.Cu and rear is B.Cu. Each SW footprint has two exposed interleaved combs, no paste and a single intentional mask opening limited to the contact. Tent all vias on both sides. Use a flat finish such as ENIG for prototype testing. Inspect contact resistance and wear before selecting a production finish. J1 through J6 are solder or probe pads. Keep adhesive and solder away from carbon pills.

The design uses the user's original front PCB and keypad photographs, corrected for perspective using the approximately 14 mm key pitch. The pitch and spacing were cross-checked against [pjschinske/TI83x](https://github.com/pjschinske/TI83x/tree/e89f5e85525acb240515620dcb40610be65b7293) (CERN-OHL-S-2.0). This is a new layout and circuit. The photo and reference differ around the arrow cluster, screw recesses, display and lower edge. A photograph without a ruler cannot establish absolute tolerances. Through cutouts appear as milled Edge.Cuts circles. Confirm cutter radii at all inside corners with the fabricator.

## Verification

From this folder run `./verify.sh`. See [ERC](checks/erc.txt) and [DRC including schematic parity](checks/drc.txt). The schematic, PCB and local libraries are the editable masters. After an edit update the tables for changed geometry, regenerate the fit sheet using `python3 tools/fit.py` with ReportLab and repeat all checks. The switch/pin consistency test reads the actual board and firmware. Inspect the schematic and fabrication plots independently.

Before generating order files, complete [the checklist](../docs/VALIDATION.md). After signing off, run `./fabricate.sh`. Review every layer and drill file in a separate Gerber viewer. The ZIP is for a bare board. Reflow U1 including its ground pad before attaching the membrane. No automated assembly placement order is provided.
