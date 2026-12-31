#pragma once
#include <stdint.h>

// The PCB row/column index is independent of printed key position.
#ifdef REV_A
constexpr uint8_t rowPins[] = {4,5,6,7,15,16,17,18,8,9};
constexpr uint8_t colPins[] = {10,11,12,13,14};
constexpr const char* keyMap[][5] = {
    {"CALC","AI","CAMERA","ENG","HOME"},
    {"SHIFT","ANGLE","BACK","LEFT","RIGHT"},
    {"ALPHA","X","STATS","UP","DOWN"},
    {"SQRT","APPS","PHOTO","PI","CLEAR"},
    {"INV","SIN","COS","TAN","POW"},
    {"SQUARE","COMMA","LPAREN","RPAREN","DIV"},
    {"LOG","7","8","9","MUL"},
    {"LN","4","5","6","SUB"},
    {"E","1","2","3","ADD"},
    {"HOME","0","DOT","NEG","ENTER"}
};
#else
constexpr uint8_t rowPins[] = {4,5,6,7,8,9};
constexpr uint8_t colPins[] = {10,11,12,13,14,15};
constexpr const char* keyMap[][6] = {
    {"7","8","9","DIV","CLEAR","BACK"},
    {"4","5","6","MUL","LPAREN","RPAREN"},
    {"1","2","3","SUB","SQRT","POW"},
    {"0","DOT","ADD","ENTER","SIN","COS"},
    {"TAN","LOG","LN","ANGLE","PI","E"},
    {"HOME","AI","CAMERA","ENG","UP","DOWN"}
};
#endif
constexpr unsigned ROWS = sizeof(rowPins)/sizeof(rowPins[0]);
constexpr unsigned COLS = sizeof(colPins)/sizeof(colPins[0]);
static_assert(sizeof(keyMap)/sizeof(keyMap[0]) == ROWS, "row count");
static_assert(sizeof(keyMap[0])/sizeof(keyMap[0][0]) == COLS, "column count");

// No diodes on the donor membrane. Require a stable release between presses.
// Reject chords and their possible ghost intersections until all keys lift.
struct Debounce {
    int candidate = -1;
    bool armed = true;
    uint32_t since = 0;
    int update(int sample, uint32_t now) {
        if (sample == -2) armed = false;
        if (sample != candidate) {
            candidate = sample;
            since = now;
        }
        if (uint32_t(now - since) < 30) return -1;
        if (candidate == -1) armed = true;
        if (candidate < 0 || !armed) return -1;
        armed = false;
        return candidate;
    }
};
