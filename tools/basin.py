"""The inner harbour, drained. The game pours the sea in live, at any height. usage: python3 basin.py <mode>"""
from lib import *
CAM=(0,-24,9.6); TGT=(0,2.6,.62); VFOV=23.6; RES=(2430,1080); SUN=(.58,.50,-.66); random.seed(21)
FZ=lambda x,y:-2.60-.055*(2.8-y)
def wallm(nt,p):          # quay stone: pale at the top, a green band where the tide reaches, dark and barnacled below
    g=N(nt,'ShaderNodeNewGeometry'); sp=N(nt,'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'],sp.inputs[0])
    n=noise(nt,1.5); base=ramp(nt,n,[(.3,'#a3947a'),(.52,'#c4b496'),(.72,'#dccfb2')]); isl=ramp(nt,g.outputs['Random Per Island'],[(0,'#b3a792'),(.4,'#ddd3c0'),(1,'#f2ead9')]); base=mixc(nt,.8,base,isl,'MULTIPLY')
    m=N(nt,'ShaderNodeMath',operation='MULTIPLY_ADD'); nt.links.new(noise(nt,2.6,5),m.inputs[0]); m.inputs[1].default_value=.7; nt.links.new(sp.outputs[2],m.inputs[2])
    r=N(nt,'ShaderNodeMapRange'); r.inputs[1].default_value=-2.4; r.inputs[2].default_value=.35; nt.links.new(m.outputs[0],r.inputs[0])
    wet=ramp(nt,r.outputs[0],[(0,'#4c4a3a'),(.35,'#5a5d42'),(.62,'#717c4e'),(.80,'#949a6a'),(.90,'#ffffff')]); k=ramp(nt,r.outputs[0],[(.76,'#ffffff'),(.92,'#000000')])
    col=mixc(nt,k,base,mixc(nt,.55,wet,mixc(nt,1.0,wet,base,'MULTIPLY'))); nt.links.new(grime(nt,col),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.62; bump(nt,p,noise(nt,12,8,.65),.4,.03)
M['wallq']=mat('wallq',wallm)
def sandm(nt,p):
    g=N(nt,'ShaderNodeNewGeometry'); col=ramp(nt,noise(nt,.55,5),[(.34,'#85755c'),(.5,'#ab9775'),(.68,'#cbb792')]); nt.links.new(grime(nt,col,'#5a4c36',.5,.6),p.inputs['Base Color'])
    r=ramp(nt,noise(nt,.42,3),[(.40,'#1c1c1c'),(.58,'#b8b8b8')]); nt.links.new(r,p.inputs['Roughness'])
    w=N(nt,'ShaderNodeTexWave'); w.inputs['Scale'].default_value=1.15; w.inputs['Distortion'].default_value=11; w.inputs['Detail'].default_value=2; w.inputs['Detail Scale'].default_value=.8; w.bands_direction='Y'; nt.links.new(g.outputs['Position'],w.inputs['Vector']); bump(nt,p,w.outputs[1],.34,.06)
M['sand']=mat('sand',sandm); M['quay']=stone('quay','#8f8676','#aca28d','#c4b99f',.7,True); M['rock']=stone('rock','#4d5046','#6d6d5b','#8a846c',.6,scale=1.3,bs=.9); M['weed']=islandmat('weed',['#3d5a2c','#56752f','#74883a','#2f4a2e'],.35); M['deck']=islandmat('deck',['#8a6340','#775233','#9c744b','#6a4a2f'],.6); M['oldw']=islandmat('oldw',['#4a3b2e','#5a4837','#3d322a','#665441'],.7)
M['pool']=plain('pool','#2a5a58',.03,0,.2); M['lime']=stone('lime','#d9ccb2','#ece2cc','#f6efdf',.9,scale=1.0,bs=.25); M['limeb']=stone('limeb','#a9bcc0','#bfd0d1','#d3e0de',.9,scale=1.0,bs=.25); M['limec']=stone('limec','#dba27c','#e8b790','#f0c9a4',.9,scale=1.0,bs=.25); M['tile']=islandmat('tile',['#c65a35','#b84d2c','#d66d42','#a94428'],.7)
for k,v in dict(coral='#d9583e',cream='#efe6d3',yellow='#dd9f2e',teal='#2b8a8a',rope='#c9b184',navy='#24506b',star='#e0703a').items(): M[k]=plain(k,v,.6,0,.25)
M['pane']=plain('pane','#56737c',.1,0,.3); M['lampg']=plain('lampg','#d9e2d2',.15,0,.1); M['ink']=plain('ink','#15191b',.8)
# ---------- the basin floor ----------
n=90; bm=bmesh.new(); vs=[[None]*(n+1) for _ in range(n+1)]
for i in range(n+1):
    for j in range(n+1):
        x=-60+120*i/n if 0 else -26+52*i/n; y=-16+19.4*j/n; z=FZ(x,y)+.035*math.sin(x*1.1+y*.6)*math.sin(y*1.7)+(-.25*max(0,-3-y)**1.0*.35)
        vs[i][j]=bm.verts.new((x,y,z))
[bm.faces.new((vs[i][j],vs[i+1][j],vs[i+1][j+1],vs[i][j+1])) for i in range(n) for j in range(n)]; obj('sand',bm,'sand',True)
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=1,matrix=Matrix.Translation((0,900,-6))@Matrix.Diagonal((3000,2000,1,1))); obj('seabed',bm,'pool')
# ---------- the quay ----------
bm=bmesh.new(); X0,X1=-16.5,16.5; hz=.44
for r in range(8):
    x=X0+(r%2)*.5
    while x<X1: w=random.uniform(.8,1.5); addbox(bm,x+.012,min(x+w,X1)-.012,3.0+random.uniform(-.025,.02),3.5,-.32-hz*(r+1)+.01,-.32-hz*r); x+=w
obj('face',bm,'wallq',bev=.035); bm=bmesh.new(); x=X0
while x<X1: w=random.uniform(1.0,1.7); addbox(bm,x+.01,min(x+w,X1)-.01,2.90,3.62,-.31,0+random.uniform(-.004,.006)); x+=w
obj('cope',bm,'quay',bev=.04); bm=bmesh.new(); y=3.63
while y<8.6:
    x=X0
    while x<X1: w=random.uniform(.8,1.4); addbox(bm,x+.008,min(x+w,X1)-.008,y+.008,y+.72,-.3,random.uniform(-.010,.008),tilt=random.uniform(-.004,.004)); x+=w
    y+=.73
obj('paving',bm,'quay',bev=.025); bm=bmesh.new(); addbox(bm,X0,X1,3.3,8.7,-4,-.2); obj('core',bm,'rock')
# steps down: a landing, then thirteen steps to the sand
bm=bmesh.new(); addbox(bm,-10.35,-9.2,1.75,2.98,-3.2,0)
for i in range(13): addbox(bm,-9.2+i*.31,-9.2+(i+1)*.31+.02,1.78,2.98,-3.3,-.2*(i+1))
obj('steps',bm,'wallq',bev=.03); bm=bmesh.new()
for i in range(0,14,3): x=-9.2+i*.31; z=-.2*i; rod(bm,(x,2.93,z),(x,2.93,z+.80),.022,8)
rod(bm,(-9.2,2.93,.80),(-5.4,2.93,-1.72),.03,8); obj('rail',bm,'dark',True)
# three iron rings in the wall, with rust under them; the middle one is under the lamp
RX=(-3.2,.3,3.8); bm=bmesh.new(); bk=bmesh.new()
for x in RX: torus(bm,.24,.035,Matrix.Translation((x,2.90,-1.02))@Matrix.Rotation(math.pi/2-.16,4,'X'),36,10); addbox(bk,x-.12,x+.12,2.90,3.0,-.92,-.66); ball(bk,.055,Vector((x,2.89,-.79)),12)
obj('rings',bm,'dark',True); obj('ringb',bk,'dark',bev=.02)
# low mounds of sand and weed under the rings, where things collect
def mound(x,y,r,h,m='sand'):
    b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=4,radius=1)
    for v in b.verts: v.co=Vector((x+v.co.x*r*(1+.12*math.sin(v.co.y*4+x)),y+v.co.y*r*.75,FZ(x,y)-.02+max(-.1,v.co.z)*h*(1+.2*math.sin(v.co.x*5+x))))
    obj('mound',b,m,True)
lf=bmesh.new()
def weed(x,y,z,n,s=1,up=.4):
    for _ in range(n): a=random.uniform(0,6.28); leaf(lf,Vector((x+.10*math.cos(a)*s,y+.08*math.sin(a)*s,z)),Vector((math.cos(a),math.sin(a)*.8,random.uniform(.05,up))),Vector((0,0,1))+rv(.2),random.uniform(.18,.42)*s,random.uniform(.03,.06)*s)
for x in RX: mound(x,2.15,.62,.24); [weed(x+random.uniform(-.55,.55),2.2+random.uniform(-.35,.4),FZ(x,2)+.12,7) for _ in range(5)]
for _ in range(120): x=random.uniform(-15,15); weed(x,2.93,random.choice([-.95,-1.4,-1.85,-2.3])+random.uniform(-.1,.1),4,.7,-.6)
for _ in range(46): x,y=random.uniform(-15,15),random.uniform(-6.5,1.6); weed(x,y,FZ(x,y)+.02,8,random.uniform(.6,1.1),.25)
# rocks and pools
def rock(x,y,r,s,h=.6):
    b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=4,radius=1)
    for v in b.verts: c=v.co; k=1+.2*math.sin(c.x*5+s)*math.sin(c.y*4+s*2)+.1*math.sin(c.z*9+s); v.co=Vector((x+c.x*r*k,y+c.y*r*.8*k,FZ(x,y)-.1+c.z*r*h*k))
    obj('rock',b,'rock',True); [weed(x+random.uniform(-.6,.6)*r,y-random.uniform(.2,.7)*r,FZ(x,y)+r*h*.45,8,.9,.2) for _ in range(int(3*r)+1)]
for a in ((-12.6,-.4,.9,1),(-13.6,-1.6,1.3,2),(-1.6,-3.4,.55,3),(-.7,-3.8,.38,4),(5.0,-4.6,.8,5),(12.9,-2.4,1.2,6),(14.0,-.6,1.0,7),(-5.6,-4.7,.7,8),(-2.6,-3.7,.3,9),(1.4,-5.6,.6,2)): rock(*a)
for x,y,r in ((-1.15,-2.75,.62),(-6.6,-1.6,.9),(4.6,-2.5,.75),(9.0,-4.6,1.0)):
    b=bmesh.new(); bmesh.ops.create_circle(b,cap_ends=True,segments=40,radius=1); [setattr(v,'co',Vector((x+v.co.x*r*(1+.16*math.sin(3*math.atan2(v.co.y,v.co.x)+x)),y+v.co.y*r*.62*(1+.12*math.sin(2*math.atan2(v.co.y,v.co.x))),FZ(x,y)+.052))) for v in b.verts]; obj('poolw',b,'pool')
def star(x,y,r,a0):
    b=bmesh.new(); P=[(x+(r if i%2==0 else r*.40)*math.cos(a0+i*math.pi/5),y+(r if i%2==0 else r*.40)*math.sin(a0+i*math.pi/5)) for i in range(10)]; z=FZ(x,y)+.07; c=b.verts.new((x,y,z+.05)); v=[b.verts.new((*p,z)) for p in P]; [b.faces.new((c,v[i],v[(i+1)%10])) for i in range(10)]; obj('star',b,'star')
star(-1.75,-2.35,.17,.3); star(-.55,-2.35,.13,1.1); star(7.4,-.2,.15,2)
# an old anchor and the ribs of a wreck
bm=bmesh.new(); z=FZ(1.9,-1.6); rod(bm,(1.2,-1.5,z+.10),(2.7,-1.8,z+.34),.055); torus(bm,.13,.03,Matrix.Translation((2.82,-1.82,z+.36))@Matrix.Rotation(1.3,4,'X'),24,8); rod(bm,(2.45,-2.2,z+.30),(2.5,-1.3,z+.30),.04); pr=None
for i in range(13): a=-1.15+2.3*i/12; q=Vector((1.25+.55*(1-math.cos(a)),-1.5+.72*math.sin(a),z+.08+.05*abs(a))); pr and rod(bm,pr,q,.055,8); pr=q
obj('anchor',bm,'dark',True); bm=bmesh.new()
for i in range(7):
    cx=-12.9+i*.72; w=.95*math.sin(math.pi*(i+1.2)/8.6)
    for s in (-1,1):
        pr=None
        for k in range(7): a=k/6*1.35; q=Vector((cx+.12*a,-3.4+s*w*math.sin(a),FZ(cx,-3.4)-.10+(1.25-.12*((i*7+s)%4))*(1-math.cos(a)))); pr and rod(bm,pr,q,.06,6); pr=q
rod(bm,(-13.4,-3.4,FZ(0,-3.4)+.02),(-8.0,-3.4,FZ(0,-3.4)+.02),.09,8); obj('wreck',bm,'oldw'); [weed(-13+random.uniform(0,5),-3.4+random.uniform(-.7,.5),FZ(0,-3.4)+.08,7,.9) for _ in range(12)]
# the crack in the wall
bm=bmesh.new(); pr=None
for i,(dx,z) in enumerate(((0,-.7),(.10,-.95),(-.05,-1.2),(.14,-1.5),(.02,-1.8),(.20,-2.1),(.12,-2.4))): q=(9.9+dx,2.955,z); pr and rod(bm,pr,q,.022+.012*i,6); pr=q
obj('crack',bm,'ink',True)
# ---------- on the quay: the lamp, the tide desk, the hoist, bollards, a seat for Bram ----------
b=bmesh.new(); g=bmesh.new(); x,y=.3,3.75; lathe(b,[(.26,0),(.26,.12),(.16,.2),(.10,.7),(.065,.85),(.055,2.75),(.11,2.82),(.05,2.92)],x,y,0,20); lathe(b,[(.30,3.52),(.21,3.70),(.07,3.80),(.04,3.92)],x,y,0,8); lathe(g,[(.17,2.96),(.26,3.48),(.25,3.50)],x,y,0,8); [rod(b,(x+.17*math.cos(a),y+.17*math.sin(a),2.96),(x+.265*math.cos(a),y+.265*math.sin(a),3.50),.014,6) for a in [math.pi*i/4+.39 for i in range(8)]]; obj('lamp',b,'dark',True); obj('lampgl',g,'lampg')
bm=bmesh.new(); X,Y=-1.55,5.25; addbox(bm,X-.30,X+.30,Y-.20,Y+.20,0,.10); addbox(bm,X-.10,X+.10,Y-.08,Y+.08,.1,1.0); obj('desk',bm,'wood2',bev=.02)
T0=Matrix.Translation((X,Y,1.06))@Matrix.Rotation(.42,4,'X'); 
def tb(x0,x1,y0,y1,z0,z1,m,bev=.008):
    b=bmesh.new(); addbox(b,x0,x1,y0,y1,z0,z1); b.transform(T0); obj('dk',b,m,bev=bev)
tb(-.46,.46,-.30,.30,-.03,.03,'wood2',.015); tb(-.46,.46,-.33,-.29,-.03,.09,'wood2'); tb(-.385,-.01,-.235,.235,.03,.065,'teal'); tb(.01,.385,-.235,.235,.03,.065,'teal'); tb(-.365,-.008,-.215,.215,.065,.085,'cream'); tb(.008,.365,-.215,.215,.065,.085,'cream')
for s in (-1,1): [tb(s*.19-.13,s*.19+.13-random.uniform(0,.08),.15-.055*k,.158-.055*k,.0852,.0862,'ink',0) for k in range(6)]
b=bmesh.new(); [rod(b,(-13.9+i*0,8.2,0),(-13.9,8.2,.1),.01) for i in range(1)]; X=6.9            # hoist
rod(b,(X,4.6,0),(X,4.6,3.3),.12,14); rod(b,(X,4.6,3.15),(X,2.0,3.75),.09,12); rod(b,(X,4.55,1.7),(X,2.9,3.5),.06,10); rod(b,(X,4.6,.02),(X,5.9,.02),.08); rod(b,(X,5.9,.05),(X,4.6,2.4),.05); obj('hoist',b,'wood2',True); b=bmesh.new(); rod(b,(X,2.05,3.72),(X,2.05,1.65),.018,6); torus(b,.09,.022,Matrix.Translation((X,2.05,1.55))@Matrix.Rotation(1.57,4,'Y'),20,8); torus(b,.16,.05,Matrix.Translation((X,2.05,3.70))@Matrix.Rotation(1.57,4,'Y'),24,8); obj('hook',b,'dark',True)
b=bmesh.new(); [lathe(b,[(.18,0),(.14,.08),(.12,.34),(.22,.38),(.22,.48),(.1,.54)],x,3.25,0,20) for x in (-7.4,-4.6,2.4,5.4,11.6)]; obj('boll',b,'dark',True); b=bmesh.new(); torus(b,.26,.03,Matrix.Translation((-4.6,3.28,.10)),30,8); torus(b,.25,.03,Matrix.Translation((-4.6,3.26,.16)),30,8); [torus(b,.27-.012*k,.028,Matrix.Translation((9.4,5.7,.03+.05*k)),30,8) for k in range(5)]; obj('ropes',b,'rope',True)
bm=bmesh.new(); hp=bmesh.new(); bb=bmesh.new()
for a in ((3.35,4.35,.50,0,.12),(8.9,6.6,.8,0,.1),(9.8,6.75,.6,0,-.2),(9.0,6.6,.5,.8,.4),(-6.9,6.7,.7,0,-.1),(-11.9,6.4,.8,0,.2),(12.9,5.3,.7,0,.3)): crate(bm,*a)
for x,y,s in ((-6.1,6.8,1),(10.9,6.7,1),(-12.8,6.7,.9),(4.6,6.9,.95)): barrel(bb,hp,x,y,0,s)
obj('crates',bm,'wood',bev=.01); obj('barrels',bb,'deck',True); obj('hoops',hp,'dark',True)
# ---------- houses along the quay ----------
def house(x0,x1,h,wm,door,wins,y0=8.6,y1=12.5,roof=1.7):
    cx=(x0+x1)/2; W=Polygon([(x0,-.2),(x1,-.2),(x1,h),(cx,h+roof),(x0,h)])
    for x,z,w,hh in wins: W=W.difference(box(x-w,z,x+w,z+hh))
    dx=door[0]; W=W.difference(arch(dx,.50,0,1.75)); b=bmesh.new(); slab(b,W,y0,y0+.35,lambda u,v,t:(u,t,v)); addbox(b,x0,x0+.3,y0+.3,y1,-.2,h); addbox(b,x1-.3,x1,y0+.3,y1,-.2,h); obj('wall',b,wm)
    b=bmesh.new(); p=bmesh.new(); f=bmesh.new()
    for x,z,w,hh in wins: addbox(p,x-w,x+w,y0+.24,y0+.27,z,z+hh); [addbox(f,x+a-.025,x+a+.025,y0+.17,y0+.24,z,z+hh) for a in (-w+.025,0,w-.025)]; [addbox(f,x-w,x+w,y0+.17,y0+.24,z+q-.025,z+q+.025) for q in (.025,hh/2,hh-.025)]; addbox(b,x-w-.1,x+w+.1,y0-.10,y0+.1,z-.12,z-.02)
    slab(b,arch(dx,.66,0,1.75).difference(arch(dx,.50,-.1,1.75)),y0-.07,y0+.1,lambda u,v,t:(u,t,v)); addbox(b,dx-.8,dx+.8,y0-.55,y0+.1,-.05,.10); obj('trim',b,'trim' if 'trim' in M else 'quay',bev=.015); obj('panes',p,'pane'); obj('frames',f,'cream')
    b=bmesh.new(); [slab(b,arch(dx,.50,.1,1.75).intersection(box(dx-.5+.2*i+.005,0,dx-.5+.2*(i+1)-.005,3)),y0+.12,y0+.2,lambda u,v,t:(u,t,v)) for i in range(5)]; obj('door',b,door[1],bev=.008); b=bmesh.new(); ball(b,.045,Vector((dx+.32,y0+.08,1.0)),12); obj('knob',b,'brass',True)
    b=bmesh.new(); L=math.hypot((x1-x0)/2+.35,roof*(1+.7/(x1-x0))); a=math.atan2(roof,(x1-x0)/2)
    for s in (-1,1):
        rows=int(L/.30)
        for r in range(rows):
            d=(r+.5)*L/rows; X=cx+s*d*math.cos(a); Z=h+roof+.10-d*math.sin(a); y=y0-.32
            while y<y1: addbox(b,-.19,.19,y+.006,y+.30,-.03,.03); [v.co.__init__((0,0,0)) for v in []]; vv=b.verts[-8:] if False else list(b.verts)[-8:]; R=Matrix.Translation((X,0,Z))@Matrix.Rotation(s*(a-.07),4,'Y'); [setattr(v,'co',R@v.co) for v in vv]; y+=.31
    obj('roof',b,'tile',bev=.012)
house(-15.6,-10.6,3.0,'limeb',(-12.4,'coral'),((-14.2,1.0,.42,.95),(-13.1,3.05,.36,.7)))
house(-10.2,-5.4,3.5,'lime',(-6.6,'teal'),((-8.9,1.0,.42,.95),(-7.8,3.4,.40,.8)))
house(-5.0,-.4,3.0,'limec',(-3.9,'navy'),((-1.9,1.0,.50,1.0),(-2.7,3.0,.36,.75)))
house(3.2,8.4,3.3,'lime',(4.4,'coral'),((6.6,1.0,.55,1.0),(5.8,3.2,.40,.8)))
house(8.8,13.8,2.9,'limeb',(12.5,'teal'),((10.4,1.0,.45,.95),(11.3,2.95,.36,.7)))
po=bmesh.new()
for x,y,s in ((-11.2,8.1,.8),(-7.7,8.15,.7),(-.9,8.1,.8),(3.0,8.0,.9),(8.6,8.1,.8),(2.2,8.1,.6)): plant(po,lf,x,y,0,s)
obj('pots',po,'tile',True)
# between the houses: a way up to the town, and the land behind
bm=bmesh.new()
for i in range(14): addbox(bm,-.4,3.2,8.6+i*.34,9.0+i*.34,-.3,.19*(i+1)+random.uniform(-.004,.004))
obj('street',bm,'quay',bev=.02)
def hazy(col,s=1):
    def f(nt,p): nt.nodes.remove(p); e=N(nt,'ShaderNodeEmission'); e.inputs[0].default_value=lin(col); nt.links.new(e.outputs[0],[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]); e.inputs[1].default_value=s
    return mat('h'+col,f)
house(-3.5,1.6,6.3,'limeb',(-.8,'navy'),((.6,3.6,.4,.9),(-.9,5.6,.4,.8)),16.5,20); house(1.4,6.4,7.2,'lime',(3.5,'teal'),((2.6,3.9,.4,.9),(4.6,5.9,.4,.8)),17.5,21); house(-10.5,-4.5,6.0,'limec',(-7,'teal'),((-6,5.3,.4,.8),(-8.6,5.3,.4,.8)),17,21); house(7.4,13.0,6.2,'limec',(9,'navy'),((9.2,5.4,.4,.8),(11.0,5.4,.4,.8)),17,21)
rnd=random.Random(3); pts=[(-900+1800*i/120,4+max(0,60*(.5+.3*math.sin(i*.13+1)+.2*math.sin(i*.31)))) for i in range(121)]; bm=bmesh.new(); slab(bm,Polygon([(-900,-3)]+pts+[(900,-3)]).buffer(0),700,705,lambda u,v,t:(u,t,v)); obj('land',bm,hazy('#a9bfc4',.8))
# the ends of the basin: rubble moles running out either side
for s in (-1,1):
    for k in range(26): x=s*(16.6+random.uniform(-.7,1.8)); y=2.6-k*.55; r=random.uniform(.7,1.2); rock(x,y,r,k+s,1.6)
obj('weeds',lf,'weed')
s=light('sun','SUN',(0,0,20),4.3,'#ffe0b4',direction=SUN); s.data.angle=.012
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputWorld'); b=nt.nodes.new('ShaderNodeBackground'); nt.links.new(b.outputs[0],o.inputs[0]); tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sp.inputs[0])
nt.links.new(ramp(nt,sp.outputs[2],[(0,'#e9e2cd'),(.10,'#c9dcda'),(.35,'#8fbdcf'),(.9,'#4f8fb5')]),b.inputs[0]); b.inputs[1].default_value=.95
def hf(x,y): return 0 if y>3 else (max(-2.6,-(x+9.2)/.31*.2) if (y>1.75 and -10.4<x<-5.2) else FZ(x,y)) if x>-9.2 or y<1.75 else 0
finish('basin',CAM,TGT,VFOV,RES,SUN,40,grid=(-13.5,-5,13.5,8,.1,hf),bounces=5)
