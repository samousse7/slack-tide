"""The keeper's room: a small attic full of stopped clocks. usage: python3 loft.py <preview|final|depth|sun|light>"""
from lib import *
import cairocffi as cairo
CAM=(1.35,-6.6,4.5); TGT=(-.12,2.45,1.02); VFOV=29.5; RES=(1620,1080); SUN=(.86,-.16,-.60)
os.makedirs('build/loft',exist_ok=True)
M['lime']=stone('lime','#d9cdb6','#eadfca','#f4ebd9',.9,scale=1.0,bs=.3); M['oak']=plain('oak','#6d4629',.6,0,.5,bs=.4); M['oak2']=plain('oak2','#8a5c36',.45,0,.4,bs=.2)
M['plank']=islandmat('plank',['#8f6540','#7b5333','#a3764b','#6c472b','#94683f'],.5); M['cream']=plain('cream','#efe6d3',.8); M['paper']=plain('paper','#f1e6cc',.9); M['ink']=plain('inkm','#22252c',.4); M['teal']=plain('teal','#1f6270',.75,0,.25,bs=.3); M['coral']=plain('coral','#d9583e',.8,0,.2)
M['quilt']=islandmat('quilt',['#1f6270','#e2c998','#c9563c','#efe6d3','#3f8f95','#d8a24a'],.95); M['flame']=plain('flame','#ffc57a',.4,0,0,9); M['face']=plain('face','#f4ecd8',.35); M['mint']=plain('mint','#6fa39a',.5,0,.2)
def imgmat(name,path):
    def f(nt,p): t=N(nt,'ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(path)); nt.links.new(N(nt,'ShaderNodeUVMap').outputs[0],t.inputs[0]); nt.links.new(t.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.45
    return mat(name,f)
def picture(name,path,a,b,c,d):          # four corners: bottom-left, bottom-right, top-right, top-left
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new(v) for v in (a,b,c,d)]); uv=bm.loops.layers.uv.new(); 
    for l,q in zip(f.loops,((0,0),(1,0),(1,1),(0,1))): l[uv].uv=q
    obj(name,bm,imgmat(name,path))
# ---------- the portrait: grey beard, sea-blue coat, the orrery behind him ----------
def portrait(path,W=420,H=540):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(s); hx=lambda h,a=1:c.set_source_rgba(*[int(h[i:i+2],16)/255 for i in (1,3,5)],a)
    g=cairo.RadialGradient(W*.42,H*.36,30,W*.5,H*.5,H*.7); g.add_color_stop_rgb(0,.56,.47,.30); g.add_color_stop_rgb(1,.17,.14,.11); c.set_source(g); c.paint()
    hx('#d9a441',.75); 
    for r,k in ((118,1),(96,.45),(78,.7)): c.save(); c.translate(W*.72,H*.30); c.rotate(.5*k); c.scale(1,k); c.arc(0,0,r,0,7); c.restore(); c.set_line_width(5); c.stroke()
    hx('#1e6474'); c.move_to(20,H); c.curve_to(30,H*.72,90,H*.64,160,H*.60); c.line_to(262,H*.60); c.curve_to(340,H*.65,395,H*.74,405,H); c.close_path(); c.fill()
    hx('#2b8090'); c.move_to(20,H); c.curve_to(30,H*.72,90,H*.64,160,H*.60); c.curve_to(120,H*.7,100,H*.85,104,H); c.close_path(); c.fill()
    hx('#efe2c4'); c.move_to(172,H*.60); c.line_to(212,H*.80); c.line_to(250,H*.60); c.fill(); hx('#174e5b'); c.set_line_width(9); c.move_to(212,H*.80); c.line_to(214,H); c.stroke()
    hx('#e3b04e'); [ (c.arc(190,H*y,7,0,7),c.fill()) for y in (.84,.92)]
    hx('#c98f69'); c.save(); c.translate(210,H*.39); c.scale(74,96); c.arc(0,0,1,0,7); c.restore(); c.fill(); hx('#e0aa80'); c.save(); c.translate(196,H*.375); c.scale(56,80); c.arc(0,0,1,0,7); c.restore(); c.fill()
    hx('#8f9290'); c.move_to(136,H*.40); c.curve_to(134,H*.60,180,H*.70,212,H*.70); c.curve_to(250,H*.70,288,H*.58,284,H*.40); c.curve_to(270,H*.47,240,H*.475,210,H*.47); c.curve_to(180,H*.475,150,H*.47,136,H*.40); c.fill()
    hx('#c9ccc8'); c.move_to(140,H*.42); c.curve_to(142,H*.58,180,H*.66,200,H*.66); c.curve_to(190,H*.58,176,H*.50,140,H*.42); c.fill(); hx('#d9dcd8'); c.move_to(168,H*.475); c.curve_to(190,H*.452,206,H*.458,211,H*.468); c.curve_to(222,H*.455,240,H*.455,256,H*.478); c.curve_to(236,H*.492,190,H*.492,168,H*.475); c.fill()
    hx('#9a9d9b'); c.move_to(134,H*.38); c.curve_to(120,H*.22,170,H*.18,212,H*.19); c.curve_to(262,H*.18,300,H*.24,286,H*.39); c.curve_to(276,H*.30,262,H*.265,212,H*.262); c.curve_to(166,H*.262,146,H*.30,134,H*.38); c.fill()
    hx('#2b2a30'); [(c.arc(x,H*.372,6.5,0,7),c.fill()) for x in (184,236)]; hx('#aeb1ae'); c.set_line_width(9); c.move_to(168,H*.345); c.line_to(198,H*.338); c.move_to(222,H*.338); c.line_to(252,H*.347); c.stroke(); hx('#b87a58'); c.set_line_width(7); c.move_to(210,H*.375); c.line_to(205,H*.435); c.line_to(214,H*.44); c.stroke()
    s.write_to_png(path)
portrait('build/loft/portrait.png')
def page(path,W=300,H=400):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(s); c.set_source_rgb(.94,.88,.75); c.paint(); c.set_source_rgb(.25,.22,.25); c.set_line_width(3); r=random.Random(4)
    for i in range(15):
        y=36+i*23; x=26
        while x<W-40 and not (i==14 and x>150): w=r.uniform(14,46); c.move_to(x,y); c.curve_to(x+w*.3,y-5,x+w*.6,y+5,x+w,y); c.stroke(); x+=w+9
    s.write_to_png(path)
page('build/loft/page.png')
# ---------- shell ----------
bm=bmesh.new(); y=-3.0
while y<4.62:
    w=random.uniform(.17,.24); x=-3.1-random.random()
    while x<3.1: L=random.uniform(1.3,2.4); addbox(bm,max(-3.1,x)+.004,min(3.1,x+L)-.004,y+.004,y+w-.004,-.05,random.uniform(-.004,.004)); x+=L
    y+=w
obj('floor',bm,'plank',bev=.006); bm=bmesh.new(); addbox(bm,-3.3,3.3,-3,4.8,-.3,-.045); obj('sub',bm,'ink')
WY,WZ=1.75,2.0; WR=.52
bm=bmesh.new(); W=box(-3.2,-.1,4.62,4.69).difference(Point(WY,WZ).buffer(WR,28)); slab(bm,W,-3.35,-3.0,lambda u,v,t:(t,u,v)); addbox(bm,-3.3,3.3,4.6,4.8,-.1,4.69); addbox(bm,3.0,3.3,-1.2,4.62,-.1,4.68); obj('walls',bm,'lime')
bm=bmesh.new(); addbox(bm,-3.4,3.4,-3.2,4.8,3.25,3.4); addbox(bm,-3.6,3.6,-3.3,-3.2,-.1,4.9); addbox(bm,-3.6,3.6,-3.3,5.0,4.7,4.9); addbox(bm,3.31,3.5,-3.3,5,-.1,4.9); addbox(bm,3.0,3.4,-3.3,-1.2,-.1,4.9); addbox(bm,-3.35,-3.0,-3.3,-3.18,-.1,4.8); o=obj('ceiling',bm,'lime'); o.visible_camera=False
bm=bmesh.new()
for x in (-2.9,-.98,.98,2.9): addbox(bm,x-.09,x+.09,4.48,4.62,0,3.3)
addbox(bm,-3,3,4.46,4.6,2.62,2.80); addbox(bm,-3.02,-2.86,-2,4.6,2.95,3.13); addbox(bm,-2.99,-2.97,-2,4.6,0,.16); addbox(bm,-3,3,4.57,4.6,0,.16)
for y in (.2,3.4): addbox(bm,-3.02,-2.88,y-.09,y+.09,0,3.0)
for x,s in ((-.98,1),(.98,-1),(-.98,-1),(.98,1)): slab(bm,Polygon([(x,2.15),(x,2.32),(x+s*.36,2.66),(x+s*.5,2.66)]),4.49,4.58,lambda u,v,t:(u,t,v))
obj('timber',bm,'oak',bev=.018)
bm=bmesh.new(); C=Point(WY,WZ); slab(bm,C.buffer(WR+.1,28).difference(C.buffer(WR-.01,28)),-3.02,-2.92,lambda u,v,t:(t,u,v)); f=C.buffer(WR,28).difference(C.buffer(WR-.035,28)).union(box(WY-.018,WZ-WR,WY+.018,WZ+WR)).union(box(WY-WR,WZ-.018,WY+WR,WZ+.018)).intersection(C.buffer(WR,28)); slab(bm,f,-3.2,-3.15,lambda u,v,t:(t,u,v)); obj('winframe',bm,'oak2',bev=.008)
# ---------- clocks, every one stopped at twenty to four; only the tall one's pendulum moves ----------
wd=bmesh.new(); br=bmesh.new(); fc=bmesh.new(); ik=bmesh.new(); mt_=bmesh.new(); co=bmesh.new()
def dial(x,z,r,y=4.5):
    lathe_y(fc,[(r,0),(r,.012)],x,y,z); torus(br,r*1.03,.016+.012*r,Matrix.Translation((x,y-.012,z))@Matrix.Rotation(math.pi/2,4,'X'),40,8)
    for i in range(12): a=i*math.pi/6; l=.16 if i%3==0 else .09; bmesh.ops.create_cube(ik,size=1,matrix=Matrix.Translation((x+r*.86*math.sin(a),y-.016,z+r*.86*math.cos(a)))@Matrix.Rotation(a,4,'Y')@Matrix.Diagonal((.045*r+.004,.006,l*r,1)))
    for a,l,w in ((math.radians(110),.52,.07),(math.radians(240),.76,.045)): bmesh.ops.create_cube(ik,size=1,matrix=Matrix.Translation((x,y-.022,z))@Matrix.Rotation(a,4,'Y')@Matrix.Translation((0,0,l*r*.42))@Matrix.Diagonal((w*r+.004,.006,l*r,1)))
    ball(ik,.05*r+.004,Vector((x,y-.022,z)),10)
def lathe_y(bm,prof,x,y,z,n=36):
    rings=[[bm.verts.new((x+r*math.cos(2*math.pi*i/n),y-h,z+r*math.sin(2*math.pi*i/n))) for i in range(n)] for r,h in prof]
    for a,b in zip(rings,rings[1:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    bm.faces.new(rings[-1])
for x,z,r in ((-2.42,2.28,.22),(-1.72,1.62,.13),(-2.02,1.25,.17),(-.62,2.42,.13),(.52,2.36,.17),(1.45,2.32,.24),(2.35,2.36,.15),(2.42,1.75,.19)): dial(x,z,r,4.56)
def boxclock(x,z,w,h,m,r):
    addbox(m,x-w/2,x+w/2,4.42,4.6,z-h/2,z+h/2); slab(m,Polygon([(x-w/2-.04,z+h/2),(x+w/2+.04,z+h/2),(x,z+h/2+.16)]),4.40,4.6,lambda u,v,t:(u,t,v)); addbox(m,x-w/2-.03,x+w/2+.03,4.40,4.6,z-h/2-.05,z-h/2); dial(x,z+h/2-r-.05,r,4.41); 
    rod(br,(x,4.405,z+h/2-2*r-.07),(x,4.405,z-h/2+.10),.006,6); ball(br,.032,Vector((x,4.4,z-h/2+.09)),12)
boxclock(-2.55,1.62,.30,.58,wd,.12); boxclock(1.72,1.62,.32,.62,mt_,.125); boxclock(.0,2.30,.28,.52,co,.11)
# tall case clock (its pendulum is drawn live by the game)
LX=.38; lc=bmesh.new(); 
addbox(lc,LX-.27,LX+.27,4.16,4.58,0,.42); addbox(lc,LX-.31,LX+.31,4.12,4.58,0,.09); addbox(lc,LX-.30,LX+.30,4.13,4.58,.42,.47)
for x0,x1 in ((LX-.22,LX-.15),(LX+.15,LX+.22)): addbox(lc,x0,x1,4.22,4.56,.47,1.42)
addbox(lc,LX-.22,LX+.22,4.5,4.56,.47,1.42); addbox(lc,LX-.15,LX+.15,4.22,4.27,1.36,1.42); addbox(lc,LX-.15,LX+.15,4.22,4.27,.47,.53); addbox(lc,LX-.30,LX+.30,4.13,4.58,1.42,1.47); addbox(lc,LX-.26,LX+.26,4.17,4.58,1.47,1.98); addbox(lc,LX-.31,LX+.31,4.12,4.58,1.98,2.03); slab(lc,Polygon([(LX-.28,2.03),(LX+.28,2.03),(LX+.1,2.17),(LX,2.13),(LX-.1,2.17)]),4.16,4.4,lambda u,v,t:(u,t,v)); dial(LX,1.725,.185,4.165)
o=obj('longcase',lc,'oak2',bev=.01); bm=bmesh.new(); addbox(bm,LX-.15,LX+.15,4.49,4.5,.5,1.4); obj('caseback',bm,'ink')
obj('wd',wd,'wood',bev=.008); obj('mt',mt_,'mint',bev=.008); obj('co',co,'teal',bev=.008); obj('br',br,'brass',True); obj('fc',fc,'face'); obj('ik',ik,'ink')
# ---------- portrait ----------
PX,PZ=-1.62,1.0; PX=-.50; PZ=1.52; w,h=.60,.77; picture('portrait','build/loft/portrait.png',(PX-w/2,4.50,PZ-h/2),(PX+w/2,4.50,PZ-h/2),(PX+w/2,4.50,PZ+h/2),(PX-w/2,4.50,PZ+h/2))
bm=bmesh.new(); F=box(PX-w/2-.08,PZ-h/2-.08,PX+w/2+.08,PZ+h/2+.08).difference(box(PX-w/2,PZ-h/2,PX+w/2,PZ+h/2)); slab(bm,F,4.46,4.56,lambda u,v,t:(u,t,v)); obj('frame',bm,'brass',bev=.02)
# ---------- desk under the window ----------
bm=bmesh.new(); DX0,DX1,DY0,DY1=-2.92,-2.12,1.95,3.45; addbox(bm,DX0-.03,DX1+.05,DY0-.05,DY1+.05,.74,.79)
for x in (DX0+.05,DX1-.05):
    for y in (DY0+.05,DY1-.05): addbox(bm,x-.04,x+.04,y-.04,y+.04,0,.74)
addbox(bm,DX0+.02,DX1-.02,DY0+.9,DY1-.03,.42,.74); addbox(bm,DX0+.02,DX1-.02,DY0+.03,DY1-.03,.62,.74); addbox(bm,DX1-.02,DX1+.0,DY0+.95,DY1-.08,.46,.59)
o=obj('desk',bm,'oak2',bev=.012); bm=bmesh.new(); bk=bmesh.new()
Q=Vector((-2.42,2.5,.80)); R=Matrix.Translation(Q)@Matrix.Rotation(1.25,4,'Z')
bmesh.ops.create_cube(bk,size=1,matrix=R@Matrix.Diagonal((.46,.32,.02,1))); 
for s in (-1,1): bmesh.ops.create_cube(bm,size=1,matrix=R@Matrix.Translation((s*.112,0,.022))@Matrix.Rotation(-s*.06,4,'Y')@Matrix.Diagonal((.215,.30,.022,1)))
for i in range(6): bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((-2.62+random.uniform(-.12,.12),3.05+random.uniform(-.15,.2),.795+i*.002))@Matrix.Rotation(random.uniform(0,3),4,'Z')@Matrix.Diagonal((.2,.28,.0015,1)))
obj('journal',bm,'paper'); 
q=lambda x,y:tuple(R@Vector((x,y,.0405-.06*abs(x-.112)*(1 if x>.112 else -1)*.0+(.112-x)*.06))); picture('page','build/loft/page.png',q(.012,-.145),q(.212,-.145),q(.212,.145),q(.012,.145)); 
for i,(l,t) in enumerate(((.3,.05),(.27,.045),(.28,.06),(.22,.04))): bmesh.ops.create_cube(bk,size=1,matrix=Matrix.Translation((-2.72,3.26,.82+i*.052))@Matrix.Rotation(random.uniform(-.3,.3),4,'Z')@Matrix.Diagonal((.2,l,t,1)))
bm=bmesh.new(); L=(-2.66,2.12); lathe(bm,[(.09,0),(.09,.02),(.05,.035),(.06,.06),(.075,.1),(.05,.13),(.03,.14)],*L,.79,24); lathe(bm,[(.075,.33),(.03,.37),(.03,.40)],*L,.79,20); torus(bm,.05,.006,Matrix.Translation((*L,1.215))@Matrix.Rotation(math.pi/2,4,'X'),20,6); obj('lampb',bm,'brass',True)
bm=bmesh.new(); lathe(bm,[(.018,.15),(.024,.2),(.004,.28)],*L,.79,12); obj('flame',bm,'flame',True); light('lamp','POINT',(L[0]+.05,L[1],1.08),15,'#ffb25e').data.shadow_soft_size=.05
bm=bmesh.new(); lathe(bm,[(.035,0),(.045,.03),(.025,.05),(.028,.065)],-2.3,2.95,.79,14); rod(bm,(-2.3,2.95,.84),(-2.24,3.02,1.02),.006,5); obj('inkpot',bm,'ink',True)
bm=bmesh.new(); cx,cy=-1.72,2.6
for a,b in ((-.2,-.2),(.2,-.2),(.2,.2),(-.2,.2)): rod(bm,(cx+a*1.1,cy+b*1.1,0),(cx+a*.9,cy+b*.9,.46),.022)
addbox(bm,cx-.24,cx+.24,cy-.23,cy+.23,.45,.49)
for b in (-.19,.19): rod(bm,(cx+.2,cy+b,.47),(cx+.27,cy+b,1.0),.02)
for z in (.72,.84,.96): rod(bm,(cx+.235+(z-.72)*.13,cy-.19,z),(cx+.235+(z-.72)*.13,cy+.19,z),.022)
obj('chair',bm,'oak',True)
# ---------- bed, trunk, coat, shelf, rug, small things ----------
bm=bmesh.new(); BX0,BX1,BY0,BY1=1.85,2.92,1.9,4.1
for x in (BX0,BX1):
    for y,hh in ((BY0,.62),(BY1,1.05)): rod(bm,(x,y,0),(x,y,hh),.045); ball(bm,.06,Vector((x,y,hh+.03)),14)
for y,hh in ((BY0,.5),(BY1,.92)): addbox(bm,BX0,BX1,y-.02,y+.02,.22,hh)
addbox(bm,BX0,BX1,BY0,BY1,.22,.32); obj('bed',bm,'oak2',bev=.01); bm=bmesh.new(); addbox(bm,BX0+.03,BX1-.03,BY0+.05,BY1-.04,.32,.5); o=obj('mattress',bm,'cream',bev=.05,seg=4); bm=bmesh.new(); addbox(bm,BX0+.16,BX1-.16,BY1-.52,BY1-.1,.5,.62); obj('pillow',bm,'cream',bev=.055,seg=5)
bm=bmesh.new(); nx,ny=11,17
def qz(u,v): e=min(u,1-u); return .525+.012*math.sin(u*21)+.014*math.sin(v*17)-.0
for i in range(nx):
    for j in range(ny):
        P=lambda a,b:(lambda u,v:Vector((BX0-.06+(BX1-BX0+.12)*u,BY0+.02+1.62*v,qz(u,v)-(.34*max(0,(.09-u)/.09)**1 if u<.09 else 0))))(a/nx,b/ny); bm.faces.new([bm.verts.new(P(*k)) for k in ((i+.02,j+.02),(i+.98,j+.02),(i+.98,j+.98),(i+.02,j+.98))])
obj('quilt',bm,'quilt'); bm=bmesh.new(); addbox(bm,BX0-.035,BX1+.02,BY0+.03,BY0+1.63,.3,.518); obj('quiltbase',bm,'cream',bev=.03)
bm=bmesh.new(); addbox(bm,1.95,2.85,1.15,1.68,0,.36); obj('trunk',bm,'oak',bev=.015); bm=bmesh.new(); n=10; a=[[bm.verts.new((x,1.415+.275*math.cos(math.pi*i/n),.37+.15*math.sin(math.pi*i/n))) for i in range(n+1)] for x in (1.94,2.86)]
for i in range(n): bm.faces.new((a[0][i],a[1][i],a[1][i+1],a[0][i+1]))
[bm.faces.new(k) for k in a]; obj('trunklid',bm,'oak',True); bm=bmesh.new()
for x in (2.12,2.4,2.68): addbox(bm,x-.025,x+.025,1.13,1.16,0,.37); torus(bm,.285,.012,Matrix.Translation((x,1.415,.33))@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Diagonal((.75,1,1,1)),30,6)
addbox(bm,2.35,2.45,1.115,1.15,.28,.40); obj('straps',bm,'brass')
# his old coat on a hook: the same sea-blue as the portrait
bm=bmesh.new(); hx,hy=1.28,4.40; prof=[(.05,1.62),(.15,1.56),(.20,1.35),(.19,1.1),(.24,.72),(.27,.52)]; n=28; rings=[[bm.verts.new((hx+r*math.cos(a)*(1+.10*math.sin(a*6)*(1.7-z)),hy+.45*r*math.sin(a)*(1+.16*math.sin(a*5)*(1.7-z)),z)) for a in [2*math.pi*i/n for i in range(n)]] for r,z in prof]
for a,b in zip(rings,rings[1:]):
    for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
for s in (-1,1): lathe(bm,[(.07,.0),(.06,-.3),(.055,-.55)][::-1],hx+s*.2,hy,1.48,12)
obj('coat',bm,'teal',True); bm=bmesh.new(); [ball(bm,.016,Vector((hx-.03,hy-.10-.012*k,1.4-.14*k)),10) for k in range(5)]; rod(bm,(hx,4.55,1.68),(hx,4.42,1.66),.018); obj('buttons',bm,'brass',True)
bm=bmesh.new(); addbox(bm,2.55,2.98,-.35,1.0,0,.05); [addbox(bm,2.55,2.98,-.35,1.0,z,z+.035) for z in (.42,.80,1.18,1.52)]; addbox(bm,2.55,2.98,-.38,-.34,0,1.56); addbox(bm,2.55,2.98,1.0,1.04,0,1.56); obj('shelf',bm,'oak2',bev=.006)
for z in (.05,.455,.835):
    y=-.3
    while y<.93:
        t=random.uniform(.025,.06)
        if random.random()<.08: y+=.1; continue
        hh=random.uniform(.2,.31); d=random.uniform(.2,.3); addbox(bk,2.62,2.62+d,y,y+t,z,z+hh); y+=t+.003
obj('books',bk,'books',bev=.003)
bm=bmesh.new(); lathe(bm,[(.13,0),(.15,.02),(.15,.4),(.14,.4),(.135,.04)],-2.6,.75,0,20); obj('bin',bm,'oak',True); bm=bmesh.new()
for i in range(7): a=random.uniform(0,6.3); rod(bm,(-2.6+.05*math.cos(a),.75+.05*math.sin(a),.05),(-2.6+.12*math.cos(a),.75+.12*math.sin(a),random.uniform(.6,.85)),.022,10)
obj('charts',bm,'paper',True)
bm=bmesh.new(); cols=['teal','cream','coral','cream','teal']
for k,(r0,m) in enumerate(((1.12,'teal'),(.98,'cream'),(.90,'coral'),(.62,'cream'),(.54,'teal'))): b=bmesh.new(); lathe(b,[(r0,0),(r0,.012+.003*k)],-.15,1.35,.004,56,1.15,.92); obj('rug',b,m)
# model ship on the shelf top, plant
bm=bmesh.new(); b2=bmesh.new(); 
for i in range(12): t=i/11; w=.055*math.sin(math.pi*(.12+t*.8)); bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((2.75,.05+t*.5,1.62+.02*abs(t-.5)*2))@Matrix.Diagonal((w*2,.05,.07,1)))
for y,h in ((.2,.34),(.38,.42),(.52,.3)): rod(bm,(2.75,y,1.62),(2.75,y,1.66+h),.006,6); [b2.faces.new([b2.verts.new((2.75+q,y+.01,z)) for q,z in ((-.09,1.72+k*.13),(.09,1.72+k*.13),(.07,1.83+k*.13),(-.07,1.83+k*.13))]) for k in range(2)]
obj('ship',bm,'wood'); obj('sails',b2,'cream'); po=bmesh.new(); lf=bmesh.new(); plant(po,lf,-2.62,3.95,0,.75); plant(po,lf,-2.95,1.75,1.36,.0) if 0 else None; obj('pot',po,'pot',True); obj('lf',lf,'leaf')
# hatch and rail where you come in
bm=bmesh.new(); 
for x in (-2.75,-1.55): rod(bm,(x,.05,0),(x,.05,.85),.035); ball(bm,.05,Vector((x,.05,.88)),12)
rod(bm,(-2.75,.05,.8),(-1.55,.05,.8),.03); rod(bm,(-2.75,.05,.42),(-1.55,.05,.42),.022); obj('rail',bm,'oak2',True)
# ---------- light ----------
s=light('sun','SUN',(0,0,20),42,'#ffcf96',direction=SUN); s.data.angle=.012
hidden(light('win','AREA',(-3.05,WY,WZ),70,'#bfe0ee',(.9,.9),(1,-.1,-.3))); hidden(light('fill','AREA',(.6,-2.9,2.9),190,'#ffe0bd',(5,1.5),(0,1,-.45))); hidden(light('fill2','AREA',(2.6,1,3.0),45,'#ffcf9c',(2,3),(-.6,.2,-1)))
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=lin('#cfe6ea'); bg.inputs[1].default_value=1.6
finish('loft',CAM,TGT,VFOV,RES,SUN,72,grid=(-3,-1.6,3,4.6,.05,lambda x,y:0.0),beam=((-3,-3,0),(3,4.6,3.2),(4,13)))
