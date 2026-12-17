#include <Arduino.h>
#include "layout.h"

Debounce keys;

void setup() {
#ifdef REV_A
#if ARDUINO_USB_CDC_ON_BOOT
#error "Rev A requires UART0 on 43 and 44"
#endif
    Serial.begin(115200, SERIAL_8N1, 44, 43);
#else
    Serial.begin(115200);
#endif
    for (auto r : rowPins) pinMode(r, INPUT);
    for (auto c : colPins) pinMode(c, INPUT_PULLUP);
}

int scan() {
    int hit = -1;
    for (unsigned r = 0; r < ROWS; ++r) {
        // All inactive rows float. Two pressed keys cannot short high to low.
        pinMode(rowPins[r], OUTPUT_OPEN_DRAIN);
        digitalWrite(rowPins[r], LOW);
        delayMicroseconds(60);
        for (unsigned c = 0; c < COLS; ++c) {
            if (digitalRead(colPins[c]) == LOW)
                hit = (hit == -1) ? int(r * COLS + c) : -2;
        }
        pinMode(rowPins[r], INPUT);
    }
    return hit;
}

void loop() {
    int k = keys.update(scan(), millis());
    if (k >= 0) {
        Serial.printf("KEY:%s\n", keyMap[k / COLS][k % COLS]);
    }
    delay(2);
}
