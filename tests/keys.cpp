#include <cassert>
#include "../esp32_keypad/src/layout.h"
int main(){
    Debounce d;
    unsigned t = 0xfffffff0;
    for (unsigned i=0; i<ROWS*COLS; i++, t+=200) {
        assert(keyMap[i/COLS][i%COLS][0]);
        assert(d.update(i,t)==-1);
        assert(d.update(-1,t+3)==-1);
        assert(d.update(i,t+4)==-1);
        assert(d.update(i,t+33)==-1);
        assert(d.update(i,t+34)==int(i));
        assert(d.update(i,t+60)==-1);
        assert(d.update(-1,t+75)==-1);
        assert(d.update(-1,t+110)==-1);
    }
    assert(d.update(-2,100)==-1);
    assert(d.update(7,150)==-1);
    assert(d.update(7,200)==-1);
    assert(d.update(-1,220)==-1);
    assert(d.update(-1,260)==-1);
    assert(d.update(7,280)==-1);
    assert(d.update(7,310)==7);
}
