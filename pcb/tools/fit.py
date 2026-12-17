"""Draw a vector 1:1 fit sheet from the front-view mechanical coordinate tables."""
import csv
import json
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

root = Path(__file__).resolve().parents[1]
profile = json.loads((root/'mechanical/profile.json').read_text())
keys = list(csv.DictReader((root/'mechanical/keys.csv').read_text().splitlines()))
c = Canvas(str(root/'mechanical/fit-letter.pdf'), pagesize=letter, invariant=True)
c.setTitle("AI Engineering Calculator | Rev A donor fit")
c.scale(mm,mm)
ink, teal, warn = '#16273b','#017569','#a23616'


def label(x,y,t,size=10,col=ink,bold=False,center=False):
    c.setFillColor(col)
    c.setFont('Helvetica-Bold' if bold else 'Helvetica',size/mm)
    (c.drawCentredString if center else c.drawString)(x,y,t)


def bar(x,y,length,vertical=False):
    c.saveState()
    c.translate(x,y)
    if vertical:
        c.rotate(90)
    c.setLineWidth(.18)
    c.setStrokeColor(ink)
    c.line(0,0,length,0)
    for i in range(0,length+1,10):
        c.line(i,-1.5,i,1.5)
    label(length/2,2.4,f'{length} mm',8,ink,True,True)
    c.restoreState()


def draw(x,y,back=False):
    def u(a):
        return x+(72.5-a if back else a)
    def v(b):
        return y-b
    c.setStrokeColor(ink)
    c.setLineWidth(.17)
    path=c.beginPath()
    for i,(a,b) in enumerate(profile['outline']):
        (path.lineTo if i else path.moveTo)(u(a),v(b))
    path.close()
    c.drawPath(path)
    for a,b,d in profile['holes']:
        c.circle(u(a),v(b),d/2)
    if not back:
        for k in keys:
            a,b=u(float(k['x_mm'])),v(float(k['y_mm']))
            c.rect(a-2.7,b-2.45,5.4,4.9)
            c.line(a-1,b,a+1,b)
            c.line(a,b-1,a,b+1)
            label(a,b-3.9,k['legend'],4.4,teal,True,True)
    else:
        c.setStrokeColor(teal)
        for a,b,w,h,name in [(36.25,19.025,65,30,'Pi Zero 2 W   /   65 x 30'),
                             (27,54,19.6,20.8,'S3'),(44.6,48.5,15,12,'3.3 V'),
                             (10,52,14,15,'UART'),(61,57,10,26,'5 V'),
                             (61,103,9,6,'BAT')]:
            c.rect(u(a)-w/2,v(b)-h/2,w,h)
            label(u(a),v(b)-.9,name,7.2,teal,True,True)
        label(u(36.25),v(74),'Pi body only. Opening gap 0.225 mm',7.5,warn,True,True)
        label(u(36.25),v(80),'Check battery tray depth here',8,ink,False,True)
        label(u(36.25),v(86),'Converter location still open',8,warn,True,True)


label(16,260,'AI ENGINEERING CALCULATOR    /    HARDWARE     01',9,teal,True)
label(16,247,'TI-83 Plus fit check',24,ink,True)
label(16,237,'Rev A     /     US Letter     /     Print at actual size. Turn off Fit and Shrink.',11)
label(16,222,'01   MEMBRANE SIDE',10,teal,True)
label(125,222,'02   REAR CLEARANCES',10,teal,True)
draw(16,216)
draw(125,216,True)
bar(103,107,100,True)
bar(16,90,100)
label(125,89,'Dimensions in millimetres',9)
label(16,75,'FIT STUDY ONLY    /    No manufacturing release',12,warn,True)
for i,s in enumerate([
    'Check both 100 mm bars. Reject a scale error over 0.25 mm or any paper distortion.',
    'Cut the front outline and holes. Align with the empty shell and check all six side reliefs.',
    'Center every carbon pill over its cross. Verify the four arrows, ENTER and the center post.',
    'Mock up 1.2 mm board stock and all component heights, including solder, plugs and insulation.',
    'Check ribbon bends and button travel. Stop if the rear cover pushes on a cable, board or cell.',
    'The redrawn profile is photo-derived. Record corrections and repeat before fabrication.'
]):
    label(16,65-8*i,f'{i+1:02d}',9,teal,True)
    label(25,65-8*i,s,9.2)
c.showPage()
c.save()
