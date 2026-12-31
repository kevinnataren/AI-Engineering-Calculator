# Architecture · Rev A

```mermaid
flowchart TD
  keys["50 rubber contacts"] --> s3["ESP32-S3 scanner"]
  s3 -->|"3.3 V UART"| pi["Pi Zero 2 W · Tk event loop"]
  usb["Legacy USB keypad"] -.->|"alternate"| pi
  lcd["480 × 640 touchscreen"] -->|"USB OTG"| pi
  pi -->|"mini HDMI"| lcd
  camera["IMX708 camera"] -->|"CSI"| pi
  pi --> math["Local math and formula library"]
  pi --> work["Request worker"]
  notes["Optional ECE 361 text"] --> work
  work -->|"Wi-Fi"| api["OpenAI Responses API"]
  api --> queue["Completion queue"]
  queue --> pi
```

The ESP runs the key scanner without a wireless stack. The Pi holds credentials, camera data and application state. A reader thread feeds newline-delimited KEY events at 115200 8N1 to a queue. Tk dispatches them according to the visible mode and remains the single writer of UI state.

## Sessions and data

- CALC builds SymPy expressions from a small arithmetic grammar. ENGINEERING reads static text.
- The camera worker captures JPEG bytes from rpicam-still stdout. The active state contains at most three photos. SOLVE snapshots the order and method before starting a worker.
- GENERAL and typed questions use short plain-text sections. ECE 361 reads the repository course text only when selected. A missing or empty course file stops that solve.
- CLEAR invalidates the request generation. A worker returning to a different screen updates its own session, never an old widget. A successful capture or response resets a monotonic 900-second timer. Tick checks active and background sessions every 150 ms. Typed question drafts stay until cleared or exit.
- The API client is created only on submission. A network failure leaves local modes usable. See [data handling and setup](software.md).

## Physical boundary

The PCB carries switch contacts, logic, key output, service pads and two separate positive rails. The Pi, display, CSI cable, external 5 V conversion and battery harness are outside its electrical design. See [wiring](hardware.md) for the pad map and [release gates](VALIDATION.md) for unresolved risks.
