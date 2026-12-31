# AI Engineering Calculator

Kevin Nataren · Electrical Engineering

**Rev A is a routed design for prototype review. Fabrication is on hold.** The software also runs with the original USB keypad or touchscreen alone. The handheld target is a TI-83 Plus shell, its original membrane, a headerless Raspberry Pi Zero 2 W and a Waveshare 480 × 640 portrait display.

[Start on Raspberry Pi](docs/software.md) · [PCB and schematic](pcb/README.md) · [Print the fit sheet](pcb/mechanical/fit-letter.pdf) · [Wiring](docs/hardware.md) · [Validation](docs/VALIDATION.md)

| Keypad face | Component side |
|---|---|
| ![50 membrane contacts on the front of Rev A](pcb/checks/top.png) | ![Back of Rev A showing power, keypad module and serial connections](pcb/checks/bottom.png) |

## Using the calculator

| Mode | Function | Connection |
|---|---|---|
| CALC | Scientific arithmetic, trig in degrees or radians, roots, logs, powers and constants | Offline |
| ENGINEERING | Seven formula sheets, including circuits, electromagnetics and probability | Offline |
| AI | Type with KEYS or a keyboard and submit a question for a compact worked solution | Wi-Fi and a configured OpenAI API key |
| CAMERA | Take 1–3 pictures in order. Select GENERAL or ECE 361 and solve as one problem | Capture locally, submit over Wi-Fi |

The Pi runs the interface. OpenAI processes submitted questions and images in the cloud. The ESP32-S3 reads the keys. No API key is stored in this repository. Camera sessions survive mode switches and expire 15 minutes after the last successful capture or answer. CLEAR removes the session immediately.

## Evidence and remaining work

- [Electrical checks](pcb/checks/erc.txt) and [layout checks](pcb/checks/drc.txt) passed, including schematic parity.
- [Both firmware builds](pcb/checks/build.txt) compiled. [Software tests](docs/TESTS.md) cover the SDK with simulated responses, serial input, math and sessions.
- PCB dimensions are estimates from photos. The [physical checks](docs/VALIDATION.md) require a real shell and instruments. The battery system is experimental. Do not connect raw cells to the Pi.
- The prior prototype used a Pi 5 or Pi 3 A+ and a 6 × 6 USB development keypad. That history does not verify the new 50-key board, its battery life or the Zero 2 W assembly.

## Project record

[Current state](docs/PROJECT_STATE.md) · [Architecture](docs/ARCHITECTURE.md) · [Decisions](docs/DECISIONS.md) · [Milestones](docs/milestones.md) · [Build log](docs/project_log.md) · [References](docs/SOURCES.md)
