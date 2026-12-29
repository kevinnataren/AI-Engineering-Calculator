# Rev A design references

Reviewed 2026-12-15. Manufacturer data defines interfaces and limits. It cannot supply tolerances for this particular donor, measured peak load or battery runtime.

| Source | Design use |
|---|---|
| [Pi Zero 2 W](https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/) | 65 × 30 mm body, mini HDMI, USB OTG and CSI |
| [Raspberry Pi configuration](https://www.raspberrypi.com/documentation/computers/configuration.html) | Serial console, GPIO UART and enable_uart |
| [Camera setup](https://www.raspberrypi.com/quickstart/raspberry-pi-camera-module-3/) and [rpicam tools](https://www.raspberrypi.com/documentation/accessories/camera-software.html) | Camera ribbon and still capture |
| [Waveshare 2.8 inch H](https://www.waveshare.com/product/2.8inch-hdmi-lcd-h.htm) | Portrait panel, USB touch and controller |
| [Espressif module data sheet](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) | WROOM-1U package, pins, electrical limits and land pattern |
| [S3 design checklist](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html) and [boot mode](https://docs.espressif.com/projects/esptool/en/latest/esp32s3/advanced-topics/boot-mode-selection.html) | Reset circuit, serial service and strapping |
| [Diodes AP2112](https://www.diodes.com/datasheet/download/AP2112.pdf) | Local 3.3 V regulation and decoupling |
| [Pololu 4082](https://www.pololu.com/product/4082/specs) | Candidate converter dimensions and current limitations |
| [TI83x reference](https://github.com/pjschinske/TI83x/tree/e89f5e85525acb240515620dcb40610be65b7293) | Pitch plausibility only. Original geometry estimated from the owner's photos |
| [JLCPCB process capabilities](https://jlcpcb.com/capabilities/Capabilities) | Initial track, clearance and drill targets. Reconfirm actual stackup and finish before ordering |
| [GPT-6 Astra](https://developers.openai.com/api/docs/models/gpt-6-astra) and [image inputs](https://developers.openai.com/api/docs/guides/images-vision) | Project default model, image and text support via Responses |
| [API data controls](https://developers.openai.com/api/docs/guides/your-data) | Scope of response storage settings |

The repository stores editable designs and measurement tables. Private reference photos, credentials, personal screenshots and captured questions are excluded from this change.

For power context, the [Raspberry Pi Zero 2 W page](https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/) points to the [official Micro USB supply](https://www.raspberrypi.com/products/micro-usb-power-supply/), rated 5.1 V / 2.5 A. This is a supply rating, not a measurement of this calculator's load or approval of the 4 AAA experiment. Assembly current, rail stability and protection still require validation.

Waveshare's [2.8inch HDMI LCD (H) drawing](https://www.waveshare.com/product/2.8inch-hdmi-lcd-h.htm) labels a 66.50 x 56.00 mm overall front-view envelope. These are manufacturer drawing dimensions, not measurements of this module or the TI donor. The drawing alone does not establish tolerances, installed depth, plugged-cable clearance or shell fit; verify the actual module and assembly before fabrication.
