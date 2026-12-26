"""Regenerate the tabletop call button. Python 3.12, CadQuery 2.8. Dimensions in mm."""
from pathlib import Path
from itertools import combinations
import argparse, json
import cadquery as cq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ap = argparse.ArgumentParser()
ap.add_argument('--od', type=float, default=86, help='measured PCB outside diameter')
ap.add_argument('--id', type=float, default=72, help='measured PCB inside diameter')
ap.add_argument('--pcb', type=float, default=1.6)
ap.add_argument('--travel', type=float, default=3.4, help='mechanical stop after click')
ap.add_argument('--play', type=float, default=.35, help='radial guide clearance')
ap.add_argument('--height', type=float, default=24.3, help='actual assembled height of Unit Key')
ap.add_argument('--edge', type=float, default=12, help='switch axis to short edge')
ap.add_argument('--out', default='圆形版')
a = ap.parse_args()
dest = ROOT/'hardware'/a.out
stls = dest/'试印件'
stls.mkdir(parents=True, exist_ok=True)
assert 50 <= a.id < a.od <= 90 and a.od-a.id >= 10
assert 2.5 <= a.travel <= 4 and .2 <= a.play <= .48
# Outer shell stays fixed. The three upper pieces track the LED pitch circle.
R = max(49, a.od/2+6)
ledR = (a.od+a.id)/4
keyR = ledR-.5
top = 34
rest = top-3
tray = rest-a.height
seat = 18
assert 4.4 <= tray <= 8.2
parts = {}
paper,green,lime,frame = 'fff3dc','235448','99ffda','c9d5ca'
def cyl(r,lo,hi,x=0,y=0):
    return cq.Workplane('XY',origin=(x,y,lo)).circle(r).extrude(hi-lo)
def tube(ri,ro,lo,hi):
    return cq.Workplane('XY',origin=(0,0,lo)).circle(ro).circle(ri).extrude(hi-lo)
def box(x,y,w,d,lo,hi):
    return cq.Workplane('XY',origin=(x,y,lo)).box(w,d,hi-lo,centered=(True,True,False))
def put(name,obj,tint,lift,printable=False,moves=False):
    shape=obj.val() if isinstance(obj,cq.Workplane) else obj
    assert shape.isValid() and shape.Volume()>0, name
    if printable:
        assert len(shape.Solids())==1, name
    parts[name]=(shape,tint,lift,printable,moves)
def cable_notch():
    return box(0,R-1,8,13,2.8,10.5).edges('|Y and >Z').fillet(1.6)

# Bed plate and ledge. Four posts carry the fixed deck and the mechanical stop.
base=cyl(R,0,3).edges('<Z').fillet(1.4)
base=base.union(tube(R-4.3,R-2.75,3,4.6)).cut(cable_notch())
for sx in [-1,1]:
    for sy in [-1,1]:
        base=base.union(cyl(3,3,seat-2,sx*24,sy*23))
base=base.union(box(0,20-a.edge,24,40,3,tray-.25))
put('01_Base',base,green,0,True)
shell=cyl(R,3,32.3).edges('>Z').fillet(6.4)
inside=cyl(R-2.3,2.8,30.9).edges('>Z').fillet(2.8)
shell=shell.cut(inside).cut(cyl(keyR+2.75,30.7,35)).cut(cable_notch())
put('02_Housing',shell,paper,75,True)
diff=tube(keyR+.55,keyR+4.5,29.7,30.9).union(tube(keyR+.55,keyR+2.5,30.9,32.3))
put('03_Diffuser',diff,lime,62,True)

# Captive orientation rib slides through a single open slot. No cables on moving parts.
deck=tube(15.5,R-3.5,seat-2,seat)
deck=deck.cut(box(ledR,0,(a.od-a.id)/2+1.6,14,seat-2.5,seat+.3))
guide=tube(20+a.play,22.3,seat,27).cut(box(21.2,0,4,3.2,seat-.1,27.5))
deck=deck.union(guide)
put('04_LED_deck',deck,frame,31,True)
cap=cyl(keyR,28.2,top).edges('>Z').fillet(3.1)
cap=cap.cut(cyl(keyR-1.45,28,32.4).edges('>Z').fillet(1.7))
cap=cap.union(tube(18.65,20,seat+a.travel,32.4))
cap=cap.union(box(20.8,0,2.2,2.4,seat+a.travel,32.4))
cap=cap.union(cyl(5.3,rest+.2,32.4))
put('05_Palm_cap',cap,paper,94,True,True)

# The PCB and all electronics are envelopes, not vendor solids.
put('PCB_WS2812',tube(a.id/2,a.od/2,seat,seat+a.pcb),'242e32',47)
leds=[]
for n in range(24):
    angle=n*15
    leds.append(box(ledR,0,5,5,seat+a.pcb,seat+a.pcb+1.8)
                .rotate((0,0,0),(0,0,1),angle).val())
put('LED_24',cq.Compound.makeCompound(leds),'e1f9de',47)
put('Unit_Key',box(0,20-a.edge,24,40,tray,tray+8).edges('|Z').fillet(1.8),'eeeae2',15)
put('Switch',box(0,0,14,14,tray+8,rest-11).edges('|Z').fillet(.6),'49657c',15)
put('Keycap',box(0,0,18,18,rest-6.6,rest).edges('|Z').fillet(1.5),'c64d40',15,False,True)
put('Key_tape',cyl(5,rest,rest+.2),'e1ded3',15,False,True)
put('Atom_Lite',box(-27,0,24,24,4.3,13.8).edges('|Z').fillet(2.1),'788b9f',15)
put('SOP_adapter',box(25,0,18,20,5,6.6),'337d68',15)
put('AHCT125',box(25,0,3.9,8.65,6.6,8.35),'343945',15)
put('C1000',cyl(4,3.5,15.5,16.8,-19),'485363',15)

# Two quick prints use only the critical contact areas, plus a light transmission strip.
coupons=dest/'先试小样'
coupons.mkdir(exist_ok=True)
socket=guide.union(tube(15.5,22.3,seat-1.2,seat))
plunger=tube(18.65,20,seat+a.travel,32.4).union(box(20.8,0,2.2,2.4,seat+a.travel,32.4))
plunger=plunger.union(tube(16,23.5,32.4,34))
pair=cq.Compound.makeCompound([socket.translate((-25,0,1.2-seat)).val(),
    plunger.rotate((0,0,0),(1,0,0),180).translate((25,0,34)).val()])
assert len(pair.Solids())==2 and pair.isValid()
cq.exporters.export(pair,str(coupons/'A_Slider.stl'),tolerance=.025,angularTolerance=.08)
strip=box(0,0,15,16,0,.8).union(box(15,0,15,16,0,1.2)).union(box(30,0,15,16,0,1.6))
strip=strip.union(box(45,0,15,16,0,2.6)).cut(cyl(1.8,-.1,1,-4,4.5))
assert strip.val().isValid()
cq.exporters.export(strip.val(),str(coupons/'B_Diffusion.stl'),tolerance=.02,angularTolerance=.1)

def clash(x,y):
    b,c=x.BoundingBox(),y.BoundingBox()
    for axis in 'xyz':
        if min(getattr(z,axis+'max') for z in (b,c))-max(getattr(z,axis+'min') for z in (b,c))<1e-5:
            return 0.
    return x.intersect(y).Volume()

log=['单位 mm，检查刚性零件的轴向行程。未建模导线、插头、焊点、轴芯和黏合层压缩。']
for travel in [0,a.travel/2,a.travel]:
    test={k:p[0].translate((0,0,-travel if p[4] else 0)) for k,p in parts.items()}
    for u,v in combinations(test,2):
        if 0<travel<a.travel and parts[u][4]==parts[v][4]:
            continue
        inter=clash(test[u],test[v])
        if inter>.001:
            raise ValueError((u,v,travel,inter))
    log.append(f'行程 {travel:g}，无正体积干涉（阈值 0.001 mm³）。')

asm=cq.Assembly(name='Coconut_Isle')
scene=[]
for key,(shape,tint,offset,prt,moving) in parts.items():
    rgb=[int(tint[i:i+2],16)/255 for i in (0,2,4)]
    asm.add(shape,name=key,color=cq.Color(*rgb))
    if prt:
        cq.exporters.export(shape,str(stls/(key+'.stl')),tolerance=.035,angularTolerance=.10)
        log.append(f'{key}，体积 {shape.Volume()/1000:.2f} cm³')
    pts,tri=shape.tessellate(.055,.11)
    scene.append(dict(id=key,c='#'+tint,lift=offset,move=moving,
        v=[round(t,4) for p in pts for t in p.toTuple()],f=[k for face in tri for k in face]))
path=dest/'Coconut_Isle.step'
asm.export(str(path))
reimport=cq.importers.importStep(str(path)).val()
assert reimport.isValid()
count=sum(len(p[0].Solids()) for p in parts.values())
assert len(reimport.Solids())==count
log.append(f'STEP 回读通过，{len(parts)} 组，{count} 个实体。')
log.append(f'PCB 假设 Ø{a.od:g} / Ø{a.id:g}，壳 Ø{2*R:g}，帽 Ø{2*keyR:g}，按帽顶高 {top}。')
(dest/'几何检查.txt').write_text('\n'.join(log)+'\n',encoding='utf-8-sig')
print('STEP OK',count, 'parts. Cap volume (cc)',round(cap.val().Volume()/1000,2))
data={'parts':scene,'stroke':a.travel,'D':R*2,'cap':keyR*2,'od':a.od,'id':a.id,'z':top,'r':R}
(HERE/'model.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf-8')
if (HERE/'viewer.py').exists():
    from viewer import publish
    publish(dest)
