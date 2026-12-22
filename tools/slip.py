"""The slipway before dawn: a landing stage, a flooded gap, and the lighthouse on its rock. usage: python3 slip.py <mode>"""
from lib import *
CAM=(0,-24,8.4); TGT=(0,3,2.75); VFOV=23.0; RES=(2430,1080); SUN=(-.55,.45,-.50); WET=-.35
M['quay']=stone('quay','#8f8676','#aca28d','#c4b99f',.6,True); M['rock']=stone('rock','#5f6058','#7d7b6c','#97917d',.8,scale=1.3,bs=.9); M['white']=stone('whitew','#d9d2c4','#ece6d9','#f7f2e7',.8,scale=1.0,bs=.2); M['deck']=islandmat('deck',['#8a6340','#775233','#9c744b','#6a4a2f'],.6)
for k,v in dict(coral='#d9583e',cream='#efe6d3',yellow='#dd9f2e',teal='#2b8a8a',rope='#c9b184',green='#3f7a5a').items(): M[k]=plain(k,v,.6,0,.25)
M['glow']=plain('glow','#ffc880',.4,0,0,7); M['off']=plain('off','#aeb6aa',.12,0,.1)
def sea(nt,p): col=ramp(nt,noise(nt,.3,4),[(.3,'#123f55'),(.6,'#1d6676')]); nt.links.new(col,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.05; p.inputs['IOR'].default_value=1.33; bump(nt,p,noise(nt,1.8,2),.10,.05)
M['sea']=mat('sea',sea)
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=1,matrix=Matrix.Translation((0,980,WET))@Matrix.Diagonal((3000,1000,1,1))); obj('sea',bm,'sea')
# ---------- landing stage: stone, with a ramp running down into the water ----------
bm=bmesh.new(); y=-1.2
while y<5.4:
    x=-14
    while x<-3.05: w=min(random.uniform(.8,1.3),-3.05-x); addbox(bm,x+.008,x+w-.008,y+.008,y+.73,-.3,random.uniform(-.01,.01),tilt=random.uniform(-.005,.005)); x+=w
    y+=.74
for r in range(4):
    x=-14
    while x<-3.05: w=min(random.uniform(.7,1.4),-3.05-x); addbox(bm,x+.01,x+w-.01,-1.24+random.uniform(-.03,.0),-.9,-.31-.4*(r+1),-.32-.4*r); x+=w
    for k in range(9): addbox(bm,-3.35,-3.02+random.uniform(-.02,.02),-1.2+k*.74,-.48+k*.74,-.31-.4*(r+1),-.32-.4*r)
obj('stage',bm,'quay',bev=.03); bm=bmesh.new(); addbox(bm,-14,-3.1,-1.1,5.4,-3,-.2); obj('core',bm,'rock')
bm=bmesh.new(); x=-14                                                    # parapet behind
while x<-3.6: w=random.uniform(.9,1.4); addbox(bm,x+.01,min(x+w,-3.4)-.01,5.2,5.6,-.1,.62); addbox(bm,x-.02,min(x+w,-3.4)+.0,5.14,5.66,.63,.76); x+=w
obj('par',bm,'quay',bev=.025)
# ---------- winch stands (the wheels themselves are live) ----------
WX=(-9.4,-7.1,-4.8); FL=(('coral','yellow'),('yellow','teal'),('teal','cream'))
bm=bmesh.new(); ir=bmesh.new()
for x,(a,b) in zip(WX,FL):
    for s in (-1,1): slab(bm,Polygon([(3.75,0),(4.65,0),(4.32,1.12),(4.08,1.12)]),x+s*.34-.06,x+s*.34+.06,lambda u,v,t:(t,u,v))
    rod(ir,(x-.44,4.2,.95),(x+.44,4.2,.95),.045); lathe_=bmesh.new(); mt=Matrix.Translation((x,4.2,.95))@Matrix.Rotation(math.pi/2,4,'Y'); bmesh.ops.create_cone(lathe_,cap_ends=True,segments=24,radius1=.20,radius2=.20,depth=.56,matrix=mt); obj('drum',lathe_,'wood',True)
    c=bmesh.new(); [torus(c,.215,.028,Matrix.Translation((x-.22+.062*i,4.2,.95))@Matrix.Rotation(math.pi/2,4,'Y'),24,6) for i in range(8)]; obj('coil',c,'rope',True)
    for q,m in ((-.16,a),(.16,b)):                                       # two painted boards: which pontoons this winch pulls
        f=bmesh.new(); addbox(f,x+q-.14,x+q+.14,4.62,4.68,1.30,1.72); obj('flag',f,m,bev=.012)
    f=bmesh.new(); addbox(f,x-.36,x+.36,4.68,4.74,1.22,1.80); [addbox(f,x+s*.3-.04,x+s*.3+.04,4.66,4.74,0,1.3) for s in (-1,1)]; obj('board',f,'wood2',bev=.012)
obj('stands',bm,'wood',bev=.02); obj('axle',ir,'dark',True)
# posts beside each pontoon in its colour
PX=(-2.12,-.42,1.28,2.98)
for x,m in zip(PX,('coral','yellow','teal','cream')):
    b=bmesh.new(); rod(b,(x,3.85,-2),(x,3.85,1.35),.10,14); obj('pile',b,'wood2',True); b=bmesh.new(); lathe(b,[(.125,.75),(.125,1.25),(.10,1.32)],x,3.85,0,16); obj('pcol',b,m,True); ch=bmesh.new(); [torus(ch,.05,.012,Matrix.Translation((x,3.72,.6-.09*i))@Matrix.Rotation((i%2)*1.57,4,'Z')@Matrix.Rotation(1.57,4,'X'),10,5) for i in range(14)]; obj('chain',ch,'dark',True)
# ---------- the rock and the lighthouse ----------
def lump(cx,cy,rx,ry,h,seed,z0=-1.6):
    b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=5,radius=1); rr=random.Random(seed); ph=[rr.uniform(0,6) for _ in range(9)]
    for v in b.verts:
        c=v.co; k=1+.13*math.sin(c.x*5+ph[0])*math.sin(c.y*4+ph[1])+.09*math.sin(c.z*9+ph[2]+c.x*7)+.05*math.sin(c.x*17+ph[3])*math.sin(c.y*15+ph[4]); z=c.z*k*h; v.co=Vector((cx+c.x*rx*k,cy+c.y*ry*k,min(z0+z,-.06)))
    obj('rock',b,'rock',True)
lump(8.2,4.4,5.6,5.0,2.2,2); lump(13.2,2.0,2.6,2.2,1.9,5); lump(5.2,7.6,2.4,2.2,1.9,8)
for x,y,r,s in ((12.6,.6,.7,1),(4.9,-.6,.55,2),(13.4,4.6,1.0,3),(-12.2,-2.6,.7,4),(1.9,8.4,.9,6)): 
    b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=4,radius=1); [setattr(v,'co',Vector((x+v.co.x*r*(1+.2*math.sin(v.co.y*5+s)),y+v.co.y*r,-.42+v.co.z*r*.75*(1+.2*math.sin(v.co.x*6+s))))) for v in b.verts]; obj('stone',b,'rock',True)
bm=bmesh.new(); y=.3
while y<5.0:
    x=3.95
    while x<12.2:
        w=random.uniform(.7,1.2)
        if (x+w/2-8.2)**2/20+(y+.35-2.6)**2/6.5<1 or (x<5 and 1.6<y+.35<3.6): addbox(bm,x+.01,x+w-.01,y+.01,y+.67,-.2,random.uniform(-.012,.012),tilt=random.uniform(-.01,.01))
        x+=w
    y+=.68
obj('flags',bm,'quay',bev=.03); LX,LY=8.4,6.0
bm=bmesh.new(); lathe(bm,[(2.75,-.6),(2.75,.45),(2.6,.55),(2.35,1.2),(1.75,9.6),(1.75,9.8)],LX,LY,0,56); obj('tower',bm,'white',True)
for z0,z1 in ((3.6,5.4),(7.4,9.0)): r=lambda z:2.35-.6*(z-1.2)/8.4; bm=bmesh.new(); lathe(bm,[(r(z0)-.05,z0),(r(z0)+.012,z0),(r(z1)+.012,z1),(r(z1)-.05,z1)],LX,LY,0,56); obj('band',bm,'coral',True)
bm=bmesh.new(); slab(bm,arch(LX,.80,0,2.0).difference(arch(LX,.55,-.1,2.0)),2.95,3.7,lambda u,v,t:(u,t,v)); addbox(bm,LX-.95,LX+.95,2.75,3.6,-.05,.10); obj('dtrim',bm,'trim',bev=.03); bm=bmesh.new()
for i in range(5): slab(bm,arch(LX,.56,.1,2.0).intersection(box(LX-.55+.22*i+.006,0,LX-.55+.22*(i+1)-.006,3)),3.16,3.24,lambda u,v,t:(u,t,v))
obj('door',bm,'teal',bev=.01); bm=bmesh.new(); ball(bm,.05,Vector((LX+.36,3.10,1.05)),12); [addbox(bm,LX-.5,LX+.2,3.13,3.17,z-.03,z+.03) for z in (.6,1.75)]; obj('hinge',bm,'brass',True)
b=bmesh.new(); lathe(b,[(.10,.0),(.14,.06),(.12,.3),(.03,.4)],LX+1.15,3.0,2.0,10); obj('porch',b,'glow'); light('porch','POINT',(LX+1.15,2.75,2.1),36,'#ffb060').data.shadow_soft_size=.08; b=bmesh.new(); rod(b,(LX+1.15,3.5,2.5),(LX+1.15,3.0,2.45),.025); obj('arm',b,'dark')
po=bmesh.new(); lf=bmesh.new()
def climb(x,z,n,r):
    p=Vector((x,0,z))
    for i in range(n): p+=Vector((random.gauss(0,.05),0,-.06)); a=(p.x-LX)/r; yy=LY-math.sqrt(max(.01,(r+.03)**2-(p.x-LX)**2)); [leaf(lf,Vector((p.x,yy,p.z))+rv(.05),rv()+Vector((0,-.6,-.8)),rv(),random.uniform(.12,.2),random.uniform(.04,.06)) for k in range(3)]
for i in range(20): climb(random.uniform(LX-1.9,LX-1.0),random.uniform(1.6,3.3),random.randint(12,40),2.45)
obj('ivy',lf,'leaf')
# ---------- boat at the landing, crates, lobster pots, lamp ----------
def boat(cx,cy,rot,col):
    nn,k=24,12; mt=Matrix.Translation((cx,cy,WET-.12))@Matrix.Rotation(rot,4,'Z')
    def P(t,u,s=1): hb=.72*(1-max(0,(t-.35)/.65)**2.4)*(.8+.2*min(1,t/.3)); top=.55*(1+.6*max(0,t-.45)**1.5); a=u*math.pi/2; return mt@Vector((3.4*(t-.5)*(1 if s==1 else .97),hb*s*(abs(math.sin(a))**.75)*(1 if u>=0 else -1),top*(1-abs(math.cos(a))**.8)+(1-s)*.25))
    for s,m in ((1,col),(.93,'deck')):
        b=bmesh.new(); vs=[[b.verts.new(P(i/nn,j/k*2-1,s)) for j in range(k+1)] for i in range(nn+1)]; [b.faces.new((vs[i][j],vs[i+1][j],vs[i+1][j+1],vs[i][j+1])) for i in range(nn) for j in range(k)]; b.faces.new([vs[0][j] for j in range(k+1)]); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-4); obj('hull',b,m,True)
    b=bmesh.new(); [rod(b,P(i/nn,u,.97),P((i+1)/nn,u,.97),.03,8) for u in (-1,1) for i in range(nn)]; [addbox(b,cx-.12+q,cx+.12+q,cy-.55,cy+.55,WET+.12,WET+.16,rot) for q in (-.7,.3)]; obj('rim',b,'cream',True)
boat(-8.3,-2.15,.04,'coral')
bm=bmesh.new(); hp=bmesh.new(); bb=bmesh.new()
for a in ((-11.6,4.3,.8,0,.15),(-11.7,4.35,.55,.8,.5),(-12.2,.4,.7,0,-.1),(11.2,2.2,.55,0,.3)): crate(bm,*a)
for x,y,s in ((-10.7,4.5,1),(5.4,4.4,.95),(-3.75,4.6,.9)): barrel(bb,hp,x,y,0,s)
obj('crates',bm,'wood',bev=.01); obj('barrels',bb,'deck',True); obj('hoops',hp,'dark',True)
b=bmesh.new(); [torus(b,.27-.012*k,.028,Matrix.Translation((-3.9,.3,.03+.05*k)),30,8) for k in range(5)]; obj('ropes',b,'rope',True); b=bmesh.new(); [lathe(b,[(.17,0),(.13,.08),(.12,.32),(.2,.36),(.2,.45),(.1,.5)],x,-.75,0,20) for x in (-10.2,-6.9,-4.0)]; obj('boll',b,'dark',True)
b=bmesh.new(); g=bmesh.new(); x,y=-5.95,.1; lathe(b,[(.2,0),(.2,.1),(.13,.16),(.08,.55),(.05,.7),(.045,2.55),(.09,2.6),(.04,2.7)],x,y,0,16); lathe(b,[(.23,3.16),(.16,3.3),(.05,3.38),(.03,3.48)],x,y,0,6); lathe(g,[(.13,2.74),(.2,3.14),(.19,3.15)],x,y,0,6); obj('lamp',b,'dark',True); obj('lampg',g,'glow'); light('lamp','POINT',(x,y,2.95),150,'#ffb060').data.shadow_soft_size=.1
# ---------- the town far behind, the land, the dawn ----------
def hazy(col,s=1):
    def f(nt,p): nt.nodes.remove(p); e=N(nt,'ShaderNodeEmission'); e.inputs[0].default_value=lin(col); nt.links.new(e.outputs[0],[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]); e.inputs[1].default_value=s
    return mat('h'+col,f)
rr=random.Random(9); bm=bmesh.new(); w=bmesh.new(); x=-62
while x<14:
    ww=rr.uniform(3,5.5); h=rr.uniform(3.2,7)+3*math.exp(-((x+30)/16)**2); slab(bm,Polygon([(x,-1),(x+ww,-1),(x+ww,h),(x+ww/2,h+rr.uniform(1.4,2.6)),(x,h)]),88,90,lambda u,v,t:(u,t,v))
    for i in range(rr.randint(1,3)): a=x+rr.uniform(.5,ww-1); z=rr.uniform(.8,h-1); addbox(w,a,a+.5,87.8,87.95,z,z+.7)
    x+=ww*.92
for ww,h in ((3.4,3.1),(4.2,2.3),(3.6,1.7),(5.0,1.0),(9,.35)):          # the town thins out into sheds and a low mole
    slab(bm,Polygon([(x,-1),(x+ww,-1),(x+ww,h),(x+ww/2,h+(h*.35 if h>.5 else 0)),(x,h)]),88,90,lambda u,v,t:(u,t,v)); h>1.5 and addbox(w,x+ww*.4,x+ww*.4+.5,87.8,87.95,.8,1.4); x+=ww*.95
obj('town',bm,hazy('#2c4263',.55)); obj('townw',w,hazy('#ffb75e',2.2)); rnd=random.Random(3); pts=[(-900+1800*i/120,-2+max(0,38*(.5+.3*math.sin(i*.11+1)+.2*math.sin(i*.27)))) for i in range(121)]; bm=bmesh.new(); slab(bm,Polygon([(-900,-3)]+pts+[(900,-3)]).buffer(0),700,705,lambda u,v,t:(u,t,v)); obj('land',bm,hazy('#54628a',.6))
s=light('sun','SUN',(0,0,20),1.5,'#ffc0a0',direction=SUN); s.data.angle=.03
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputWorld'); b=nt.nodes.new('ShaderNodeBackground'); nt.links.new(b.outputs[0],o.inputs[0]); tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sp.inputs[0])
nt.links.new(ramp(nt,sp.outputs[2],[(0,'#ffc79a'),(.04,'#f0a79a'),(.11,'#a992bd'),(.28,'#5b78b5'),(.8,'#33508f')]),b.inputs[0]); b.inputs[1].default_value=.62
hidden(light('fill','AREA',(0,-22,13),620,'#b7b8ec',(34,6),(0,1,-.45)))
finish('slip',CAM,TGT,VFOV,RES,SUN,44,grid=(-13.5,-1.2,12.5,5.4,.1,lambda x,y:0),bounces=5)
