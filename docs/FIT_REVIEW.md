# TI-83 Plus virtual fit review · 2026-12-15

**Order decision — hold.** The computer body fits the corrected *drawing* with 0.225 mm to spare at the tightest points. There is no verified tolerance for the actual posts, screw heads, plugs or rear cover. The [fit sheet](../pcb/mechanical/fit-letter.pdf) and KiCad placement rectangle now agree.

## A conflict in the original drawing

The [Zero 2 W mechanical drawing](https://pip-assets.raspberrypi.com/categories/584-raspberry-pi-zero-2-w/documents/RP-008358-DS-1-raspberry-pi-zero-2-w-mechanical-drawing.pdf) specifies a 65 × 30 mm board. Coordinates below use the same front datum as [profile.json](../pcb/mechanical/profile.json). The limiting top notch reaches y = 3.800. The center hole starts at 36.800 − 5.100 / 2 = 34.250. A rectangular body spanning both has 30.450 mm of vertical room.

| Dimension in mm | Original | Revised |
|---|---:|---:|
| Top edge of Pi body | 4.500 | 4.025 |
| Bottom edge of Pi body | 34.500 | 34.025 |
| Distance to deep top notch | 0.700 | 0.225 |
| Distance to center opening | −0.250 | 0.225 |

The revised KiCad drawing and rear placement exclusion shift the body 0.475 mm toward the display. No copper, mounting hole or keypad geometry changed. This centers the body between those two limits, giving the largest equal margins possible at this orientation in this bay. A 0.25 mm shift in either vertical direction would use up that margin. A planar intersection with a hole signals a possible post conflict. Whether parts touch depends on height. A deliberate spacer could help only if rear clearance is confirmed.

The central 24 mm camera ribbon guide and Pi projection overlap in plan. They must occupy separate heights or use a different path. The keep-out excludes rear footprints but cannot verify an HDMI plug, OTG adapter, micro-USB lead, CSI bend, solder, standoff or insulation. No pinching, compression or forced closure is allowable. An alternate location over the lower battery compartment also needs depth data.

## Screen of the installed membrane

Manually marked 50 dark pill centers and 12 locating features in each of two separate 1080 × 1440 rear views. A is the empty screen opening, B is the view with the Pi 3 A+ above the membrane. The original printed circuit photo used for layout is a different view. Only [pixel coordinates](../pcb/mechanical/observations.csv) are included. The photos stay private.

For each key, fit a perspective transform from the other 49 centers to the Rev A positions and predict the omitted center. This checks relative spacing. The fit uses the proposed board as its scale reference, so it cannot detect an overall scale error. Pixel marking, lens distortion, parallax and membrane movement also contribute to the values.

| Nominal distances | View A | View B |
|---|---:|---:|
| Median held-out error | 0.19 mm | 0.15 mm |
| Largest held-out error | 0.88 mm, ENTER | 0.76 mm, GRAPH |
| Center post offset | 0.49 mm | 0.23 mm |
| Lower left post offset | 0.56 mm | 0.42 mm |
| Lower right post offset | 0.37 mm | 0.46 mm |
| Lower locator offset | 0.33 mm | 0.49 mm |

Post estimates use a fit to all 50 keys. Post centers lie inside the four drawn holes, but outside diameters and screw heads are unknown. The lower left post would have only about 1.17 mm available radius at the estimated position in view A. Check all side clips as well. Changing the holes on this evidence alone could make alignment worse.

A second comparison used the [TI83x project at e89f5e8](https://github.com/pjschinske/TI83x/tree/e89f5e85525acb240515620dcb40610be65b7293). Mirroring its switch centers with x = 104.5 − X and y = Y − 83, matching arrows by location and omitting its extra S51, the largest difference across 50 centers is 0.35 mm at ENTER. Both lower mounting centers differ by about 0.75 mm vertically. This other design informed the original pitch estimate. It is a consistency check, not a measured copy of this case.

## Reproduction and decision

Run `python3 pcb/tools/fit_screen.py` with NumPy for [all positions and residuals](../pcb/checks/fit-screen.csv). Run `./pcb/verify.sh` for electrical checks and the actual board rectangle against cutouts. A nominal overlap fails the geometry check. Passing it is insufficient for production.

When the owner is unavailable, a local prototype shop with the actual shell, membrane, original PCB and components can take the measurements and test a rigid mockup. A remote review of the same photos cannot establish contact pressure or assembled thickness. Keep the [validation record](VALIDATION.md) unsigned until measurements and power checks exist.
