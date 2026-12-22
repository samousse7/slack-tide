"""The harbour wall: a long picture the view scrolls along. usage: python3 harbour.py <preview|final|depth|sun|light>"""
from lib import *
CAM=(0,-27,7.4); TGT=(0,3,4.0); VFOV=24.0; RES=(3240,1080); SUN=(.80,.26,-.50); SEA=-1.0
M['plaster']=stone('plaster','#e4dac6','#f3ecdc','#fbf6ea',.85,scale=1.1,bs=.25); M['block']=stone('block','#a99b83','#cbbd9f','#e0d5bd',.8,True); M['pave']=stone('pave','#a89a83','#c9bb9e','#ded2b8',.75,True)
M['slate']=islandmat('slate',['#3f5a66','#4e6d78','#5e7d86','#38505c'],.6); M['terra']=islandmat('terra',['#a8512f','#bd6238','#c9764a','#97482b'],.75)
for k,v in dict(teal='#1f6270',coral='#e2573c',cream='#efe6d3',blue='#2f6fa3',green='#3f7a5a',rope='#c9b184',grey='#8d8f8c',glow='#ffd08a',fish='#b9c6cc',white='#f2efe6',dkwood='#54361f').items(): M[k]=plain(k,v,.55,0,.25)
M['deck']=islandmat('deck',['#9a6b41','#87592f','#a97c50','#7a4e2a'],.7); M['flower']=islandmat('flower',['#ef6a4c','#ff8f6b','#f7c7a8'],.6)
def quay(nt,p):
    g=N(nt,'ShaderNodeNewGeometry'); sep=N(nt,'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'],sep.inputs[0])
    c=mixc(nt,.8,ramp(nt,noise(nt,1.6),[(.3,'#a0937c'),(.55,'#c2b496'),(.75,'#d8ccb1')]),ramp(nt,g.outputs['Random Per Island'],[(0,'#a99f8e'),(.5,'#e4dac6'),(1,'#c0b9ab')]),'MULTIPLY')
    mr=N(nt,'ShaderNodeMapRange'); mr.inputs[1].default_value=-.35; mr.inputs[2].default_value=-.85; ad=N(nt,'ShaderNodeMath',operation='ADD'); nt.links.new(sep.outputs[2],ad.inputs[0]); nn=N(nt,'ShaderNodeMath',operation='MULTIPLY_ADD'); nt.links.new(noise(nt,3),nn.inputs[0]); nn.inputs[1].default_value=.5; nn.inputs[2].default_value=-.25; nt.links.new(nn.outputs[0],ad.inputs[1]); nt.links.new(ad.outputs[0],mr.inputs[0])
    nt.links.new(grime(nt,mixc(nt,mr.outputs[0],c,lin('#4d5a34'))),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.7; bump(nt,p,noise(nt,12,8),.4,.03)
M['quay']=mat('quay',quay)
def sea(nt,p):
    col=ramp(nt,noise(nt,.035,4),[(.3,'#0c5a64'),(.5,'#157a80'),(.7,'#3aa39a')]); nt.links.new(col,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.05; p.inputs['IOR'].default_value=1.33
    bump(nt,p,noise(nt,.5,2),.02,.05)
M['sea']=mat('sea',sea)
def stripes(nt,p):
    g=N(nt,'ShaderNodeNewGeometry'); sep=N(nt,'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'],sep.inputs[0]); m=N(nt,'ShaderNodeMath',operation='FRACT'); s=N(nt,'ShaderNodeMath',operation='MULTIPLY'); s.inputs[1].default_value=1.9; nt.links.new(sep.outputs[0],s.inputs[0]); nt.links.new(s.outputs[0],m.inputs[0])
    r=ramp(nt,m.outputs[0],[(0,'#e2573c'),(.5,'#f3ecdc')]); r.node.color_ramp.interpolation='CONSTANT'; nt.links.new(r,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.9
M['stripe']=mat('stripe',stripes)
# ---------- wall, paving, parapet ----------
SEAFLOOR=None
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=1,matrix=Matrix.Translation((0,1500,SEA))@Matrix.Diagonal((4000,1560,1,1))); obj('sea',bm,'sea')
bm=bmesh.new()
nx=54
for i in range(nx):
    for j in range(7): 
        x0=-22+i*44/nx; y0=.52+j*.77; addbox(bm,x0+.008,x0+44/nx-.008,y0+.008,y0+.762,-.2,random.uniform(-.008,.008),tilt=random.uniform(-.005,.005))
obj('pave',bm,'pave',bev=.014)
bm=bmesh.new(); x=-22
while x<22: w=random.uniform(1.0,1.7); addbox(bm,x+.01,x+w-.01,-.06,.5,-.34,.05); x+=w
for r in range(5):
    x=-22-random.random()
    while x<22: w=random.uniform(.7,1.4); addbox(bm,x+.012,x+w-.012,random.uniform(-.03,.01),.5,-.35-.42*(r+1),-.36-.42*r); x+=w
obj('quay',bm,'quay',bev=.03)
bm=bmesh.new(); addbox(bm,-22,22,.4,6.3,-3,-.12); obj('core',bm,'wall')
bm=bmesh.new(); x=-14.2
while x<11.7:
    w=min(random.uniform(.9,1.5),11.7-x); addbox(bm,x+.008,x+w-.008,5.93,6.3,-.02,.40); addbox(bm,x+.3,x+w+.28,5.93,6.3,.41,.70); x+=w
x=-14.2
while x<11.7: w=min(random.uniform(1.3,1.9),11.7-x); addbox(bm,x+.008,x+w-.008,5.84,6.4,.71,.84); x+=w
obj('parapet',bm,'block',bev=.025)
# ---------- observatory gate on the left ----------
GX=-16.7
w=box(-24,-1,-14.2,6.6).difference(arch(GX,1.15,-.1,2.35)); bm=bmesh.new(); slab(bm,w,5.0,5.7,lambda u,v,t:(u,t,v)); addbox(bm,-24,-14.8,8.6,9.18,-1,6.5); addbox(bm,-14.9,-14.23,5.1,9.2,-1,6.55); addbox(bm,-24,-14.26,5.14,9.16,6.4,6.58); obj('gatewall',bm,'wall')
bm=bmesh.new(); slab(bm,arch(GX,1.38,-.02,2.35).difference(arch(GX,1.13,-.1,2.35)),4.86,5.72,lambda u,v,t:(u,t,v)); 
for x in (-14.35,-18.95): addbox(bm,x-.35,x+.35,4.6,5.1,0,6.2); addbox(bm,x-.42,x+.42,4.52,5.12,6.2,6.45); addbox(bm,x-.42,x+.42,4.52,5.12,0,.35)
addbox(bm,-24,-13.9,4.8,5.8,6.45,6.75)
for i in range(7): addbox(bm,GX-1.15,GX+1.15,5.3+.3*i,8.6,.2*i,.2*(i+1)-.004)
obj('gatetrim',bm,'trim',bev=.025)
light('gate','POINT',(GX,7.6,3.0),60,'#ffb566'); banner(-15.45,4.93,5.4,.62,2.2)
bm=bmesh.new(); C=Point(GX,4.75); slab(bm,C.buffer(.62,24).difference(C.buffer(.52,24)).union(C.buffer(.16,16)).union(Point(GX+.36,4.93).buffer(.07)).union(C.buffer(.36,24).difference(C.buffer(.32,24))),4.90,5.02,lambda u,v,t:(u,t,v)); obj('emblem',bm,'brass')
bm=bmesh.new(); prof=[(3.6,0),(3.6,.5),(3.45,.55)]+[(3.4*math.cos(a),.6+3.2*math.sin(a)) for a in [math.pi/2*i/14 for i in range(14)]]+[(.25,3.82),(.2,4.2),(.02,4.9)]; lathe(bm,[(a*.9,b*.95) for a,b in prof],-18.95,9.9,7.2,48); o=obj('dome',bm,'slate',True)
bm=bmesh.new(); lathe(bm,[(3.4,5.5),(3.4,7.0),(3.58,7.05),(3.58,7.24),(3.2,7.28)],-18.95,9.9,0,48); obj('domebase',bm,'plaster')
# ---------- keeper's cottage and harbour light on the right ----------
HX0,HX1,HY=11.7,16.4,4.7; W=box(HX0,-.2,HX1,3.7).difference(box(12.55,-.3,13.55,2.12)).difference(box(14.45,1.0,15.55,2.3)); bm=bmesh.new(); slab(bm,W,HY,HY+.35,lambda u,v,t:(u,t,v))
G=Polygon([(HY+.04,-.2),(9.2,-.2),(9.2,3.7),((HY+9.2)/2,6.35),(HY+.04,3.7)]); slab(bm,G,HX0+.015,HX0+.3,lambda u,v,t:(t,u,v)); slab(bm,G,HX1-.3,HX1-.015,lambda u,v,t:(t,u,v))
DX=14.05; dw=Polygon([(DX-.85,3.5),(DX+.85,3.5),(DX+.85,4.75),(DX,5.55),(DX-.85,4.75)]).difference(Point(DX,4.55).buffer(.42,20)); slab(bm,dw,HY+.12,HY+.35,lambda u,v,t:(u,t,v)); addbox(bm,DX-.85,DX-.7,HY+.2,7,3.5,4.8); addbox(bm,DX+.7,DX+.85,HY+.2,7,3.5,4.8); addbox(bm,15.3,15.85,7.4,8.0,5,7.2); obj('cottage',bm,'plaster',bev=.03)
bm=bmesh.new(); rf=lambda y:3.68+(y-HY)*(2.67/2.25)
def roofrow(bm,x0,x1,fn,n,s=.24):
    for j in range(n):
        x=x0-(s/2 if j%2 else 0)
        while x<x1: 
            a,b=max(x,x0),min(x+s,x1); x+=s
            if b-a<.05: continue
            fn(bm,a,b,j)
def front(bm,a,b,j):
    y=HY-.28+j*.19
    if abs((a+b)/2-DX)<.86 and 3.6<rf(y)<5.0: return
    z=rf(y); an=math.atan(2.67/2.25); bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation(((a+b)/2,y+.12,z+.16+random.uniform(-.006,.006)))@Matrix.Rotation(an-.07,4,'X')@Matrix.Diagonal((b-a-.012,.36,.035,1)))
roofrow(bm,HX0-.2,HX1+.2,front,14)
for sx in (-1,1):
    for j in range(5):
        for i in range(9):
            y=HY-.02+i*.24; t=j*.2; x=DX+sx*(1.02-t*1.0); z=4.62+t*.95; bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((x,y,z+.03))@Matrix.Rotation(sx*.76,4,'Y')@Matrix.Diagonal((.32,.23,.035,1)))
obj('roof',bm,'terra',bev=.006); bm=bmesh.new(); addbox(bm,HX0-.2,HX1+.2,6.82,7.08,6.42,6.56); addbox(bm,DX-.1,DX+.1,HY-.1,6.9,5.6,5.7); obj('ridge',bm,'terra',bev=.03)
bm=bmesh.new(); addbox(bm,HX0+.2,HX1-.2,HY+.6,9,0,3.6); obj('inside',bm,'wood2')
bm=bmesh.new(); 
for i in range(5): addbox(bm,12.57+i*.194,12.755+i*.194,HY+.1,HY+.16,.12,2.1)
obj('door',bm,'teal',bev=.012); bm=bmesh.new(); ball(bm,.045,Vector((13.4,HY+.04,1.08)),14); torus(bm,.44,.03,Matrix.Translation((DX,HY+.1,4.55))@Matrix.Rotation(math.pi/2,4,'X'),40,8); C=Vector((13.05,HY+.07,1.62)); torus(bm,.13,.014,Matrix.Translation(C)@Matrix.Rotation(math.pi/2,4,'X'),28,6); ball(bm,.035,C,10); ball(bm,.022,C+Vector((.12,0,.05)),8); obj('knob',bm,'brass',True)
bm=bmesh.new(); addbox(bm,12.4,13.7,HY-.55,HY+.1,0,.12); addbox(bm,12.45,12.56,HY-.04,HY+.2,0,2.22); addbox(bm,13.54,13.65,HY-.04,HY+.2,0,2.22); addbox(bm,12.4,13.7,HY-.07,HY+.2,2.12,2.28); addbox(bm,14.38,15.62,HY-.1,HY+.2,.9,1.0); addbox(bm,14.38,15.62,HY-.04,HY+.1,2.3,2.4); obj('doortrim',bm,'trim',bev=.02)
bm=bmesh.new()
for x0,x1 in ((13.95,14.42),(15.58,16.05)):
    for i in range(3): addbox(bm,x0+i*.157+.005,x0+(i+1)*.157-.005,HY-.06,HY-.01,1.0,2.3)
    for z in (1.2,2.1): addbox(bm,x0,x1,HY-.085,HY-.05,z-.05,z+.05)
obj('shutters',bm,'teal',bev=.008)
bm=bmesh.new(); addbox(bm,14.45,15.55,HY+.16,HY+.18,1.0,2.3); slab(bm,Point(DX,4.55).buffer(.42,20),HY+.24,HY+.26,lambda u,v,t:(u,t,v)); obj('pane',bm,plain('pane','#7fb0b5',.08,0,.5))
bm=bmesh.new(); addbox(bm,14.98,15.02,HY+.12,HY+.17,1,2.3); addbox(bm,14.45,15.55,HY+.12,HY+.17,1.62,1.67); addbox(bm,DX-.42,DX+.42,HY+.18,HY+.24,4.53,4.57); addbox(bm,DX-.02,DX+.02,HY+.18,HY+.24,4.13,4.97); obj('bars',bm,'white')
bm=bmesh.new(); lathe(bm,[(1.75,-.2),(1.75,.5),(1.62,.6),(1.25,5.7),(1.25,5.8)],19.0,6.6,0,40); obj('tower',bm,'plaster',True); bm=bmesh.new(); lathe(bm,[(1.5,2.3),(1.52,2.3),(1.41,3.9),(1.3,3.9)],19.0,6.6,0,40); obj('band',bm,'coral',True); bm=bmesh.new(); lathe(bm,[(1.62,5.8),(1.62,5.98),(1.0,6.0),(1.0,6.1)],19,6.6,0,40); obj('gallery',bm,'trim',True)
bm=bmesh.new(); lathe(bm,[(.62,6.1),(.62,7.0),(.6,7.0)],19,6.6,0,12); obj('lantern',bm,'glow'); bm=bmesh.new(); lathe(bm,[(.95,7.0),(.9,7.06),(.45,7.45),(.1,7.62),(.08,7.9),(.01,7.95)],19,6.6,0,24); obj('lcap',bm,'coral',True); bm=bmesh.new(); [rod(bm,(19+.65*math.cos(a),6.6+.65*math.sin(a),6.1),(19+.65*math.cos(a),6.6+.65*math.sin(a),7.02),.03) for a in [math.pi*i/6 for i in range(12)]]; [torus(bm,1.5,.025,Matrix.Translation((19,6.6,6+q)),40,6) for q in (.25,.5)]; obj('lrail',bm,'dark')
# ---------- fish stall ----------
bm=bmesh.new()
for x in (-10.6,-7.0):
    rod(bm,(x,3.9,0),(x,3.9,2.25),.05); rod(bm,(x,5.6,0),(x,5.6,2.75),.05); rod(bm,(x,3.75,2.2),(x,5.7,2.77),.04)
rod(bm,(-10.7,3.9,2.25),(-6.9,3.9,2.25),.04); rod(bm,(-10.7,5.6,2.75),(-6.9,5.6,2.75),.04); addbox(bm,-10.4,-7.2,4.3,5.3,.78,.86)
for x in (-10.3,-7.3): addbox(bm,x-.05,x+.05,4.35,5.25,0,.8)
obj('stall',bm,'wood',bev=.01)
bm=bmesh.new(); n=40; a=[[bm.verts.new((-10.85+4.1*i/n,3.45+2.4*j/8,2.13+.33*(j/8*2.4)/1.2-.07*math.sin(math.pi*((i/n*4.1*1.9/2)%1))*(1 if j==0 else .4))) for j in range(9)] for i in range(n+1)]
for i in range(n):
    for j in range(8): bm.faces.new((a[i][j],a[i+1][j],a[i+1][j+1],a[i][j+1]))
for i in range(n): 
    p,q=a[i][0].co,a[i+1][0].co; d=lambda k:.2+.07*abs(math.sin(math.pi*k/n*4.1*1.9)); bm.faces.new([bm.verts.new(v) for v in (p,q,q-Vector((0,0,d(i+1))),p-Vector((0,0,d(i))))])
obj('awning',bm,'stripe'); bm=bmesh.new(); f=bmesh.new(); ic=bmesh.new()
for i in range(5):
    x=-10.05+i*.62; addbox(bm,x-.28,x+.28,4.33,4.95,.87,.95); 
    for s in (-1,1): addbox(bm,x+s*.28-.015,x+s*.28+.015,4.33,4.95,.87,1.02)
    addbox(ic,x-.26,x+.26,4.35,4.93,.95,.985)
    for k in range(5): bmesh.ops.create_uvsphere(f,u_segments=10,v_segments=6,radius=1,matrix=Matrix.Translation((x-.2+k*.1,4.62+random.uniform(-.03,.03),1.0))@Matrix.Rotation(random.uniform(-.15,.15),4,'Z')@Matrix.Diagonal((.035,.2,.03,1)))
obj('trays',bm,'deck'); obj('fish',f,'fish',True); obj('ice',ic,'white')
# ---------- crates, barrels, bollards, lamps ----------
bm=bmesh.new(); hp=bmesh.new(); bb=bmesh.new()
for a in ((-12.9,1.35,.75,0,.15),(-12.15,1.5,.6,0,-.2),(-12.8,1.4,.5,.75,.4),(-3.3,1.05,.7,0,.1),(-2.62,1.1,.55,0,.5),(.05,3.75,.52,0,.12),(-11.3,4.9,.6,0,.1),(10.7,5.2,.7,0,-.1),(10.75,5.25,.5,.7,.3)): crate(bm,*a)
for x,y,s in ((8.05,1.0,1),(8.75,1.15,.9),(-6.45,4.9,1),(11.0,4.35,.85),(-13.4,2.1,.9)): barrel(bb,hp,x,y,0,s)
obj('crates',bm,'wood',bev=.01); obj('barrels',bb,'deck',True); obj('hoops',hp,'dark',True)
bm=bmesh.new()
for x in (-10.2,-5.6,.9,6.1,12.4): lathe(bm,[(.17,0),(.13,.08),(.12,.32),(.2,.36),(.2,.45),(.1,.5)],x,.3,.05,20)
obj('bollards',bm,'dark',True)
LAMPS=[(-12.5,5.45),(-5.3,5.45),(1.6,.62),(9.7,5.45)]; bm=bmesh.new(); gl=bmesh.new()
for x,y in LAMPS:
    lathe(bm,[(.2,0),(.2,.1),(.13,.16),(.13,.45),(.08,.55),(.05,.7),(.045,2.75),(.09,2.8),(.09,2.86),(.04,2.9)],x,y,0,16); lathe(bm,[(.23,3.36),(.16,3.5),(.05,3.58),(.03,3.68)],x,y,0,6); lathe(bm,[(.1,2.9),(.14,2.94)],x,y,0,6); lathe(gl,[(.13,2.94),(.2,3.34),(.19,3.35)],x,y,0,6)
    for i in range(6): a=2*math.pi*i/6; rod(bm,(x+.135*math.cos(a),y+.135*math.sin(a),2.93),(x+.21*math.cos(a),y+.21*math.sin(a),3.37),.012,6)
    rod(bm,(x-.28,y,2.72),(x+.28,y,2.72),.018,8)
obj('lamps',bm,'dark',True); obj('lampglass',gl,plain('lampglass','#e9e2c8',.15,0,.1))
bm=bmesh.new(); 
for s in (-1,1): rod(bm,(9.7+s*.2,4.55,0),(9.7+s*.16,5.36,2.7),.028)
for i in range(1,9): t=i/9; rod(bm,(9.52,4.55+.81*t,2.7*t),(9.88,4.55+.81*t,2.7*t),.02)
obj('ladder',bm,'wood')
# ---------- net on its frame ----------
bm=bmesh.new()
for x in (1.5,4.3): rod(bm,(x,4.9,0),(x,4.9,2.15),.05); rod(bm,(x,5.5,0),(x,4.9,1.5),.035)
rod(bm,(1.3,4.9,2.1),(4.5,4.9,2.1),.045); obj('rack',bm,'wood',True)
bm=bmesh.new(); nx,nz=26,20; f=lambda i,j:(lambda u,v:Vector((1.55+2.7*u+.05*math.sin(v*7+u*3),4.86-(.05+.9*max(0,v-.72)**1.0*2.2)-.06*math.sin(u*11)*v,max(.03,2.08-.18*math.sin(math.pi*u)*(1-v)-2.05*v))))(i/nx,j/nz)
for i in range(nx+1):
    for j in range(nz+1):
        if i<nx and j<nz: rod(bm,f(i,j),f(i+1,j+1),.011,4); rod(bm,f(i+1,j),f(i,j+1),.011,4)
obj('net',bm,'rope'); bm=bmesh.new()
for i in range(0,nx+1,3): ball(bm,.055,f(i,nz)+Vector((0,-.03,.05)),10)
for i in range(1,nx,4): ball(bm,.05,f(i,0),10)
obj('floats',bm,'coral',True)
bm=bmesh.new()
for k in range(5): torus(bm,.26-.012*k,.028,Matrix.Translation((-4.45,1.0,.03+.05*k)),30,8)
for k in range(4): torus(bm,.22,.026,Matrix.Translation((5.0,1.15,.03+.05*k)),30,8)
obj('ropes',bm,'rope',True)
# ---------- boats ----------
def hull(L,B,D,mt,col,inner='deck',rim='white'):
    """open rowing/fishing boat, bow at +x, keel at z=0, gunwale at z=D"""
    o=bmesh.new(); n,k=28,14
    def P(t,u,s=1.0): 
        b=B/2*(1-max(0,(t-.35)/.65)**2.4)*(.80+.20*min(1,t/.3)); z0=.0+.55*D*max(0,(t-.78)/.22)**2; top=D*(1+.32*max(0,t-.45)**1.5*2+.08*(1-t)); a=u*math.pi/2
        return mt@Vector((L*(t-.5)*(1 if s==1 else .975) ,b*s*(abs(math.sin(a))**.75)*(1 if u>=0 else -1),z0+(top-z0)*(1-abs(math.cos(a))**.8)*(1)+(1-s)*.25))
    for s,m in ((1.0,col),(.93,inner)):
        b=bmesh.new(); vs=[[b.verts.new(P(i/n,j/k*2-1,s)) for j in range(k+1)] for i in range(n+1)]
        for i in range(n):
            for j in range(k): b.faces.new((vs[i][j],vs[i+1][j],vs[i+1][j+1],vs[i][j+1]))
        b.faces.new([vs[0][j] for j in range(k+1)]); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-4); obj('hull',b,m,True)
    for u in (-1,1):
        for i in range(n): rod(o,P(i/n,u,.97)+(mt.to_3x3()@Vector((0,0,.01))),P((i+1)/n,u,.97)+(mt.to_3x3()@Vector((0,0,.01))),.035,8)
    rod(o,P(0,-1,.97),P(0,1,.97),.04,8); obj('rim',o,rim,True)
    b=bmesh.new()
    for t in (.22,.45,.66): 
        c=(P(t,1)+P(t,-1))/2; w=(P(t,1)-P(t,-1)).length*.92; bmesh.ops.create_cube(b,size=1,matrix=Matrix.Translation(c)@mt.to_3x3().normalized().to_4x4()@Matrix.Translation((0,0,-.12*D))@Matrix.Diagonal((.24,w,.04,1)))
    obj('thwart',b,'wood')
def mast(x,y,z,h,sail,furl=True,r=.05,rot=0):
    b=bmesh.new(); rod(b,(x,y,z),(x,y,z+h),r); rod(b,(x-.1,y,z+.9),(x-2.0,y,z+1.05),r*.8); 
    for q in (-.35,.35): rod(b,(x,y+q*.1,z+h*.96),(x+q,y+q*2.2,z),.008,5)
    rod(b,(x,y,z+h*.98),(x+2.3,y,z+.15),.008,5); rod(b,(x,y,z+h*.98),(x-2.2,y,z+.2),.008,5); obj('mast',b,'wood',True)
    s=bmesh.new()
    if furl:
        for i in range(16): t=i/15; bmesh.ops.create_uvsphere(s,u_segments=10,v_segments=8,radius=.12+.03*math.sin(i*2.1),matrix=Matrix.Translation((x-.15-1.75*t,y,z+1.05+.15*t+.05)))
    else:
        g=[[s.verts.new((x-.06-(1.9*(1-v))*u,y+.28*math.sin(math.pi*u)*(1-v)+.01,z+1.1+(h-1.3)*v+.1*u*(1-v))) for v in [j/10 for j in range(11)]] for u in [i/8 for i in range(9)]]
        for i in range(8):
            for j in range(10): s.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]))
        t=[[s.verts.new((x+.08+(2.0*(1-v))*u,y+.2*math.sin(math.pi*u)*(1-v)+.01,z+.35+(h-1.0)*v*(1-.0*u))) for v in [j/10 for j in range(11)]] for u in [i/6 for i in range(7)]]
        for i in range(6):
            for j in range(10): s.faces.new((t[i][j],t[i+1][j],t[i+1][j+1],t[i][j+1]))
    obj('sail',s,sail,True)
T=lambda x,y,z,r=0:Matrix.Translation((x,y,z))@Matrix.Rotation(r,4,'Z')
hull(5.4,1.9,1.05,T(-7.3,-1.35,SEA-.42,.02),'green'); mast(-6.9,-1.35,SEA-.2,6.3,'cream')
hull(4.6,1.7,.95,T(4.4,-1.3,SEA-.38,math.pi-.03),'coral'); mast(4.0,-1.3,SEA-.2,5.6,'cream')
hull(5.2,1.9,1.05,T(14.6,-1.35,SEA-.42,.0),'teal'); 
for x,y,c,sl,h,r in ((-7.5,25,'white','cream',7.0,.3),(3.2,38,'coral','white',7.6,-.2),(8.6,20,'blue','stripe',6.4,.15),(-1.8,70,'white','white',8,.1)): hull(5.6,2,1.1,T(x,y,SEA-.4,r),c); mast(x+.3,y,SEA-.2,h,sl,False)
UB=(6.35,3.75); hull(3.9,1.5,.72,Matrix.Translation((*UB,1.06))@Matrix.Rotation(.10,4,'Z')@Matrix.Rotation(math.pi+.06,4,'X'),'blue','deck','white')
bm=bmesh.new()
for dx in (-1.1,1.0):
    for q in (-.55,.55): rod(bm,(UB[0]+dx-.18,UB[1]+q,0),(UB[0]+dx,UB[1]+q*.8,.36),.035); rod(bm,(UB[0]+dx+.18,UB[1]+q,0),(UB[0]+dx,UB[1]+q*.8,.36),.035)
    rod(bm,(UB[0]+dx,UB[1]-.7,.36),(UB[0]+dx,UB[1]+.7,.36),.045)
obj('trestle',bm,'wood',True); bm=bmesh.new(); lathe(bm,[(.13,0),(.14,.26),(.125,.26),(.12,.05)],5.0,2.75,0,18); obj('paintpot',bm,'grey',True)
# ---------- plants, ivy, distant land ----------
po=bmesh.new(); lf=bmesh.new(); fl=bmesh.new()
for x,y,s in ((12.05,4.2,.62),(14.1,4.25,.55),(16.0,4.2,.7),(-14.95,4.2,.8),(-18.4,4.2,.8)): plant(po,lf,x,y,0,s,fl)
for i in range(150): x=random.uniform(14.4,15.6); leaf(fl if random.random()<.4 else lf,Vector((x,HY-.12+random.uniform(-.1,.05),1.02+random.uniform(0,.22))),rv()+Vector((0,-1,.2)),Vector((0,0,1)),.14,.05)
def climb(x,y,z,n,dx=0):
    p=Vector((x,y,z))
    for i in range(n):
        p+=Vector((dx+random.gauss(0,.05),0,-.06+random.gauss(0,.02)))
        for k in range(3): leaf(lf,p+rv(.06)+Vector((0,-.05,0)),rv()+Vector((0,-.6,-.8)),rv(),random.uniform(.12,.2),random.uniform(.04,.06))
for i in range(26): climb(random.uniform(15.6,16.4),HY-.02,random.uniform(2.2,3.9),random.randint(12,46),random.uniform(-.02,.0))
for i in range(24): climb(random.uniform(-19.8,-17.2),4.98,random.uniform(4.6,6.6),random.randint(10,50))
for i in range(16): climb(random.uniform(-8,11),6.0,.95,random.randint(3,9))
obj('pots',po,'pot',True); obj('leaves',lf,'leaf'); obj('flowers',fl,'flower')
def hazy(col): 
    def f(nt,p): nt.nodes.remove(p); e=N(nt,'ShaderNodeEmission'); e.inputs[0].default_value=lin(col); e.inputs[1].default_value=1; nt.links.new(e.outputs[0],[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0])
    return mat('haze'+col,f)
for y,col,amp,x0,x1,sd in ((900,'#b7c4c0',62,-760,-60,3),(700,'#93aeb0',40,120,900,5),(1300,'#ccd0c4',52,-300,700,9)):
    rnd=random.Random(sd); ph=[rnd.uniform(0,6) for _ in range(6)]; pts=[]
    for i in range(121): u=i/120; e=math.sin(math.pi*u)**.6; h=sum(math.sin(u*(5+7*k)+ph[k])/(1.5+k) for k in range(6)); pts.append((x0+(x1-x0)*u,SEA+max(0,amp*e*(.55+.3*h))))
    bm=bmesh.new(); slab(bm,Polygon([(x0,SEA-1)]+pts+[(x1,SEA-1)]).buffer(0),y,y+5,lambda u,v,t:(u,t,v)); obj('land',bm,hazy(col))
# ---------- light ----------
s=light('sun','SUN',(0,0,20),7.0,'#ffd29a',direction=SUN); s.data.angle=.011
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputWorld'); b=nt.nodes.new('ShaderNodeBackground'); nt.links.new(b.outputs[0],o.inputs[0])
tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); sky=ramp(nt,sp.outputs[2],[(0,'#ffe3b8'),(.035,'#f6e0c0'),(.10,'#b9d6d2'),(.30,'#7db4c6'),(.8,'#4a8db0')])
mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(5,5,34); nt.links.new(tc.outputs['Generated'],mp.inputs['Vector']); cl=ramp(nt,noise(nt,1.15,7,.56,mp.outputs[0]),[(.50,'#000000'),(.66,'#ffffff')]); nt.links.new(mixc(nt,cl,sky,mixc(nt,.5,sky,lin('#fff3dc'),'SCREEN')),b.inputs[0]); b.inputs[1].default_value=1.15
hidden(light('fill','AREA',(0,-24,14),1500,'#ffe6c8',(40,6),(0,1,-.4)))
finish('harbour',CAM,TGT,VFOV,RES,SUN,40,grid=(-20,0,17.2,6,.1,lambda x,y:0.0),bounces=5)
