"""Market street at dusk: a long picture with a dark passage and a flooded end. usage: python3 market.py <preview|final|depth|sun|light|albedo>"""
from lib import *
CAM=(0,-26,8.0); TGT=(0,3,2.85); VFOV=22.5; RES=(3240,1080); SUN=(.50,.55,-.70); LOW=-.50; WET=-.20
for k,a in dict(ochre=('#c9a468','#dcbb82','#ead09c'),white=('#d8cfbd','#e9e2d2','#f5efe2'),rose=('#c98d78','#dba490','#e8baa6'),sage=('#9aa88c','#b1bea2','#c5cfb6')).items(): M[k]=stone(k,*a,.88,scale=1.1,bs=.25)
M['cob']=stone('cob','#7d7468','#9a8f80','#b3a896',.38,True); M['block']=stone('block','#a99b83','#cbbd9f','#e0d5bd',.8,True)
M['slate']=islandmat('slate',['#3f5a66','#4e6d78','#5e7d86','#38505c'],.6); M['terra']=islandmat('terra',['#a8512f','#bd6238','#c9764a','#97482b'],.75)
for k,v in dict(teal='#1f6270',coral='#d9583e',cream='#efe6d3',blue='#2f6fa3',green='#3f7a5a',rope='#c9b184',plum='#5b3a55',sail='#e6dcc4').items(): M[k]=plain(k,v,.6,0,.25)
M['deck']=islandmat('deck',['#9a6b41','#87592f','#a97c50','#7a4e2a'],.7); M['flower']=islandmat('flower',['#ef6a4c','#ff8f6b','#f7c7a8','#e9c04f'],.6); M['oak']=plain('oak','#5d3b24',.6,0,.5,bs=.3)
M['paper']=islandmat('paperl',['#e8c98a','#e2795a','#efe6d3','#7fb0a8'],.8); M['fruit']=islandmat('fruit',['#e2573c','#e9a13b','#8fae45','#c9402f'],.45); M['bread']=islandmat('bread',['#c98a45','#b87434','#dba25c'],.7)
def lit(name,col,s):
    def f(nt,p):
        nt.nodes.remove(p); e=N(nt,'ShaderNodeEmission'); o=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; c=mixc(nt,ramp(nt,noise(nt,1.7,3),[(.35,'#7a4a22'),(.6,'#ffffff')]),lin('#000000'),lin(col),'MIX'); nt.links.new(mixc(nt,.7,lin(col),c),e.inputs[0]); e.inputs[1].default_value=s; nt.links.new(e.outputs[0],o.inputs[0])
    return mat(name,f)
M['lit']=lit('lit','#ffb865',2.6); M['dim']=lit('dim','#ff9f4d',.9); M['bulb']=plain('bulb','#ffc880',.4,0,0,7); M['pane']=plain('panen','#33505f',.08,0,.4); M['glassoff']=plain('glassoff','#b9c0b4',.15,0,.1); M['black']=plain('blk','#16181c',.9)
def sea(nt,p): col=ramp(nt,noise(nt,.5,4),[(.3,'#0b3f4a'),(.6,'#14616a')]); nt.links.new(col,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.05; p.inputs['IOR'].default_value=1.33; bump(nt,p,noise(nt,2.2,2),.12,.05)
M['sea']=mat('sea',sea)
def stripes(nt,p):
    g=N(nt,'ShaderNodeNewGeometry'); sp=N(nt,'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'],sp.inputs[0]); s=N(nt,'ShaderNodeMath',operation='MULTIPLY'); s.inputs[1].default_value=1.7; m=N(nt,'ShaderNodeMath',operation='FRACT'); nt.links.new(sp.outputs[0],s.inputs[0]); nt.links.new(s.outputs[0],m.inputs[0]); r=ramp(nt,m.outputs[0],[(0,'#1f6270'),(.5,'#efe6d3')]); r.node.color_ramp.interpolation='CONSTANT'; nt.links.new(r,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.9
M['stripe']=mat('stripe',stripes)
# ---------- ground ----------
bm=bmesh.new()
def cobbles(x0,x1,y0,y1,z,s=.42):
    nx=round((x1-x0)/s); ny=round((y1-y0)/(s*.8)); dx=(x1-x0)/nx; dy=(y1-y0)/ny
    for j in range(ny):
        o=dx/2 if j%2 else 0
        for i in range(nx+1):
            a=max(x0,x0+i*dx-o); b=min(x1,x0+(i+1)*dx-o)
            if b-a>.06: addbox(bm,a+.012,b-.012,y0+j*dy+.012,y0+(j+1)*dy-.012,z-.12,z+random.uniform(-.012,.012),tilt=random.uniform(-.02,.02))
cobbles(-22,10.6,-6.4,5.3,0); cobbles(11.5,22,-6.4,5.3,LOW); cobbles(-1.5,1.15,5.3,11.5,0); obj('cob',bm,'cob',bev=.03)
bm=bmesh.new(); addbox(bm,-22,11.5,-6.6,13,-1.2,-.08); addbox(bm,10.4,22,-6.6,13,-1.6,LOW-.08); obj('core',bm,'block'); bm=bmesh.new()
for i in range(3):
    y=-6.4
    while y<5.3: w=min(random.uniform(.9,1.5),5.3-y); addbox(bm,10.6+.3*i,11.6,y+.006,y+w-.006,-.17*(i+1)-.15,-.17*i-(.0 if i else -.004)-.17*(1 if i else 0)*0,0); y+=w
obj('steps',bm,'block',bev=.02); bm=bmesh.new(); addbox(bm,11.02,22,-6.4,60,WET-.001,WET); obj('water',bm,'sea')
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=1,matrix=Matrix.Translation((0,1009,-1.4))@Matrix.Diagonal((3000,1000,1,1))); obj('sea',bm,'sea')
# ---------- houses ----------
Y=5.3
def house(x0,x1,h,rh,wallm,roofm,trimm,doors,wins,shut=None,timber=False,chim=None,dep=4.6,yf=Y):
    W=box(x0,-.7,x1,h)
    for cx,w,ht,_,_ in doors: W=W.difference(box(cx-w/2,-.8,cx+w/2,ht))
    for cx,z0,w,ht,_ in wins: W=W.difference(box(cx-w/2,z0,cx+w/2,z0+ht))
    bm=bmesh.new(); slab(bm,W,yf,yf+.3,lambda u,v,t:(u,t,v)); G=Polygon([(yf+.03,-.7),(yf+dep,-.7),(yf+dep,h),(yf+dep/2,h+rh-.1),(yf+.03,h)]); slab(bm,G,x0+.012,x0+.25,lambda u,v,t:(t,u,v)); slab(bm,G,x1-.25,x1-.012,lambda u,v,t:(t,u,v))
    if chim: addbox(bm,chim-.3,chim+.3,yf+dep*.62,yf+dep*.62+.6,h,h+rh+.7)
    obj('house',bm,wallm,bev=.025); bm=bmesh.new(); addbox(bm,x0+.3,x1-.3,yf+.75,yf+dep-.1,-.6,h); obj('in',bm,'black'); t=bmesh.new(); pn={}
    for cx,w,ht,dm,l in doors:
        d=bmesh.new(); n=5
        for i in range(n): addbox(d,cx-w/2+i*w/n+.006,cx-w/2+(i+1)*w/n-.006,yf+.10,yf+.17,.02,ht)
        obj('door',d,dm,bev=.012); addbox(t,cx-w/2-.13,cx-w/2,yf-.05,yf+.2,0,ht+.12); addbox(t,cx+w/2,cx+w/2+.13,yf-.05,yf+.2,0,ht+.12); addbox(t,cx-w/2-.18,cx+w/2+.18,yf-.09,yf+.2,ht,ht+.16); addbox(t,cx-w/2-.15,cx+w/2+.15,yf-.42,yf+.1,-.1,.09); k=bmesh.new(); ball(k,.04,Vector((cx+w*.34,yf+.06,1.0)),12); obj('knob',k,'brass',True)
    b=bmesh.new(); s=bmesh.new()
    for cx,z0,w,ht,mt in wins:
        p=pn.setdefault(mt,bmesh.new()); addbox(p,cx-w/2,cx+w/2,yf+.2,yf+.215,z0,z0+ht); nx=max(1,round(w/.45)); nz=max(1,round(ht/.5))
        for i in range(nx+1): x=cx-w/2+w*i/nx; addbox(b,x-.018,x+.018,yf+.14,yf+.19,z0,z0+ht)
        for i in range(nz+1): z=z0+ht*i/nz; addbox(b,cx-w/2,cx+w/2,yf+.14,yf+.19,z-.018,z+.018)
        addbox(t,cx-w/2-.09,cx+w/2+.09,yf-.1,yf+.15,z0-.1,z0); addbox(t,cx-w/2-.07,cx+w/2+.07,yf-.04,yf+.1,z0+ht,z0+ht+.09)
        if shut and w<1.4:
            for q in (-1,1):
                a=cx+q*(w/2+.24)
                for i in range(3): addbox(s,a-.2+i*.134,a-.2+(i+1)*.134-.006,yf-.05,yf-.005,z0,z0+ht)
                for z in (z0+.15,z0+ht-.15): addbox(s,a-.2,a+.2,yf-.07,yf-.04,z-.04,z+.04)
        if mt!='pane' and w>.7: l=light('winl','AREA',(cx,yf-.05,z0+ht/2),(16 if mt=='lit' else 5)*w*ht,'#ffb060',(w,ht),(0,-1,-.45)); hidden(l)
    for mt,p in pn.items(): obj('pane',p,mt)
    obj('bars',b,'oak'); obj('trim',t,trimm,bev=.015); obj('shutters',s,shut or 'teal',bev=.008)
    if timber:
        o=bmesh.new()
        for z in (h*.52,h-.12,): addbox(o,x0,x1,yf-.05,yf+.02,z-.09,z+.09)
        for x in (x0+.1,x1-.1,(x0+x1)/2): addbox(o,x-.09,x+.09,yf-.045,yf+.02,h*.52,h)
        for x,q in ((x0+.2,1),((x0+x1)/2-.1,-1)): slab(o,Polygon([(x,h*.55),(x+q*.14,h*.55),(x+q*.95,h-.2),(x+q*.81,h-.2)]),yf-.04,yf+.02,lambda u,v,t:(u,t,v))
        obj('timber',o,'oak',bev=.012)
    rm=bmesh.new(); L=math.hypot(dep/2+.3,rh*(dep/2+.3)/(dep/2)); n=int(L/.21); an=math.atan2(rh,dep/2); sz=.27
    for j in range(n):
        x=x0-.16-(sz/2 if j%2 else 0); u=j*.21-.0
        while x<x1+.16:
            a,b_=max(x,x0-.16),min(x+sz,x1+.16); x+=sz
            if b_-a>.05: bmesh.ops.create_cube(rm,size=1,matrix=Matrix.Translation(((a+b_)/2,yf-.3+math.cos(an)*(u+.12),h-.3*rh/(dep/2)+math.sin(an)*(u+.12)+.10+random.uniform(-.006,.006)))@Matrix.Rotation(an-.06,4,'X')@Matrix.Diagonal((b_-a-.012,.33,.035,1)))
    addbox(rm,x0-.16,x1+.16,yf+dep/2-.13,yf+dep/2+.13,h+rh-.02,h+rh+.12); obj('roof',rm,roofm,bev=.006); g=bmesh.new(); addbox(g,x0-.1,x1+.1,yf-.34,yf-.2,h-.38,h-.28); obj('gutter',g,'dark')
house(-15.6,-11.1,4.9,2.5,'ochre','terra','trim',[(-14.6,.98,2.15,'teal',0)],[(-12.7,.85,1.9,1.35,'lit'),(-14.55,3.1,.8,1.1,'dim'),(-12.3,3.1,.8,1.1,'pane')],'teal',chim=-12.2)
house(-11.0,-6.7,5.3,2.7,'white','slate','oak',[(-9.9,.98,2.15,'coral',0)],[(-8.0,.95,1.5,1.25,'lit'),(-9.85,3.35,.85,1.1,'lit'),(-7.95,3.35,.85,1.1,'lit')],None,True,chim=-7.6)
house(-6.6,-1.75,4.6,2.4,'sage','terra','trim',[(-5.75,1.0,2.15,'plum',0)],[(-3.35,.95,2.3,1.35,'lit'),(-5.6,3.0,.8,1.05,'pane'),(-3.4,3.0,.8,1.05,'dim')],'plum')
house(1.35,5.9,5.2,2.5,'rose','slate','trim',[(2.5,1.0,2.15,'green',0)],[(4.45,1.0,1.05,1.25,'pane'),(4.45,3.25,.85,1.15,'dim')],'green',chim=5.1)
house(6.0,10.4,4.5,2.6,'white','terra','oak',[(9.3,1.05,2.15,'blue',0)],[(7.45,.95,1.7,1.25,'dim'),(7.0,3.0,.8,1.0,'pane'),(9.2,3.0,.8,1.0,'dim')],None,True)
house(12.1,17.6,4.6,2.4,'block','slate','oak',[(13.3,1.8,2.3,'wood2',0)],[(16.2,.9,1.0,1.1,'pane'),(13.3,3.1,.9,1.0,'dim'),(16.1,3.1,.9,1.0,'pane')],'blue')
# passage through to the back yard
bm=bmesh.new(); A=box(-1.75,-.2,1.35,5.0).difference(arch(-.2,1.05,-.3,2.1)); slab(bm,A,Y+.02,Y+.5,lambda u,v,t:(u,t,v)); addbox(bm,-1.74,-1.45,Y+.4,12,-.2,5); addbox(bm,1.05,1.34,Y+.4,12,-.2,5); addbox(bm,-1.75,1.35,11.6,12,-.2,5.4); addbox(bm,-1.75,1.35,Y+.4,8.2,3.35,3.6); obj('passage',bm,'block',bev=.02)
bm=bmesh.new(); slab(bm,arch(-.2,1.25,-.02,2.1).difference(arch(-.2,1.03,-.1,2.1)),Y-.1,Y+.52,lambda u,v,t:(u,t,v)); addbox(bm,-1.9,1.5,Y-.12,Y+.6,5.0,5.2); obj('parch',bm,'trim',bev=.025)
# ---------- shop fronts ----------
bm=bmesh.new(); f=lambda i,j:(-5.05+3.5*i/40,Y-.02-1.35*j/6,3.02-.62*(j/6)-.05*math.sin(math.pi*((i/40*3.5*.85)%1))*(j/6)); a=[[bm.verts.new(f(i,j)) for j in range(7)] for i in range(41)]
for i in range(40):
    for j in range(6): bm.faces.new((a[i][j],a[i][j+1],a[i+1][j+1],a[i+1][j]))
    p,q=a[i][6].co,a[i+1][6].co; d=lambda k:.16+.07*abs(math.sin(math.pi*k/40*3.5*1.7)); bm.faces.new([bm.verts.new(v) for v in (p,q,q-Vector((0,0,d(i+1))),p-Vector((0,0,d(i))))])
obj('awning',bm,'stripe'); bm=bmesh.new(); ir=bmesh.new(); br=bmesh.new()
for x in (-5.0,-1.62): rod(bm,(x,Y-1.33,0),(x,Y-1.33,2.38),.045)
addbox(bm,-4.75,-1.95,Y-.95,Y-.25,.74,.82); [addbox(bm,x-.05,x+.05,Y-.9,Y-.3,0,.75) for x in (-4.6,-3.35,-2.1)]; addbox(bm,-4.7,-2.0,Y-.92,Y-.28,.25,.3)
obj('counter',bm,'oak',bev=.012); bt=bmesh.new()
for i,x in enumerate((-4.5,-4.18)):                                       # sea boots on the counter
    lathe(bt,[(.075,.0),(.075,.05),(.06,.12),(.062,.34),(.072,.42)],x,Y-.6,.82,16); addbox(bt,x-.055,x+.055,Y-.82,Y-.6,.82,.90)
obj('boots',bt,'black',True)
def lantern(x,y,z,s,on,b=br): 
    lathe(b,[(.10*s,0),(.10*s,.03*s),(.07*s,.05*s)],x,y,z,10); lathe(b,[(.10*s,.25*s),(.06*s,.32*s),(.02*s,.35*s)],x,y,z,10); torus(b,.05*s,.007*s,Matrix.Translation((x,y,z+.39*s))@Matrix.Rotation(math.pi/2,4,'X'),16,5); [rod(b,(x+.085*s*math.cos(q),y+.085*s*math.sin(q),z+.04*s),(x+.085*s*math.cos(q),y+.085*s*math.sin(q),z+.26*s),.006*s,5) for q in (0,1.57,3.14,4.71)]; g=bmesh.new(); lathe(g,[(.06*s,.05*s),(.072*s,.15*s),(.05*s,.25*s)],x,y,z,12); obj('lglass',g,'bulb' if on else 'glassoff',True)
for x,on in ((-3.75,1),(-3.35,0),(-2.98,0)): lantern(x,Y-.6,.82,.95,on)
for x,on in ((-4.6,1),(-3.9,0),(-2.7,0),(-2.05,1)): lantern(x,Y-1.2,1.98,.8,on)
rp=bmesh.new(); [torus(rp,.16-.01*k,.02,Matrix.Translation((-2.35,Y-.6,.84+.035*k)),24,6) for k in range(4)]; obj('rope',rp,'rope',True)
for x in (-4.6,-2.05): light('sl','POINT',(x,Y-1.45,1.95),16,'#ffb060').data.shadow_soft_size=.06
light('sl2','POINT',(-3.75,Y-.95,1.15),8,'#ffb060').data.shadow_soft_size=.05
tb=bmesh.new(); bd=bmesh.new(); addbox(tb,-13.7,-11.7,Y-.75,Y-.2,.70,.77); [addbox(tb,x-.04,x+.04,Y-.7,Y-.25,0,.7) for x in (-13.6,-11.8)]; obj('btable',tb,'oak',bev=.01)      # the baker's table
for i in range(16): x=-13.5+(i%8)*.23; y=Y-.62+(i//8)*.24; bmesh.ops.create_uvsphere(bd,u_segments=12,v_segments=8,radius=1,matrix=Matrix.Translation((x,y,.83))@Matrix.Rotation(random.uniform(-.4,.4),4,'Z')@Matrix.Diagonal((.10,.075,.065,1)))
obj('bread',bd,'bread',True)
sg=bmesh.new(); sr=bmesh.new()
for x,z in ((-11.35,3.0),(-1.95,3.55),(8.55,2.95)): rod(ir,(x,Y,z),(x,Y-.85,z),.022); rod(ir,(x,Y,z+.35),(x,Y-.6,z),.014)
slab(sg,box(Y-.82,2.35,Y-.18,2.85).buffer(.06),-11.385,-11.315,lambda u,v,t:(t,u,v)); slab(sg,Point(Y-.5,3.1).buffer(.33,20),-1.985,-1.915,lambda u,v,t:(t,u,v)); slab(sg,Point(Y-.5,2.5).buffer(.33,20),8.515,8.585,lambda u,v,t:(t,u,v)); obj('signs',sg,'oak',bev=.012)
obj('irons',ir,'dark',True)
# ---------- street lamps: unlit here, lit live by the player ----------
LAMPS=[(-10.95,4.55,0),(6.0,4.5,0),(-.2,10.7,0),(14.9,4.3,LOW)]; bm=bmesh.new(); gl=bmesh.new()
for x,y,z in LAMPS:
    lathe(bm,[(.2,0),(.2,.1),(.13,.16),(.13,.45),(.08,.55),(.05,.7),(.045,2.55),(.09,2.6),(.09,2.66),(.04,2.7)],x,y,z,16); lathe(bm,[(.23,3.16),(.16,3.3),(.05,3.38),(.03,3.48)],x,y,z,6); lathe(bm,[(.1,2.7),(.14,2.74)],x,y,z,6); lathe(gl,[(.13,2.74),(.2,3.14),(.19,3.15)],x,y,z,6)
    for i in range(6): q=2*math.pi*i/6; rod(bm,(x+.135*math.cos(q),y+.135*math.sin(q),z+2.73),(x+.21*math.cos(q),y+.21*math.sin(q),z+3.17),.012,6)
    rod(bm,(x-.28,y,z+2.52),(x+.28,y,z+2.52),.018,8)
obj('lamps',bm,'dark',True); obj('lampglass',gl,'glassoff')
# ---------- fountain, carts, crates, boat ----------
F=(2.7,1.5); bm=bmesh.new(); lathe(bm,[(1.12,0),(1.12,.12),(1.0,.16),(.98,.5),(1.08,.55),(1.08,.64),(.92,.64),(.90,.36),(.2,.36),(.17,.95),(.2,1.0),(.52,1.14),(.56,1.2),(.5,1.2),(.12,1.12),(.1,1.5),(.14,1.55)],F[0],F[1],0,40); o=obj('fountain',bm,'col',True); e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=.7
bm=bmesh.new(); lathe(bm,[(.91,.50),(.9,.505)],F[0],F[1],0,36); obj('fw',bm,'sea'); bm=bmesh.new(); [torus(bm,.27,.014,Matrix.Translation((F[0],F[1],1.86))@Matrix.Rotation(q,4,'X')@Matrix.Rotation(q2,4,'Y'),40,8) for q,q2 in ((1.57,0),(.6,.4),(.2,-.5))]; ball(bm,.07,Vector((F[0],F[1],1.86)),16); rod(bm,(F[0],F[1],1.5),(F[0],F[1],1.62),.03); obj('ftop',bm,'brass',True)
def cart(x,y,m,fill,z=0):
    b=bmesh.new(); addbox(b,x-.95,x+.95,y-.5,y+.5,z+.62,z+.68); [addbox(b,x-.95,x+.95,y+s*.5-.025,y+s*.5+.025,z+.62,z+.9) for s in (-1,1)]; [addbox(b,x+s*.95-.025,x+s*.95+.025,y-.5,y+.5,z+.62,z+.9) for s in (-1,1)]; [rod(b,(x+.95,y+s*.35,z+.66),(x+1.75,y+s*.3,z+.85),.03) for s in (-1,1)]; rod(b,(x+.7,y-.4,z),(x+.7,y-.4,z+.62),.035); obj('cart',b,m,bev=.008); w=bmesh.new()
    for s in (-1,1):
        c=Vector((x-.25,y+s*.6,z+.42)); torus(w,.40,.035,Matrix.Translation(c)@Matrix.Rotation(math.pi/2,4,'X'),36,8); [rod(w,c,c+Vector((.4*math.cos(q),0,.4*math.sin(q))),.018,6) for q in [math.pi*i/4 for i in range(8)]]
    obj('wheel',w,'oak',True); fb=bmesh.new()
    for i in range(70): ball(fb,.075,Vector((x+random.uniform(-.85,.85),y+random.uniform(-.4,.4),z+.76+random.uniform(0,.16))),10)
    obj('goods',fb,fill,True)
cart(-14.4,1.3,'green','fruit'); bm=bmesh.new(); hp=bmesh.new(); bb=bmesh.new()
for a in ((-6.9,4.55,.6,0,.1),(-9.0,1.0,.7,0,.2),(-8.3,1.15,.52,0,-.3),(-8.95,1.05,.45,.7,.5),(10.1,4.5,.6,0,.1),(-.75,8.9,.6,0,.3),(.6,9.6,.7,0,-.1),(17.2,3.9,.7,LOW+.1,.2)): crate(bm,*a)
for x,y,z,s in ((9.7,1.2,0,1),(10.0,4.0,.0,.0001),(8.95,1.05,0,.9),(12.6,3.9,LOW,1),(3.35,4.75,0,.9)): barrel(bb,hp,x,y,z,s)
bw=bmesh.new(); obj('crates',bm,'wood',bev=.01); obj('barrels',bb,'deck',True); obj('hoops',hp,'dark',True)
b=bmesh.new(); nn=24; k=12; mt=Matrix.Translation((16.0,1.5,WET-.12))@Matrix.Rotation(.12,4,'Z')
def P(t,u,s=1): 
    hb=.72*(1-max(0,(t-.35)/.65)**2.4)*(.8+.2*min(1,t/.3)); top=.55*(1+.6*max(0,t-.45)**1.5); a=u*math.pi/2; return mt@Vector((3.4*(t-.5)*(1 if s==1 else .97),hb*s*(abs(math.sin(a))**.75)*(1 if u>=0 else -1),top*(1-abs(math.cos(a))**.8)+(1-s)*.25))
for s,m in ((1,'coral'),(.93,'deck')):
    b=bmesh.new(); vs=[[b.verts.new(P(i/nn,j/k*2-1,s)) for j in range(k+1)] for i in range(nn+1)]
    for i in range(nn):
        for j in range(k): b.faces.new((vs[i][j],vs[i+1][j],vs[i+1][j+1],vs[i][j+1]))
    b.faces.new([vs[0][j] for j in range(k+1)]); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-4); obj('hull',b,m,True)
b=bmesh.new(); [rod(b,P(i/nn,u,.97),P((i+1)/nn,u,.97),.03,8) for u in (-1,1) for i in range(nn)]; obj('rim',b,'cream',True)
# ---------- paper lanterns on strings, washing, plants ----------
st=bmesh.new(); pl=bmesh.new(); lb=bmesh.new(); post=bmesh.new()
for x in (-16.6,-5.3): rod(post,(x,.35,0),(x,.35,4.3),.05); lathe(post,[(.14,0),(.14,.12),(.07,.2)],x,.35,0,12)
obj('posts',post,'oak',True)
for (a,b_,n) in (((-16.6,.35,4.2),(-11.0,5.2,4.6),7),((-5.3,.35,4.2),(-11.0,5.2,4.6),8),((-5.3,.35,4.2),(-1.7,5.2,4.4),5)):
    A_,B_=Vector(a),Vector(b_); q=lambda t:A_.lerp(B_,t)-Vector((0,0,.55*4*t*(1-t))); [rod(st,q(i/16),q((i+1)/16),.010,5) for i in range(16)]
    for i in range(n):
        p=q((i+.7)/(n+.4)); on=(i%3==0); c=lb if on else pl; bmesh.ops.create_uvsphere(c,u_segments=14,v_segments=8,radius=1,matrix=Matrix.Translation(p-Vector((0,0,.2)))@Matrix.Diagonal((.13,.13,.16,1)))
        if on: light('pl','POINT',p-Vector((0,0,.45)),5,'#ffb868').data.shadow_soft_size=.12
obj('strings',st,'dark'); obj('paper',pl,'paper',True); obj('paperon',lb,plain('paperon','#ffbf78',.6,0,0,3.2),True)
w=bmesh.new(); A_,B_=Vector((-1.6,Y+.1,4.35)),Vector((1.3,Y+.1,4.3)); [rod(w,A_.lerp(B_,i/10)-Vector((0,0,.9*(i/10)*(1-i/10))),A_.lerp(B_,(i+1)/10)-Vector((0,0,.9*((i+1)/10)*(1-(i+1)/10))),.008,5) for i in range(10)]; obj('line',w,'dark')
for i,(m,wd,h) in enumerate((('cream',.5,.7),('coral',.36,.5),('teal',.5,.6),('cream',.3,.45))):
    c=bmesh.new(); x=-1.15+i*.62; z=4.12-(.1 if i in (1,2) else 0); vs=[[c.verts.new((x+wd*(a/6-.5),Y+.08+.03*math.sin(a*1.4+b*.6),z-h*b/6)) for b in range(7)] for a in range(7)]; [c.faces.new((vs[a][b],vs[a+1][b],vs[a+1][b+1],vs[a][b+1])) for a in range(6) for b in range(6)]; obj('wash',c,m,True)
po=bmesh.new(); lf=bmesh.new(); fl=bmesh.new()
for x,y,s in ((-15.4,4.9,.6),(-10.55+.05,4.95,.45),(-8.95,4.9,.6),(1.75,4.85,.6),(3.4,4.9,.0001),(5.55,4.9,.55),(8.5,4.9,.6)): 
    if s>.01: plant(po,lf,x,y,0,s,fl)
def climb(x,z,n,y=Y-.02,dx=0):
    p=Vector((x,y,z))
    for i in range(n):
        p+=Vector((dx+random.gauss(0,.05),0,-.06+random.gauss(0,.02))); [leaf(lf,p+rv(.06)+Vector((0,-.05,0)),rv()+Vector((0,-.6,-.8)),rv(),random.uniform(.12,.2),random.uniform(.04,.06)) for k in range(3)]
for i in range(26): climb(random.uniform(1.4,2.6),random.uniform(3.6,5.0),random.randint(10,44))
for i in range(16): climb(random.uniform(-15.5,-14.9),random.uniform(3.6,4.7),random.randint(10,50))
for i in range(18): climb(random.uniform(9.8,10.35),random.uniform(3.0,4.3),random.randint(10,34))
for cx,z0 in ((-9.85,3.35),(-7.95,3.35),(-12.3,3.1),(4.45,3.25)):
    for i in range(80): leaf(fl if random.random()<.4 else lf,Vector((cx+random.uniform(-.45,.45),Y-.13+random.uniform(-.08,.04),z0+random.uniform(0,.2))),rv()+Vector((0,-1,.2)),Vector((0,0,1)),.13,.05)
obj('pots',po,'pot',True); obj('leaves',lf,'leaf'); obj('flowers',fl,'flower')
# end of the street on both sides: a low wall, the sea behind
bm=bmesh.new(); addbox(bm,-22,-15.75,6.6,7.0,-.3,.8); addbox(bm,17.7,22,7,7.4,-1,.7); obj('lowwall',bm,'block',bev=.03)
def hazy(col):
    def f(nt,p): nt.nodes.remove(p); e=N(nt,'ShaderNodeEmission'); e.inputs[0].default_value=lin(col); nt.links.new(e.outputs[0],[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]); e.inputs[1].default_value=.5
    return mat('h'+col,f)
rnd=random.Random(3); pts=[(-900+1800*i/120,-2+max(0,46*(.5+.3*math.sin(i*.13)+.2*math.sin(i*.31+1)))) for i in range(121)]; bm=bmesh.new(); slab(bm,Polygon([(-900,-3)]+pts+[(900,-3)]).buffer(0),700,705,lambda u,v,t:(u,t,v)); obj('land',bm,hazy('#3d5a78'))
# ---------- dusk light ----------
s=light('sun','SUN',(0,0,20),.55,'#a9c4ff',direction=SUN); s.data.angle=.03
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputWorld'); b=nt.nodes.new('ShaderNodeBackground'); nt.links.new(b.outputs[0],o.inputs[0]); tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sp.inputs[0])
nt.links.new(ramp(nt,sp.outputs[2],[(0,'#f0a878'),(.03,'#c98f92'),(.09,'#6f7fa8'),(.25,'#34558c'),(.8,'#1d3566')]),b.inputs[0]); b.inputs[1].default_value=.50
hidden(light('fill','AREA',(0,-22,13),520,'#8fa8e0',(40,6),(0,1,-.45)))
finish('market',CAM,TGT,VFOV,RES,SUN,44,grid=(-18,0,18,12,.12,lambda x,y:(LOW if x>11.5 else 0)),bounces=5)
