# Hardware and wiring

Rev A is a **keypad and distribution board**. The Pi, camera, LCD controller, battery protection and converter remain separate. Start with [the schematic](../pcb/checks/schematic.pdf), [parts list](../pcb/BOM.csv) and [physical release checks](VALIDATION.md). All measurements and voltage tests are pending. Use the [manufacturer references](SOURCES.md) for orientation, ratings and commissioning.

## Harness

Read the pad names from the **component side** of the board. Both rails share GND. There is no on-board reverse-polarity protection, fuse, charging circuit, cell cutoff, source selector or 5 V conversion. Insulate and strain-relieve all soldered leads. Recheck for unintended paths between supplies before power is applied.

| Pads | Connection |
|---|---|
| J1.1 B+, J1.2 G | Proposed matched 4 × AAA series pack through external fuse near pack, protection and rated power switch. Leave disconnected for bench work. |
| J2.1 B+, J2.2 G | Raw battery rail to external buck-boost VIN and GND. Direct connection to J1. |
| J3.1 +5, J3.2 G | Verified 5 V return from regulator **or** current-limited bench supply. Use a single source. |
| J4.1 +5, J4.2 G | Same 5 V rail as J3. Use a verified micro-USB power lead to the Pi Zero 2 W PWR IN port. |
| J5.1 TX, J5.2 G | ESP GPIO43 via 1 kΩ to Pi GPIO15/RXD on physical pin 10, ground on pin 6. 3.3 V logic. Leave Pi TX unused. |
| J6.1 RX, J6.2 TX, J6.3 G | Programming probe. Connect a **3.3 V logic** USB-UART adapter TX to RX, RX to TX and GND to G. Leave its supply pin disconnected. |
| J6.4 EN, J6.5 B0 | Temporary reset and boot contacts. Normally pulled up. |
| TP1 | Measure local 3.3 V against GND. This rail supplies the ESP32-S3. |

## Screen and camera

- Trial computer is a headerless Zero 2 W. Connect mini HDMI to the LCD controller HDMI input. Reserve its single micro-USB **data** port for a host OTG adapter and the display USB-C touch lead. Verify cable orientation, VBUS direction, current demand and display hardware revision. Avoid a second source feeding the Pi through touch USB.
- Connect the Camera Module 3 Wide NoIR directly to CSI with a standard-to-mini 15-to-22-pin **camera** cable. Power down before opening cable latches. The keyboard PCB ends below the screen to allow ribbon passage. No CSI conductors on Rev A.
- Keep the LCD controller with its panel. Check lens clearance and the Pi antenna against the plastic, battery tray, ground planes and cables. No ESP radio use is required.
- Continue desktop validation on the Pi 5 or Pi 3 A+ using the original cables and their own rated supplies. The Rev A power lead is specific to the Zero target.

## Power experiment

Start with the separate bench procedure in [VALIDATION](VALIDATION.md). Check pin polarity with a meter. Never join J2 positive to J3 positive. Never route the full load through U2. The AP2112 only supplies keypad logic. At 150 mA its illustrative dissipation is (5 − 3.3) × 0.15 = 0.255 W. Verify temperature under load in the actual case.

Pololu S13V30F5 is a candidate on leads. Its output capability varies with input voltage and cooling. A 5 V rail drawing 1.5 A at 4.0 V pack voltage and 85% conversion efficiency would require 5 × 1.5 / (4.0 × 0.85) = **2.21 A through each series cell**. This is an example, not a measurement or an approved load. Measure startup and peak load, rail minima, sag, temperature and runtime with the actual cells. Reject the pack if cell specifications, converter limits, safe shutdown or clearances cannot be met. Use regulated external power in that case. Do not use the converter minimum input voltage as a cell protection threshold.

## Keypad firmware

The [map](../pcb/mechanical/keys.csv) relates TI legends to electrical rows and columns. The [source](../esp32_keypad/src/layout.h) sets rows to GPIO 4, 5, 6, 7, 15, 16, 17, 18, 8, 9 and columns to GPIO 10–14. One row pulls low at a time. Others float. The firmware accepts one key after 30 ms, rejects chords and waits for release.

Build with PlatformIO on a development machine. The default build preserves the original USB prototype. The integrated module needs the rev-a environment.

```bash
cd esp32_keypad
python -m platformio run -e esp32-s3 -e rev-a
```

After assembly inspection, leave the Pi disconnected. Use J3 and a current-limited bench supply. Confirm 3.3 V at TP1 before attaching the J6 probe. Hold B0 low, pulse EN low, release EN, then release B0 to enter the serial loader. Substitute the actual service port below. After flashing, reset with B0 released. Confirm each event at 115200 8N1, close the monitor, then power down before connecting J5.

```bash
python -m platformio run -e rev-a -t upload --upload-port /dev/ttyUSB0
python -m platformio device monitor --port /dev/ttyUSB0 --baud 115200
```

The printed ON key sends HOME while running. It cannot switch battery power. Shut the operating system down before disconnecting power.
