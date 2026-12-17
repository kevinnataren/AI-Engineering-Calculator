# Raspberry Pi installation

The original project folder and key can stay in place. Test this branch in a separate checkout on Raspberry Pi OS Desktop with Python 3.11 or newer. Start on a known-good supply. The existing USB keypad, mouse or touchscreen can be used before building the PCB.

## Install and launch

Run as the desktop user in a terminal. The first install needs internet and sudo access to install system packages. Use a 64-bit OS on Zero 2 W where supported by the installed packages.

```bash
git clone --branch rev-a-zero2w https://github.com/kevinnataren/AI-Engineering-Calculator.git ~/AI_Calculator_revA
cd ~/AI_Calculator_revA
./setup_pi.sh
./start_calculator.sh
```

CALC and ENGINEERING work without API credentials. Press Ctrl+Q or EXIT TO DESKTOP to close. Esc leaves fullscreen and F11 toggles it. Keep the Waveshare desktop at 480 × 640 portrait. Test the touch corners and screen keyboard on the actual LCD.

## Enable online modes

The program respects an existing exported OPENAI_API_KEY, including the original interactive shell setup. For a new installation, run the hidden prompt locally. Never paste your key into a chat, repository or issue.

```bash
cd ~/AI_Calculator_revA
./configure_ai.py
venv/bin/python check_pi.py
./start_calculator.sh
```

The local credential file is ~/.config/ai-calculator/OPENAI_API_KEY with mode 0600. Environment variables take precedence over files of the same name. A stale exported key can override the new file. The preflight reports presence only. It does not send a request. Missing peripherals produce CHECK messages without blocking offline mode.

The default model is gpt-6-astra. To select another available Responses model with image input, set OPENAI_MODEL in the launch environment or write the model ID on a single line in ~/.config/ai-calculator/OPENAI_MODEL. No model runs locally. The Pi submits questions or photos to OpenAI over the network on ASK AI or SOLVE ALL. API charges apply. Do not submit sensitive material. ECE 361 includes the course file on each solve. GENERAL omits it. Check calculations and assumptions against the original problem.

The camera holds up to three JPEGs in process memory. New captures never create camera_capture files. Older files on disk from prior versions are untouched. A successful capture or answer resets the 15-minute camera timer. Switching modes preserves the session. Adding a photo or changing method invalidates the old answer. CLEAR discards local state and ignores late replies. A request already sent may still complete and incur cost. The API request specifies store=False. That flag alone does not guarantee zero provider retention.

## Keypad selection

The USB development board uses automatic retries on /dev/ttyACM0 and /dev/ttyUSB0. For the **new board only**, configure the Pi with sudo raspi-config → Interface Options → Serial Port. Disable serial console login and enable serial port hardware. Check that enable_uart=1 is active in the OS boot configuration, then reboot. Ensure the desktop user has serial permissions. Select the onboard UART persistently with

```bash
mkdir -p ~/.config/ai-calculator
printf '%s\n' /dev/serial0 > ~/.config/ai-calculator/KEYPAD_PORT
```

To use the USB prototype again, remove only the KEYPAD_PORT setting or set it to the actual USB path. Restart after changing ports. Close PlatformIO serial monitors before launching. See [wiring](hardware.md).

| TI legend | Action |
|---|---|
| Y=, WINDOW, ZOOM, TRACE, GRAPH | CALC, AI, CAMERA, ENGINEERING, HOME |
| ON, DEL | Home while powered, context-sensitive back or calculator delete |
| MODE, VARS, MATH, STO | DEG/RAD, pi, square root, e |
| 2nd then x² or ^ | Square root or pi. Release each key before the next. |
| ALPHA in AI | Show or hide touch keyboard. Use ⌫ to delete text. |
| PRGM in CAMERA | Capture a page |
| Left / Right in CAMERA | Select GENERAL / ECE 361 |
| ENTER | Calculate, ask AI or solve the current photo set |
| CLEAR | Clear the current calculator, AI or camera session |
| Up / Down | Scroll the displayed solution or formula |
| 1–7 in ENGINEERING | Open the numbered formula sheet |

## Desktop login

After a successful manual launch, run ./desktop_start.py once from this checkout on labwc. It backs up the existing user autostart file, updates the original standard calculator command if present and refuses ambiguous duplicates. Check for a second launcher if you previously used a different session manager. The script does not enable OS autologin. To revert, restore the indicated backup or remove this launcher line from ~/.config/labwc/autostart. The code can run from any folder and uses the course file beside handheld.py.

## Device acceptance

1. With no network, verify 7 + 8 = 15 and sin(30) = 0.5 in DEG. Open and scroll each of the seven formula sheets.
2. With the camera connected run rpicam-still --list-cameras. Expect an IMX708. Take three pages, verify the count limit and switch screens. Capture needs no AI request.
3. For a live paid test, type “Find the reactance magnitude of 10 µF at 1 kHz” and expect about 15.92 Ω. Try the same question split across two photographs.
4. In ECE 361, use a practice coaxial capacitor question. Verify the cylindrical Laplace derivation and boundary conditions. Switch to CALC while waiting and verify the result on return. Clear it, then check a second session expires at 15 minutes.
5. Verify USB reconnect or the UART receiver, login startup, power stability and shutdown. Log observed results in [VALIDATION](VALIDATION.md).
