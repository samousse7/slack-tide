"""The tide works, under the lighthouse: three tanks, seven pours. usage: python3 works.py <preview|final|depth>"""
from lib import *
CAM=(.6,-9.6,6.0); TGT=(0,2.4,1.45); VFOV=31.0; RES=(1620,1080); SUN=(-.3,.4,-.85); random.seed(12)
M['flag']=stone('flag','#6d7470','#869089','#a0a99f',.35,True); M['vault']=stone('vault','#75796f','#949889','#b2b5a2',.8,True); M['wallw']=stone('wallw','#697068','#878d80','#a3a795',.85,scale=1.2,bs=.5)
for k,v in dict(teal='#1f6270',coral='#d9583e',cream='#efe6d3').items(): M[k]=plain(k,v,.6,0,.25)
M['copper']=plain('copper','#c9724a',.28,1,.25); M['verd']=plain('verd','#5f9c8a',.55,.6,.35); M['glow']=plain('glow','#ffc880',.4,0,0,9); M['ink']=plain('ink','#15191b',.8); M['pool']=plain('pool','#0f5a5c',.04,0,.6,.22); M['carve']=plain('carve','#3c423d',.9)
X=5.0; D=4.7
bm=bmesh.new(); y=-2.4
while y<D:
    x=-X
    while x<X: w=min(random.uniform(.7,1.2),X-x); addbox(bm,x+.008,x+w-.008,y+.008,y+.70,-.2,random.uniform(-.010,.010),tilt=random.uniform(-.004,.004)); x+=w
    y+=.71
obj('floor',bm,'flag',bev=.022); bm=bmesh.new(); addbox(bm,-X-1,X+1,-3,D+1,-.6,-.12); obj('sub',bm,'ink')
# back wall: a great round sluice door in the middle, arches either side
W=box(-X,-.2,X,6).difference(Point(0,2.35).buffer(1.42,40)); bm=bmesh.new(); slab(bm,W,D,D+.6,lambda u,v,t:(u,t,v)); addbox(bm,-X-.6,-X,-3,D+.6,-.2,6); addbox(bm,X,X+.6,-3,D+.6,-.2,6); obj('walls',bm,'wallw')
bm=bmesh.new()
for i in range(26): a=2*math.pi*i/26; slab(bm,Polygon([(r*math.cos(a+q),2.35+r*math.sin(a+q)) for r,q in ((1.40,.008),(1.86,.008),(1.86,.23),(1.40,.23))]),D-.14,D+.3,lambda u,v,t:(u,t,v))
for s in (-1,1):
    for z in range(9): addbox(bm,s*X-(0 if s<0 else .5),s*X+(.5 if s<0 else 0),D-.5,D+.02,z*.5,z*.5+.49); addbox(bm,s*X-(0 if s<0 else .45),s*X+(.45 if s<0 else 0),.6,1.1,z*.5,z*.5+.49)
obj('ring',bm,'vault',bev=.025); C=Vector((0,D+.12,2.35)); RX=Matrix.Translation(C)@Matrix.Rotation(math.pi/2,4,'X')
bm=bmesh.new(); slab(bm,Point(0,2.35).buffer(1.40,40),D+.18,D+.36,lambda u,v,t:(u,t,v)); obj('sluice',bm,'verd'); bm=bmesh.new(); torus(bm,1.24,.05,RX,64,8); torus(bm,.46,.045,RX,44,8); [rod(bm,C+Vector((.46*math.cos(a),0,.46*math.sin(a))),C+Vector((1.24*math.cos(a),0,1.24*math.sin(a))),.04,8) for a in [math.pi*i/4 for i in range(8)]]; [ball(bm,.05,C+Vector((1.24*math.cos(a),-.03,1.24*math.sin(a))),10) for a in [math.pi*i/8 for i in range(16)]]; ball(bm,.13,C,20); obj('sbars',bm,'brass',True)
# names carved in the wall, one for every year, all in one hand
bm=bmesh.new(); random.seed(2); sig=[[(0,0),(.05,.09),(.09,0)],[(.12,0),(.13,.06),(.17,.05),(.18,0)],[(.21,0),(.25,.06),(.29,0)],[(.32,.0),(.33,.10),(.37,.02),(.44,.03)]]
for cx in (-4.15,-3.35,-2.55,2.10,2.80):
    for r in range(11):
        z=.95+r*.26; 
        if abs(cx+.2)<2.1 and abs(z-2.35)<1.2 and abs(cx+.2)<1.95: continue
        [rod(bm,(cx+a[0],D-.008,z+a[1]),(cx+b[0],D-.008,z+b[1]),.010,5) for s in sig for a,b in zip(s,s[1:])]; rod(bm,(cx-.02,D-.008,z-.035),(cx+.46,D-.008,z-.02),.006,5)
obj('names',bm,'carve')
# ---------- three tanks: brass and marks here, glass and water live ----------
TK=[(-2.05,8,'8'),(0.0,5,'5'),(2.0,3,'3')]; TY=2.55; U_=.36; R0=.56; bm=bmesh.new(); st=bmesh.new(); mk=bmesh.new(); gm=bmesh.new()
for x,c,_ in TK:
    lathe(st,[(.86,0),(.86,.16),(.78,.20),(.78,.42),(.70,.46)],x,TY,0,40); lathe(bm,[(.68,.46),(.68,.56),(.60,.60),(.585,.62)],x,TY,0,40); top=.62+c*U_+.12; lathe(bm,[(.585,top),(.66,top+.03),(.66,top+.12),(.5,top+.2),(.16,top+.30),(.12,top+.42)],x,TY,0,40)
    [rod(bm,(x+.62*math.cos(a),TY+.62*math.sin(a),.55),(x+.62*math.cos(a),TY+.62*math.sin(a),top+.06),.028,8) for a in (.62,2.52,3.77,5.65)]
    for i in range(1,c+1):
        b=gm if (i==4 and c>4) else mk; L=.30 if i==4 and c>4 else .15; addbox(b,x+.05-L,x+.05,TY-.635,TY-.60,.62+i*U_-.012*(2 if b is gm else 1),.62+i*U_+.012*(2 if b is gm else 1))
    rod(mk,(x+.05,TY-.62,.62),(x+.05,TY-.62,top),.012,6)
obj('tbase',st,'vault',True); obj('tbrass',bm,'brass',True); obj('marks',mk,'cream'); obj('gmark',gm,'coral')
pp=bmesh.new(); tops=[.62+c*U_+.54 for _,c,_ in TK]
for (x,c,_),t in zip(TK,tops): rod(pp,(x,TY,t-.05),(x,TY,3.95),.10,16); ball(pp,.13,Vector((x,TY,3.95)),14)
rod(pp,(-4.9,TY,3.95),(4.9,TY,3.95),.10,16); [rod(pp,(x,TY,.3),(x,D+.1,.3),.09,14) for x in (-2.05,0,2.0)]; [torus(pp,.13,.03,Matrix.Translation((x,TY,3.95))@Matrix.Rotation(math.pi/2,4,'Y'),20,8) for x in (-4,-2,-1,1,2,3.8)]; obj('pipes',pp,'copper',True)
# wheel stands in front of each tank (wheels live)
bm=bmesh.new(); [lathe(bm,[(.20,0),(.20,.05),(.09,.10),(.07,.75),(.11,.80),(.11,.86)],x+.0,TY-1.18,0,20) for x,_,_ in TK]; obj('stand',bm,'brass',True)
# water channel along the front wall side, lamps, crates
bm=bmesh.new(); addbox(bm,-X,-4.25,-2.4,D-.4,-.10,.012); obj('pool',bm,'pool'); bm=bmesh.new(); y=-2.4
while y<D-.4: w=random.uniform(.6,1.0); addbox(bm,-4.27,-4.02,y+.006,min(y+w,D-.4)-.006,-.1,.14); y+=w
obj('kerb',bm,'vault',bev=.02)
def wl(x,y,z,e=40):
    s=1 if x>0 else -1; b=bmesh.new(); lathe(b,[(.07,0),(.10,.05),(.085,.24),(.02,.30)],x,y,z,10); obj('wl',b,'glow'); b=bmesh.new(); rod(b,(s*X,y,z+.35),(x,y,z+.33),.018,6); lathe(b,[(.12,.28),(.03,.38)],x,y,z,10); obj('wlb',b,'dark',True); light('wl','POINT',(x-s*.14,y-.1,z+.1),e,'#ffb060').data.shadow_soft_size=.08
for a in ((-4.6,.85,2.5),(4.6,.85,2.5),(4.6,3.6,2.9,50),(-4.6,3.6,2.9,50)): wl(*a)
bm=bmesh.new(); hp=bmesh.new(); bb=bmesh.new(); [barrel(bb,hp,*a) for a in ((4.45,2.5,0,.95),(4.5,1.7,0,.8))]; [crate(bm,*a) for a in ((4.35,-.6,.7,0,.15),)]; obj('crates',bm,'wood',bev=.01); obj('barrels',bb,'wood',True); obj('hoops',hp,'dark',True)
bm=bmesh.new(); [rod(bm,(3.55+q*.22,D-.3-.55*0,0),(3.55+q*.22,D-.05,4.6),.035,8) for q in (-1,1)]; [rod(bm,(3.33,D-.29+.25*i/14,.3+.31*i),(3.77,D-.29+.25*i/14,.3+.31*i),.024,8) for i in range(14)]; obj('ladder',bm,'oak' if 'oak' in M else 'wood',True)
light('pl','AREA',(-4.6,1.4,.3),70,'#4fd6c8',(1,5),(.4,0,1)); hidden(light('fill','AREA',(0,-5,5.5),330,'#b9d2d8',(8,3),(0,1,-.55))); hidden(light('top','AREA',(0,2,5.6),120,'#8fd0cc',(7,3),(0,0,-1)))
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=lin('#0c2024'); bg.inputs[1].default_value=.4
finish('works',CAM,TGT,VFOV,RES,SUN,64)
