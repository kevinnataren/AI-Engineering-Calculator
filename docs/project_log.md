# Project Log

## October 13, 2026

### Project Setup
- Set up Raspberry Pi 5 with Raspberry Pi OS
- Created the AI Engineering Calculator project
- Created the main Python application using Tkinter
- Created a Python virtual environment

### Scientific Calculator
- Built CALC mode using Python and SymPy
- Added arithmetic operations
- Added powers and square roots
- Added trigonometric functions
- Added logarithmic functions
- Added DEG and RAD modes

### Engineering Reference Mode
- Added offline engineering formula categories
- Circuits
- Electronics
- Signals
- Electromagnetics
- RF and antennas
- Probability
- Engineering constants

### AI Mode
- Integrated the OpenAI API
- Added engineering problem solving
- Added structured step-by-step output
- Added background threading to keep the interface responsive

### Camera Mode
- Verified Raspberry Pi camera operation
- Added image capture using rpicam-still
- Added AI image analysis
- Successfully scanned and solved an Ohm's law problem from a camera image

### Current Status
CALC: Complete
ENGINEERING: Complete
AI: Complete
CAMERA: Complete

### Next Stage
Integrate the ESP32 and physical calculator keypad.

## 2026-12-15 · Rev A

Branched from the knowledge base at 8b193ff. Reviewed the donor and Zero 2 W photos, prior software, membrane layout and [technical references](SOURCES.md). Created a new two-layer KiCad design with local libraries, 50 interleaved contacts, rear ESP32-S3 module, separate battery and 5 V paths, UART, service pads and printable alignment sheet. Moved conversion off-board and kept CSI direct. Recorded all provisional geometry in pcb/mechanical.

Preserved the 6 × 6 USB firmware profile and added the 10 × 5 serial build. Reworked Pi installation, AI configuration, camera/AI worker lifecycle, 15-minute expiry, keyboard and keypad navigation. Tested with a virtual serial cable and simulated API. [Checks and reproduction](TESTS.md) passed on the host. No photos or API keys were sent. Physical fit, protected battery feasibility and live testing remain open in [VALIDATION](VALIDATION.md). No manufacturing files released.

## 2026-12-15 · Remote fit review

Compared 50 contacts to two installed-membrane views and a separate reference layout. Found a 0.25 mm projected overlap between the original computer placement and center hole. Moved the placement guide and rear keep-out up 0.475 mm, regenerated the PDF, added geometry checks and repeated ERC and DRC. The nominal 0.225 mm gap remains unverified. See [measurements and limitations](FIT_REVIEW.md). Release remains on hold.
