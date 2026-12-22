"""Inside the lighthouse: a tall cutaway you climb. usage: python3 tower.py <preview|final|depth>"""
from lib import *
CAM=(0,-26,17.2); TGT=(0,1.6,6.05); VFOV=28.0; RES=(1280,2100); SUN=(-.4,.45,-.8); random.seed(31)
M['lime']=stone('lime','#cfc4ae','#e4dac5','#f1e9d8',.9,scale=.9,bs=.35); M['flag']=stone('flag','#8f8676','#aca28d','#c4b99f',.6,True); M['stone']=stone('stonet','#a29782','#bdb199','#d4c8ae',.75,True); M['oak']=plain('oak','#5f3d26',.6,0,.5,bs=.4); M['plank']=islandmat('plank',['#8a6340','#775233','#9c744b','#6a4a2f'],.55)
for k,v in dict(teal='#2b6f74',coral='#d9583e',cream='#efe6d3',rope='#c9b184').items(): M[k]=plain(k,v,.6,0,.25)
M['glow']=plain('glow','#ffc880',.4,0,0,9); M['ink']=plain('ink','#1b1d22',.8); M['lens']=plain('lens','#cfe6e2',.05,0,0,.25,coat=1)
def glassy(nt,p): p.inputs['Base Color'].default_value=lin('#9fb8d8'); p.inputs['Emission Color'].default_value=lin('#7f9bd0'); p.inputs['Emission Strength'].default_value=1.1
M['sky']=mat('sky',glassy)
X=4.0; D=3.7; H=13.6
# ---------- shell: back wall and two sides, stone courses ----------
WINS=[(-1.5,2.9),(1.6,6.1),(-1.4,9.5)]
W=box(-X,-.2,X,H+3)
for x,z in WINS: W=W.difference(arch(x,.42,z,z+.75))
bm=bmesh.new(); slab(bm,W,D,D+.4,lambda u,v,t:(u,t,v)); addbox(bm,-X-.4,-X,-.4,D+.4,-.2,H+3); addbox(bm,X,X+.4,-.4,D+.4,-.2,H+3); obj('shell',bm,'lime')
bm=bmesh.new()
for x,z in WINS: slab(bm,arch(x,.56,z-.1,z+.75).difference(arch(x,.41,z,z+.75)),D-.08,D+.1,lambda u,v,t:(u,t,v)); addbox(bm,x-.62,x+.62,D-.16,D+.1,z-.16,z-.03)
for s in (-1,1): [addbox(bm,s*X-(.0 if s<0 else .16),s*X+(.16 if s<0 else 0),-.38,-.0,z,z+.42) for z in [i*.44 for i in range(38)] if int(z*10)%2==0 or True]
obj('trimt',bm,'stone',bev=.02); bm=bmesh.new(); [slab(bm,arch(x,.42,z,z+.75),D+.3,D+.32,lambda u,v,t:(u,t,v)) for x,z in WINS]; obj('sky',bm,'sky')
b=bmesh.new(); [(addbox(b,x-.02,x+.02,D+.22,D+.26,z,z+1.17),addbox(b,x-.42,x+.42,D+.22,D+.26,z+.5,z+.54)) for x,z in WINS]; obj('muntin',b,'dark')
bm=bmesh.new(); y=-.4                                       # ground floor
while y<D:
    x=-X
    while x<X: w=min(random.uniform(.7,1.1),X-x); (abs(x+w/2)<.62 and .3<y+.3<1.5) or addbox(bm,x+.008,x+w-.008,y+.008,y+.62,-.2,random.uniform(-.008,.008)); x+=w
    y+=.63
obj('floor',bm,'flag',bev=.02); bm=bmesh.new(); addbox(bm,-X,X,-.4,D,-.6,-.12); addbox(bm,-X-.4,X+.4,-.46,-.38,-1.2,.0); obj('sub',bm,'stone')
# ---------- the hatch in the floor ----------
HX,HY=0,.92; bm=bmesh.new(); lathe(bm,[(.80,-.05),(.80,.05),(.74,.07),(.62,.07),(.60,-.1)],HX,HY,0,48); obj('hatchring',bm,'brass',True); bm=bmesh.new(); lathe(bm,[(.61,-.11),(.61,-.10)],HX,HY,0,40); obj('hatchwell',bm,'ink')
# ---------- stairs: three flights, each in its own lane ----------
FL=[(-2.6,2.6,0,3.4,2.75,3.55),(2.6,-2.6,3.4,6.8,1.75,2.55),(-2.6,2.6,6.8,10.2,2.75,3.55)]
st=bmesh.new(); rl=bmesh.new(); sd=bmesh.new()
for xa,xb,za,zb,y0,y1 in FL:
    n=17; s=1 if xb>xa else -1
    for i in range(n):
        x=xa+(xb-xa)*i/n; z=za+(zb-za)*(i+1)/n; a,b_=sorted((x-s*.05,x+(xb-xa)/n)); addbox(st,a,b_,y0,y1,z-.075,z)
    P=Polygon([(xa,za-.30),(xb,zb-.30),(xb,zb-.02),(xa,za-.02)]).buffer(0); slab(sd,P,y0-.07,y0,lambda u,v,t:(u,t,v))
    for i in range(0,n+1,2): x=xa+(xb-xa)*i/n; z=za+(zb-za)*i/n; rod(rl,(x,y0-.03,z),(x,y0-.03,z+.86),.018,6)
    rod(rl,(xa,y0-.03,za+.87),(xb,y0-.03,zb+.87),.03,8)
obj('steps',st,'plank',bev=.01); obj('string',sd,'oak',bev=.015); obj('rails',rl,'dark',True)
LD=[(2.55,X,.75,3.6,3.4),(-X,-2.55,.75,3.6,6.8),(2.55,X,.75,3.6,10.2)]
bm=bmesh.new(); bk=bmesh.new(); r2=bmesh.new()
for x0,x1,y0,y1,z in LD:
    n=round((y1-y0)/.24); [addbox(bm,x0,x1,y0+(y1-y0)*i/n+.004,y0+(y1-y0)*(i+1)/n-.004,z-.08,z) for i in range(n)]; addbox(bk,x0,x1,y0,y0+.12,z-.30,z-.08); addbox(bk,x0,x1,y1-.12,y1,z-.30,z-.08); q=x1 if x1==X else x0; s=-1 if x1==X else 1
    [slab(bk,Polygon([(q,z-.3),(q+s*1.0,z-.3),(q,z-1.2)]),yy,yy+.12,lambda u,v,t:(u,t,v)) for yy in (y0+.02,y1-.3)]
    [rod(r2,(x0+(x1-x0)*i/5,y0+.05,z),(x0+(x1-x0)*i/5,y0+.05,z+.86),.018,6) for i in range(6)]; rod(r2,(x0,y0+.05,z+.87),(x1,y0+.05,z+.87),.03,8)
rod(r2,(2.60,.8,11.07),(2.60,2.68,11.07),.03,8); [rod(r2,(2.60,.8+i*.47,10.2),(2.60,.8+i*.47,11.06),.018,6) for i in range(5)]
obj('landing',bm,'plank',bev=.008); obj('brackets',bk,'oak',bev=.02); obj('rails2',r2,'dark',True)
# ---------- the great lamp at the top (its light is live) ----------
A=(3.35,1.5); bm=bmesh.new(); lathe(bm,[(.42,0),(.42,.10),(.30,.16),(.20,.55),(.34,.70),(.40,.74),(.40,.80)],A[0],A[1],10.2,32); lathe(bm,[(.44,1.92),(.40,2.02),(.22,2.24),(.07,2.36),(.05,2.62)],A[0],A[1],10.2,32); [rod(bm,(A[0]+.40*math.cos(q),A[1]+.40*math.sin(q),10.98),(A[0]+.40*math.cos(q),A[1]+.40*math.sin(q),12.14),.022,8) for q in [math.pi*i/4 for i in range(8)]]; obj('lampb',bm,'brass',True)
bm=bmesh.new(); [torus(bm,.27+.09*math.sin(math.pi*(i+.5)/9),.035,Matrix.Translation((A[0],A[1],11.05+.11*i)),40,8) for i in range(9)]; obj('fresnel',bm,'lens',True)
# mirror stands: brass forks on the walls, the glass itself is live
MIR=[(-3.45,1.25,8.35,6.8),(3.45,1.25,4.95,3.4),(-3.45,.75,1.55,0),(3.45,.75,1.55,0)]; bm=bmesh.new()
for x,y,z,f in MIR:
    s=1 if x>0 else -1; rod(bm,(x+s*.12,y,f),(x+s*.12,y,z-.52),.05,12); lathe(bm,[(.22,0),(.22,.05),(.08,.10)],x+s*.12,y,f,20); torus(bm,.50,.028,Matrix.Translation((x+s*.10,y,z))@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Rotation(0,4,'Z'),40,8)
obj('forks',bm,'brass',True)
# the blue glass on its chain, in the middle of the ground floor
bm=bmesh.new(); torus(bm,.40,.035,Matrix.Translation((0,.75,1.55))@Matrix.Rotation(math.pi/2,4,'Y'),44,8); [rod(bm,(0,.75+q*.28,1.84),(0,.75,2.6),.010,6) for q in (-1,1)]; rod(bm,(0,.75,2.6),(0,.75,13.8),.010,6); obj('bring',bm,'brass',True)
# ---------- lived-in things ----------
bm=bmesh.new(); hp=bmesh.new(); bb=bmesh.new(); [barrel(bb,hp,*a) for a in ((-3.45,3.2,0,.95),(-2.85,3.3,0,.8))]; [crate(bm,*a) for a in ((3.3,3.05,.7,0,.1),(3.35,3.1,.5,.7,.4))]; obj('crates',bm,'wood',bev=.01); obj('barrels',bb,'plank',True); obj('hoops',hp,'dark',True)
bm=bmesh.new(); [torus(bm,.24-.01*k,.026,Matrix.Translation((2.2,3.25,.03+.05*k)),28,8) for k in range(4)]; obj('ropes',bm,'rope',True)
bm=bmesh.new(); addbox(bm,1.05,2.55,D-.10,D-.02,1.10,1.75); obj('plate',bm,'brass',bev=.02); bm=bmesh.new(); random.seed(4)
for r in range(4):
    x=1.22
    while x<2.3: w=random.uniform(.06,.2); addbox(bm,x,x+w,D-.112,D-.10,1.58-.12*r,1.605-.12*r); x+=w+.05
obj('writing',bm,'ink')
def wl(x,y,z,e=26):
    b=bmesh.new(); lathe(b,[(.07,0),(.10,.05),(.085,.24),(.02,.30)],x,y,z,10); obj('wl',b,'glow'); b=bmesh.new(); s=1 if x>0 else -1; rod(b,(s*X,y,z+.35),(x,y,z+.33),.018,6); lathe(b,[(.12,.28),(.03,.38)],x,y,z,10); obj('wlb',b,'dark',True); light('wl','POINT',(x-s*.12,y-.1,z+.1),e,'#ffb060').data.shadow_soft_size=.08
for a in ((3.65,2.4,2.3),(-3.65,2.3,2.4),(3.65,2.2,5.6),(-3.65,2.4,9.0),(-3.65,2.4,5.2,16),(3.65,1.0,12.4,30)): wl(*a)
b=bmesh.new(); addbox(b,-X,X,3.0,3.3,H,H+.3); [addbox(b,-X,X,y,y+.16,H-.0,H+.2) for y in (.4,1.7)]; obj('beams',b,'oak',bev=.02)
hidden(light('fill','AREA',(0,-14,12),1050,'#c9cfee',(9,14),(0,1,-.35))); hidden(light('top','AREA',(0,1.5,14.5),190,'#a9b8ee',(7,3),(0,0,-1)))
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=lin('#0e2230'); bg.inputs[1].default_value=.35
finish('tower',CAM,TGT,VFOV,RES,SUN,60)
