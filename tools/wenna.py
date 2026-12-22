"""Wenna's house: one room, a stove, and every lamp her gran ever mended. usage: python3 wenna.py <preview|final|depth|albedo|light>"""
from lib import *
import cairocffi as cairo
CAM=(-1.45,-6.7,4.45); TGT=(.10,2.4,1.02); VFOV=29.5; RES=(1620,1080); SUN=(.35,.45,-.82); os.makedirs('build/wenna',exist_ok=True); random.seed(21)
M['lime']=stone('lime','#d3c4a8','#e6d8bd','#f1e7d0',.9,scale=1.0,bs=.3); M['oak']=plain('oak','#5f3d26',.6,0,.5,bs=.4); M['oak2']=plain('oak2','#94643c',.45,0,.4,bs=.2); M['plank']=islandmat('plank',['#7c5a3a','#6b4b30','#8d6a45','#5f4229','#80603f'],.5)
M['board']=islandmat('board',['#3f7f7c','#478a85','#39746f','#4f938c'],.6); M['brick']=islandmat('brick',['#a4553a','#b56546','#8f4731','#c0745a'],.8); M['copper']=plain('copper','#c9724a',.28,1,.2); M['flame']=plain('flame','#ffc57a',.4,0,0,14); M['fire']=plain('fire','#ff7a2a',.5,0,.3,9); M['ink']=plain('inkm','#1b1d22',.6)
for k,v in dict(cream='#efe6d3',coral='#d9583e',blue='#2f6fa3',yellow='#dd9f2e',ginger='#c97a35',white='#f4efe4',green='#4f7f4a',rope='#c9b184').items(): M[k]=plain(k,v,.75,0,.2)
M['quilt']=islandmat('quilt',['#dd9f2e','#e2c998','#c9563c','#efe6d3','#3f8f95','#7a4a62'],.95); M['off']=plain('off','#aeb6aa',.12,0,.1); M['shadeR']=plain('shadeR','#e06a4a',.4,0,0,1.6); M['shadeT']=plain('shadeT','#58b0a4',.4,0,0,1.3); M['shadeW']=plain('shadeW','#ffd79a',.4,0,0,3)
def imgmat(name,path):
    def f(nt,p): t=N(nt,'ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(path)); nt.links.new(N(nt,'ShaderNodeUVMap').outputs[0],t.inputs[0]); nt.links.new(t.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.9
    return mat(name,f)
def picture(name,path,a,b,c,d):
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new(v) for v in (a,b,c,d)]); uv=bm.loops.layers.uv.new()
    for l,q in zip(f.loops,((0,0),(1,0),(1,1),(0,1))): l[uv].uv=q
    obj(name,bm,imgmat(name,path))
def draw(path,k,W=240,H=180):                       # a child's crayon drawings
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(s); hx=lambda h:c.set_source_rgb(*[int(h[i:i+2],16)/255 for i in (1,3,5)]); hx('#f3ead6'); c.paint(); c.set_line_cap(1); c.set_line_width(9)
    if k==0: hx('#3a86a8'); [(c.move_to(10,120+i*16),[c.curve_to(10+j*56+18,106+i*16,10+j*56+38,136+i*16,10+j*56+56,120+i*16) for j in range(4)],c.stroke()) for i in range(4)]; hx('#8a949c'); c.move_to(120,112); c.line_to(120,60); c.stroke(); c.move_to(120,64); c.line_to(98,112); c.line_to(142,112); c.close_path(); c.fill(); c.arc(120,46,15,0,7); c.fill()      # the woman in grey, standing on the sea
    if k==1: hx('#e0a02e'); c.arc(120,80,34,0,7); c.fill(); [(c.move_to(120+46*math.cos(a),80+46*math.sin(a)),c.line_to(120+66*math.cos(a),80+66*math.sin(a)),c.stroke()) for a in [i*.785 for i in range(8)]]; hx('#40362c'); c.move_to(120,116); c.line_to(120,172); c.stroke()
    if k==2: hx('#8a939a'); [(c.move_to(x-34,y-14),c.curve_to(x-20,y-26,x-8,y-10,x,y),c.curve_to(x+8,y-10,x+20,y-26,x+34,y-14),c.stroke()) for x,y in ((60,60),(140,40),(170,96),(80,120))]; hx('#d9583e'); c.arc(140,150,9,0,7); c.fill()
    s.write_to_png(path)
for k in range(3): draw(f'build/wenna/d{k}.png',k)
# ---------- shell ----------
bm=bmesh.new(); x=-3.1
while x<3.1:
    w=random.uniform(.18,.25); y=-3.1-random.random()
    while y<4.45: L=random.uniform(1.3,2.4); addbox(bm,x+.004,x+w-.004,max(-3.1,y)+.004,min(4.45,y+L)-.004,-.05,random.uniform(-.004,.004)); y+=L
    x+=w
obj('floor',bm,'plank',bev=.006); bm=bmesh.new(); addbox(bm,-3.4,3.4,-3.2,4.8,-.3,-.045); obj('sub',bm,'ink')
WX,WZ,WW,WH=-1.72,1.20,1.10,1.05; bm=bmesh.new(); W=box(-3.1,-.1,3.1,4.6).difference(box(WX-WW/2,WZ,WX+WW/2,WZ+WH)); slab(bm,W,4.4,4.75,lambda u,v,t:(u,t,v)); addbox(bm,-3.4,-3.0,-1.3,4.75,-.1,4.6); addbox(bm,3.0,3.4,-1.3,4.75,-.1,4.6); obj('walls',bm,'lime')
bm=bmesh.new(); addbox(bm,-3.5,3.5,-3.3,4.8,3.15,3.3); addbox(bm,-3.6,3.6,-3.4,-3.3,-.1,4.8); addbox(bm,-3.6,3.6,-3.4,5,4.6,4.8); addbox(bm,-3.6,-3.38,-3.4,5,-.1,4.8); addbox(bm,3.38,3.6,-3.4,5,-.1,4.8); addbox(bm,-3.4,-3.0,-3.4,-1.3,-.1,4.6); addbox(bm,3.0,3.4,-3.4,-1.3,-.1,4.6); o=obj('ceiling',bm,'lime'); o.visible_camera=False
bm=bmesh.new(); x=-2.98
while x<2.95:                                      # painted boards to waist height
    if not .72<x+.07<2.12: addbox(bm,x+.004,x+.136,4.36,4.41,.1,1.02)
    x+=.14
y=-1.2
while y<4.35: addbox(bm,-3.01,-2.96,y+.004,y+.136,.1,1.02); addbox(bm,2.96,3.01,y+.004,y+.136,.1,1.02); y+=.14
obj('boards',bm,'board',bev=.006); bm=bmesh.new()
for a in ((-3,.72,4.33,4.42,1.02,1.09),(2.12,3,4.33,4.42,1.02,1.09),(-3.02,-2.93,-1.2,4.4,1.02,1.09),(2.93,3.02,-1.2,4.4,1.02,1.09),(-3,.72,4.34,4.4,0,.1),(2.12,3,4.34,4.4,0,.1),(-3.02,-2.94,-1.2,4.4,0,.1),(2.94,3.02,-1.2,4.4,0,.1),(-3,3,4.26,4.42,2.72,2.90),(-3.02,-2.84,-1.6,4.4,2.86,3.02),(2.84,3.02,-1.6,4.4,2.86,3.02),(-.38,-.22,4.28,4.42,0,3.1),(2.80,3.0,4.22,4.42,0,3.1),(-3,-2.82,4.24,4.42,0,3.1)): addbox(bm,*a)
addbox(bm,-3,3,2.62,2.78,2.98,3.14); addbox(bm,2.84,3.02,2.92,3.10,0,3.0)
obj('timber',bm,'oak',bev=.015)
bm=bmesh.new(); [addbox(bm,*a) for a in ((WX-WW/2-.09,WX+WW/2+.09,4.30,4.42,WZ-.1,WZ),(WX-WW/2-.08,WX+WW/2+.08,4.33,4.42,WZ+WH,WZ+WH+.09),(WX-WW/2-.08,WX-WW/2,4.33,4.42,WZ,WZ+WH),(WX+WW/2,WX+WW/2+.08,4.33,4.42,WZ,WZ+WH),(WX-.02,WX+.02,4.5,4.54,WZ,WZ+WH),(WX-WW/2,WX+WW/2,4.5,4.54,WZ+WH*.5-.02,WZ+WH*.5+.02))]; obj('winframe',bm,'cream',bev=.008)
for s in (-1,1):                                   # curtains
    b=bmesh.new(); vs=[[b.verts.new((WX+s*(WW/2+.10-.26*i/12),4.28+.03*math.sin(i*1.9),WZ+WH+.12-(WH+.2)*j/8)) for j in range(9)] for i in range(13)]; [b.faces.new((vs[i][j],vs[i+1][j],vs[i+1][j+1],vs[i][j+1])) for i in range(12) for j in range(8)]; obj('curtain',b,'yellow',True)
b=bmesh.new(); rod(b,(WX-.8,4.27,WZ+WH+.14),(WX+.8,4.27,WZ+WH+.14),.015); obj('crod',b,'brass',True)
# ---------- stove ----------
SX=1.42; bm=bmesh.new()
for r in range(int(1.97/.10)):
    z=r*.10; x=.74-(.12 if r%2 else 0)
    while x<2.10:
        a,b_=max(.74,x),min(2.10,x+.24); x+=.24
        if b_-a<.03 or (1.02<(a+b_)/2<1.82 and .22<z<.92): continue
        addbox(bm,a+.004,b_-.004,3.72,4.45,z+.004,z+.096)
obj('brick',bm,'brick',bev=.007); bm=bmesh.new(); addbox(bm,.75,2.09,3.75,4.45,0,1.96); W=box(.75,0,2.09,1.96).difference(box(1.02,.22,1.82,.94)); bm.free(); bm=bmesh.new(); slab(bm,W,3.735,4.44,lambda u,v,t:(u,t,v)); obj('mortar',bm,'lime')
bm=bmesh.new(); addbox(bm,.66,2.18,3.60,4.42,1.96,2.05); addbox(bm,.70,2.14,3.42,3.78,-.0,.07); obj('mantel',bm,'oak',bev=.02); bm=bmesh.new(); addbox(bm,1.0,1.84,4.2,4.42,.2,.95); obj('soot',bm,'ink')
b=bmesh.new(); [rod(b,(1.12+.1*i,3.86,.30+.05*(i%2)),(1.2+.1*i,4.14,.34),.04,9) for i in range(6)]; obj('logs',b,'oak',True); b=bmesh.new()
for i in range(9): x=1.14+.065*i; h=(.16,.26,.2,.34,.42,.3,.36,.2,.14)[i]; lathe(b,[(.035,0),(.05,h*.3),(.025,h*.7),(.003,h)],x,3.98+.04*math.sin(i*2),.34,10)
obj('fire',b,'fire',True); light('fire','POINT',(SX,3.78,.55),34,'#ff8a3c').data.shadow_soft_size=.15
b=bmesh.new(); lathe(b,[(.02,.0),(.15,.02),(.18,.10),(.16,.20),(.10,.24),(.05,.25),(.03,.29)],SX,3.95,.98-.28,24); torus(b,.12,.010,Matrix.Translation((SX,3.95,.98-.05))@Matrix.Rotation(math.pi/2,4,'X'),24,6); obj('kettle',b,'copper',True); b=bmesh.new(); rod(b,(1.02,3.95,.985),(1.82,3.95,.985),.014); obj('spit',b,'dark',True)
# ---------- lamps, dozens of them ----------
br=bmesh.new(); G={k:bmesh.new() for k in ('off','shadeW','shadeR','shadeT')}; nl=0
def oil(x,y,z,s,g):
    lathe(br,[(.075*s,0),(.075*s,.02*s),(.035*s,.04*s),(.03*s,.07*s),(.06*s,.10*s),(.065*s,.14*s),(.03*s,.18*s)],x,y,z,14); lathe(G[g],[(.035*s,.18*s),(.055*s,.24*s),(.04*s,.31*s),(.026*s,.42*s)],x,y,z,12)
def storm(x,y,z,s,g):
    lathe(br,[(.08*s,0),(.08*s,.04*s),(.05*s,.07*s)],x,y,z,12); lathe(br,[(.07*s,.25*s),(.05*s,.31*s),(.02*s,.33*s)],x,y,z,12); lathe(G[g],[(.045*s,.07*s),(.065*s,.15*s),(.045*s,.25*s)],x,y,z,12); torus(br,.075*s,.006*s,Matrix.Translation((x,y,z+.34*s))@Matrix.Rotation(math.pi/2,4,'X'),16,5); [rod(br,(x+q*.075*s,y,z+.04*s),(x+q*.07*s,y,z+.28*s),.006*s,5) for q in (-1,1)]
def globe_(x,y,z,s,g): lathe(br,[(.07*s,0),(.06*s,.03*s),(.025*s,.05*s),(.025*s,.12*s),(.05*s,.15*s)],x,y,z,14); bmesh.ops.create_uvsphere(G[g],u_segments=16,v_segments=10,radius=.085*s,matrix=Matrix.Translation((x,y,z+.225*s)))
kinds=(oil,storm,globe_); bm=bmesh.new(); spots=[]
for z in (1.28,1.74,2.20):                           # shelves on the back wall
    addbox(bm,-.98+.0,.62,4.12,4.40,z-.035,z); [slab(bm,Polygon([(4.4,z-.035),(4.16,z-.035),(4.4,z-.2)]),x-.02,x+.02,lambda u,v,t:(t,u,v)) for x in (-.86,.50)]
    for i in range(6): spots.append((-.84+i*.268,4.25,z,random.uniform(.80,1.05)))
for z in (1.35,1.85):                                # and on the left wall
    addbox(bm,-3.0,-2.72,.55,2.55,z-.035,z)
    for i in range(6): spots.append((-2.86,.72+i*.33,z,random.uniform(.8,1.05)))
for x in (.86,1.14,1.70,1.98): spots.append((x,4.05,2.05,random.uniform(.85,1.05)))
obj('shelves',bm,'oak2',bev=.006); pat=['shadeW','off','off','shadeR','off','shadeW','off','shadeT','off','off','shadeW','off','off','shadeR']
for i,(x,y,z,s) in enumerate(spots):
    g=pat[(i*5+i//6)%14]; kinds[(i*7+i//3)%3](x,y,z,s,g)
    if g!='off': light('l','POINT',(x+(.14 if x<-2 else 0),y-(.0 if x<-2 else .15),z+.24),2.6,{'shadeW':'#ffbf70','shadeR':'#ff8058','shadeT':'#7fd6c6'}[g]).data.shadow_soft_size=.05
for i,(x,y,z,g) in enumerate(((-2.35,2.7,2.18,'off'),(-1.15,2.7,2.42,'shadeW'),(2.25,2.7,2.30,'shadeT'))):
    storm(x,y,z,1.25,g); rod(br,(x,y,z+.5),(x,y,3.0),.006,5)
    if g!='off': light('h','POINT',(x,y,z+.12),11 if g=='shadeW' else 6,{'shadeW':'#ffbf70','shadeR':'#ff8058','shadeT':'#7fd6c6'}[g]).data.shadow_soft_size=.06
# ---------- work table ----------
bm=bmesh.new(); TX0,TX1,TY0,TY1=-1.35,.15,1.75,2.55; addbox(bm,TX0,TX1,TY0,TY1,.70,.76); [addbox(bm,x-.04,x+.04,y-.04,y+.04,0,.7) for x in (TX0+.1,TX1-.1) for y in (TY0+.1,TY1-.1)]; addbox(bm,TX0+.1,TX1-.1,TY0+.06,TY0+.1,.58,.70); addbox(bm,TX0+.1,TX1-.1,TY1-.1,TY1-.06,.58,.70); obj('table',bm,'oak2',bev=.012)
oil(-1.1,2.3,.76,1.15,'shadeW'); light('t','POINT',(-1.1,2.12,1.10),7,'#ffbf70').data.shadow_soft_size=.05; storm(-.62,2.25,.76,1,'off'); storm(-.12,2.36,.76,.9,'off')
b=bmesh.new(); [torus(b,.05,.008,Matrix.Translation((x,y,.768)),20,6) for x,y in ((-.8,1.92),(-.42,1.98),(-.3,1.88))]; rod(b,(-.95,1.88,.775),(-.72,1.86,.775),.012,8); rod(b,(-.55,2.02,.772),(-.50,1.85,.772),.008,6); obj('parts',b,'brass',True); b=bmesh.new(); lathe(b,[(.07,0),(.075,.12),(.06,.13),(.02,.14),(.018,.20)],.0,1.95,.76,16); obj('oilcan',b,'copper',True)
b=bmesh.new(); cx,cy=-.55,1.38; lathe(b,[(.18,.42),(.18,.46)],cx,cy,0,20); [rod(b,(cx+.12*math.cos(a),cy+.12*math.sin(a),.43),(cx+.18*math.cos(a),cy+.18*math.sin(a),0),.02) for a in (.5,2.07,3.64,5.2)]; obj('stool',b,'oak',True)
# ---------- bunk, height marks, cat, things ----------
bm=bmesh.new(); X0,X1,Y0,Y1=1.95,2.95,.55,2.55
for x in (X0,X1):
    for y in (Y0,Y1): addbox(bm,x-.04,x+.04,y-.04,y+.04,0,1.0)
addbox(bm,X0,X1,Y0,Y1,.28,.38); addbox(bm,X0,X1,Y1-.03,Y1+.02,.38,.95); addbox(bm,X0-.01,X0+.03,Y0,Y1,.38,.52); addbox(bm,X0,X1,Y0-.02,Y0+.03,.38,.70); obj('bed',bm,'oak2',bev=.012); bm=bmesh.new(); addbox(bm,X0+.04,X1-.03,Y0+.04,Y1-.04,.38,.54); obj('matt',bm,'cream',bev=.05,seg=4); bm=bmesh.new(); addbox(bm,X0+.18,X1-.14,Y1-.48,Y1-.1,.54,.66); obj('pillow',bm,'coral',bev=.055,seg=5)
bm=bmesh.new(); nx,ny=9,14
for i in range(nx):
    for j in range(ny): P=lambda a,b:(lambda u,v:Vector((X0-.01+(X1-X0-.0)*u,Y0+.05+1.40*v,.565+.012*math.sin(u*21)+.014*math.sin(v*17)-.16*max(0,(.08-u)/.08))))(a/nx,b/ny); bm.faces.new([bm.verts.new(P(*k)) for k in ((i+.02,j+.02),(i+.98,j+.02),(i+.98,j+.98),(i+.02,j+.98))])
obj('quilt',bm,'quilt')
b=bmesh.new(); rb=bmesh.new()                       # pencil marks up the corner post; the top one is higher than she is
for i,z in enumerate((.78,.86,.95,1.03,1.12,1.19,1.27,1.34,1.47)): addbox(b,2.828,2.842,2.93,2.93+(.15 if i==8 else .10),z-.006,z+.007); addbox(b,2.828,2.842,3.045,3.085,z+.016,z+.027)
obj('marks',b,'ink'); bow=bmesh.new(); ball(bow,.028,Vector((2.82,3.00,1.53)),10); [bmesh.ops.create_uvsphere(bow,u_segments=10,v_segments=6,radius=1,matrix=Matrix.Translation((2.82,3.00+q*.05,1.545))@Matrix.Rotation(q*.4,4,'X')@Matrix.Diagonal((.015,.048,.028,1))) for q in (-1,1)]; obj('ribbon',bow,'coral',True)
for k,(x,z,r) in enumerate(((2.35,1.86,.05),(1.62,1.70,-.07),(1.02,1.92,.04))):
    w,h=.60,.45; q=lambda u,v:(2.985,x-u*math.cos(r)+v*math.sin(r),z+u*math.sin(r)+v*math.cos(r)); picture(f'draw{k}',f'build/wenna/d{k}.png',q(-w/2,-h/2),q(w/2,-h/2),q(w/2,h/2),q(-w/2,h/2))
cx,cy=.55,2.95; b=bmesh.new(); E=lambda c,r,rot=0:bmesh.ops.create_uvsphere(b,u_segments=22,v_segments=14,radius=1,matrix=Matrix.Translation(c)@Matrix.Rotation(rot,4,'Z')@Matrix.Diagonal((*r,1)))
E((cx,cy,.11),(.21,.15,.11),.3); E((cx-.17,cy-.09,.12),(.085,.08,.075)); [lathe(b,[(.028,0),(.002,.055)],cx-.20+q*.075,cy-.09+q*.02,.175,8) for q in (0,1)]; pts=[Vector((cx+.20*math.cos(a),cy+.02+.17*math.sin(a)-.02,.04)) for a in [-.2-.28*i for i in range(9)]]; [rod(b,p,q,.026,8) for p,q in zip(pts,pts[1:])]; [ball(b,.026,p,8) for p in pts]; obj('cat',b,'ginger',True)      # asleep by the stove
b=bmesh.new(); [lathe(b,[(r,.0),(r,.012+.003*k)],-.2,.55,.004,48,1.25,.80) for k,r in ((0,.85),)]; obj('rug',b,'blue'); b=bmesh.new(); lathe(b,[(.72,0),(.72,.018)],-.2,.55,.004,48,1.25,.80); obj('rug2',b,'cream'); b=bmesh.new(); lathe(b,[(.60,0),(.60,.021)],-.2,.55,.004,48,1.25,.80); obj('rug3',b,'yellow'); b=bmesh.new(); lathe(b,[(.30,0),(.30,.024)],-.2,.55,.004,48,1.25,.80); obj('rug4',b,'blue')
b=bmesh.new(); hp=bmesh.new(); barrel(b,hp,-2.62,3.75,0,.8); barrel(b,hp,-2.05,3.95,0,.6); obj('barrels',b,'oak2',True); obj('hoops',hp,'dark',True); b=bmesh.new(); crate(b,2.55,.0,.5,0,.15); crate(b,2.5,3.4,.55,0,-.1); obj('crates',b,'wood',bev=.01)
po=bmesh.new(); lf=bmesh.new(); fl=bmesh.new(); plant(po,lf,WX+.2,4.30,WZ-.0,.30,fl); plant(po,lf,-2.66,.15,0,.7); obj('pots',po,'pot',True); obj('leaves',lf,'leaf'); obj('flowers',fl,'coral')
b=bmesh.new(); lathe(b,[(.10,1.62),(.17,1.5),(.20,1.2),(.24,.95)][::-1],2.42,4.30,0,18,1,.4); obj('raincoat',b,'yellow',True)
obj('lampbrass',br,'brass',True); [obj('glass_'+k,g,k,True) for k,g in G.items()]
# ---------- light ----------
hidden(light('win','AREA',(WX,4.55,WZ+WH/2),26,'#7f9ee6',(WW,WH),(.2,-1,-.35))); hidden(light('fill','AREA',(-.4,-2.9,2.8),105,'#ffd9b0',(5,1.5),(0,1,-.45))); hidden(light('fill2','AREA',(0,1.5,3.05),55,'#ffcf9c',(4,3),(0,.1,-1)))
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=lin('#4a68a8'); bg.inputs[1].default_value=.8
finish('wenna',CAM,TGT,VFOV,RES,SUN,72)
