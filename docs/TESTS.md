# Reproducing the checks

## 2026-12-15 · Rev A

| Check | Recorded result | Scope |
|---|---|---|
| ./test.sh | 13 Python tests and both C++ profiles passed | Python 3.12, PySerial 3.5, OpenAI 3.69.1. Real Tcl variables, fake Tk widgets. Linux pseudo-terminal. No network. |
| PlatformIO Core 6.2.0 | [2 successful builds](../pcb/checks/build.txt) | espressif32 7.1.3 and Arduino. No flash operation |
| KiCad 10.0.8 | [ERC](../pcb/checks/erc.txt) and [DRC](../pcb/checks/drc.txt) clean | Includes schematic parity and 0 unconnected pads. Reports list ignored rules |
| Board audit | 50 switches, 15 GPIO assignments, supply, serial, geometry and cutouts passed | Also compared 41 module and 5 regulator SMD pad centers and extents against installed KiCad libraries. No comparison of paste, via patterns or 3D models |
| Fabrication gating | Stopped before export | Physical review and signature missing as expected |

The API test invokes the real Python SDK with a local mock HTTP transport, placeholder bytes and a synthetic reply. It verifies ordered inputs, course isolation, model selection and response parsing. It cannot establish credentials, service availability, OCR or answer correctness. The serial integration test sends 7 + 8 and verifies 15. The navigation tests exercise switching screens mid-solve, returning to the saved result and clearing a pending result. GUI layout and real peripherals remain [device tests](software.md).

## Commands

In an activated development environment with Tk, g++, Python and KiCad CLI available, run from the repository root. Keep these development tools separate from the installed handheld app.

```bash
python3 -m pip install -r requirements.txt sympy platformio==6.2.0 sexpdata==1.0.2 reportlab
./test.sh
python3 -m platformio run -d esp32_keypad -e esp32-s3 -e rev-a
./pcb/verify.sh
```

On systems with a nonstandard KiCad library path, set KICAD10_FOOTPRINT_DIR to the folder containing RF_Module.pretty. Missing global footprints cause an explicit SKIP for the optional comparison. The local project libraries remain sufficient for editing the design.

Regenerate the paper sheet after table edits with `python3 pcb/tools/fit.py`. Inspect the output and update the milestone record only when measurements exist. See [physical sign-off](VALIDATION.md).
