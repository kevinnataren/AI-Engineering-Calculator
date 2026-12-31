"""Cross-check actual KiCad 10 connectivity and mechanical tables against both firmware maps."""
import csv
import json
from pathlib import Path
import re
import sexpdata

if not __debug__:
    raise SystemExit("Run without Python optimization to enable assertions.")

root = Path(__file__).resolve().parents[1]
pcb = sexpdata.loads((root / 'Keystone.kicad_pcb').read_text())
layout = (root.parent / 'esp32_keypad/src/layout.h').read_text()
switches = list(csv.DictReader((root/'mechanical/keys.csv').read_text().splitlines()))


def fields(item, kind):
    return [x for x in item if isinstance(x, list) and str(x[0]) == kind]


def get(item, kind):
    return fields(item, kind)[0]


def groups(pattern):
    return re.findall(pattern, layout, flags=re.S)


def terminals(fp, number):
    return [p for p in fields(fp, 'pad') if p[1] == str(number)]


def check(ref, number, name):
    pads = terminals(parts[ref], number)
    assert pads and all(get(p, 'net')[1] == name for p in pads), (ref, number, name)


parts = {get(x, 'property')[2]: x for x in fields(pcb, 'footprint')}
assert len(parts) == 67
assert len(switches) == 50
assert len(fields(pcb,'via')) > 0
assert len(fields(pcb,'segment')) > 300
maps = [re.findall('"([A-Z0-9]+)"', s) for s in groups(r'keyMap\[\]\[\d\] = (.*?);')]
assert [len(m) for m in maps] == [50, 36]
assert set(maps[1]) <= set(maps[0])
for j, k in enumerate(switches):
    i, c = divmod(j, 5)
    ref = 'SW'+str(j+1)
    assert (ref, str(i), str(c), maps[0][j]) == tuple(k[t] for t in ('ref','row','col','event'))
    assert get(parts[ref], 'layer')[1] == 'F.Cu'
    assert fields(parts[ref], 'property')[1][2] == k['event']
    for pin, n in enumerate((f'ROW{i}', f'COL{c}'), 1):
        check(ref, pin, n)
        contacts = terminals(parts[ref], pin)
        assert len(contacts) == 4 and all(get(p,'layers')[1:] == ['F.Cu','F.Mask'] for p in contacts)
    x, y = get(parts[ref],'at')[1:3]
    assert abs(x-65-float(k['x_mm'])) < 1e-5 and abs(y-40-float(k['y_mm'])) < 1e-5
# Module pad numbers, independently taken from the S3-WROOM-1U pin table.
io = {4:4,5:5,6:6,7:7,8:12,9:17,10:18,11:19,12:20,13:21,14:22,15:8,16:9,17:10,18:11}
for prefix in ('row','col'):
    pins = list(map(int, groups(prefix+r'Pins\[\] = \{(.*?)\}')[0].split(',')))
    assert len(pins) == (10 if prefix == 'row' else 5)
    for i, gpio in enumerate(pins):
        check('U1', io[gpio], prefix.upper()+str(i))
for p, n in {1:'GND',2:'V33',3:'RESET',27:'BOOT',36:'U0RX',37:'U0TX',40:'GND',41:'GND'}.items():
    check('U1',p,n)
for ref, ns in {'J1':'BAT GND','J2':'BAT GND','J3':'V5 GND','J4':'V5 GND',
                'J5':'PI_RX GND','J6':'U0RX U0TX GND RESET BOOT',
                'R1':'V33 RESET','R2':'BOOT V33','R3':'U0TX PI_RX',
                'U2':'V5 GND V5 - V33','C1':'GND V5','C2':'V33 GND',
                'C3':'GND V33','C4':'GND V33','C5':'GND RESET','TP1':'V33'}.items():
    for i,n in enumerate(ns.split(),1):
        if n != '-':
            check(ref, i, n)
profile = json.loads((root/'mechanical/profile.json').read_text())
def local(a):
    return round(a[1]-65,4),round(a[2]-40,4)
def edges(p):
    return {tuple(sorted((tuple(round(i,4) for i in a),tuple(round(i,4) for i in b)))) for a,b in zip(p,p[1:]+p[:1])}
assert edges(profile['outline']) == {tuple(sorted((local(get(l,'start')),local(get(l,'end'))))) for l in fields(pcb,'gr_line')}
assert {tuple(c) for c in profile['holes']} == {(*local(get(c,'center')), round(2*(get(c,'end')[1]-get(c,'center')[1]),4)) for c in fields(pcb,'gr_circle')}
print('PASS: 50 contact pairs, legacy commands, GPIO, power, UART, outline and cutouts')

# Optional independent cross-check of pad numbers, dimensions and orientation.
from os import environ
lib = Path(environ.get('KICAD10_FOOTPRINT_DIR','/usr/share/kicad/footprints'))
for own, standard, count in [('S3','RF_Module.pretty/ESP32-S3-WROOM-1U',41),
                             ('SOT23_5','Package_TO_SOT_SMD.pretty/SOT-23-5',5)]:
    external = lib / (standard+'.kicad_mod')
    if not external.is_file():
        print(f'SKIP optional footprint comparison, missing {external}')
        continue

    def lands(filename):
        fp = sexpdata.loads(filename.read_text())
        dims = {}
        for pad in fields(fp,'pad'):
            if not pad[1] or str(pad[2]) != 'smd':
                continue
            x, y, *angle = get(pad,'at')[1:]
            size = get(pad,'size')[1:]
            if angle and angle[0] % 180 == 90:
                size.reverse()
            dims[pad[1]] = (x, y, *size)
        return dims
    actual = lands(root / 'KEY.pretty' / (own+'.kicad_mod'))
    reference = lands(external)
    assert len(actual) == count
    for number, dims in actual.items():
        assert reference.get(number) == dims, (own, number, dims, reference.get(number))
    print(f'PASS: {own} matches {count} KiCad copper land centers and extents')

# Verify the rear keep-out and drawing show the same Pi body. Coordinates
# on the local drawing are measured from (65,40). Cable volumes are unknown.
zone, = [z for z in fields(pcb,'zone') if fields(z,'keepout')]
xy = [local(t) for t in fields(get(get(zone,'polygon'),'pts'),'xy')]
x0,y0 = min(xy)
x1,y1 = max(xy)
assert set(xy) == {(x,y) for x in (x0,x1) for y in (y0,y1)}
assert any(local(get(r,'start'))==(x0,y0) and local(get(r,'end'))==(x1,y1)
           for r in fields(pcb,'gr_rect'))
assert (round(x1-x0,4),round(y1-y0,4)) == (65,30)
assert (x0,y0)==(3.75,4.025), 'Review fit sheet and Pi location'
from math import hypot
for cx,cy,d in profile['holes']:
    gap = hypot(max(x0-cx,0,cx-x1),max(y0-cy,0,cy-y1))-d/2
    assert gap > 0, ('Pi intersects opening',cx,cy,gap)
    if gap<1:
        print(f'REVIEW: Pi body to opening at ({cx},{cy}) = {gap:.3f} mm')
# Exact minimum distance to the axis-aligned boundary in the upper bay.
clearances = []
for (a,b),(c,d) in zip(profile['outline'],profile['outline'][1:]+profile['outline'][:1]):
    if min(b,d)>40:
        continue
    assert a==c or b==d
    clearances.append(hypot(max(x0-max(a,c),min(a,c)-x1,0),
                            max(y0-max(b,d),min(b,d)-y1,0)))
assert min(clearances)>0
print(f'REVIEW: Pi body to nearest edge = {min(clearances):.3f} mm. Physical fit pending.')
