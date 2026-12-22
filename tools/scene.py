"""Observatory hall: one fixed-camera room, built and rendered with Blender (bpy).
usage: python3 scene.py <preview|final|depth>   outputs land in build/"""
import bpy, bmesh, math, random, sys, json, os
from mathutils import Vector, Matrix
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'build')
MODE=sys.argv[1] if len(sys.argv)>1 else 'preview'
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)

# ---------- shared layout (also used by the game) ----------
SUN=Vector((1.0,-.30,-.62)).normalized()
WIN=dict(x=-8.0,ys=[-9.5,-6,-2.5,1,4.5,8],half=.88,sill=1.5,spring=4.75)
COLS=[(sx*4.4,y) for sx in (-1,1) for y in (-7,-3,1,5)]
CR=.40
CH=(2.05,4.25); BR=1.35; WATER=-.17
CAM=Vector((2.6,-15.2,6.5)); TGT=Vector((-.75,2.4,1.55)); VFOV=31.0
RES=(1920,1280)

# ---------- materials ----------
def mat(name,build):
    m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial'); p=nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(p.outputs[0],o.inputs[0]); build(nt,p); return m
def N(nt,t,**k):
    n=nt.nodes.new(t)
    for a,b in k.items(): setattr(n,a,b)
    return n
def ramp(nt,fac,stops):
    r=N(nt,'ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for i,(p,c) in enumerate(stops): e[i].position=p; e[i].color=lin(c)
    nt.links.new(fac,r.inputs[0]); return r.outputs[0]
def mixc(nt,f,a,b,mode='MIX'):
    m=N(nt,'ShaderNodeMix',data_type='RGBA',blend_type=mode)
    if isinstance(f,(int,float)): m.inputs[0].default_value=f
    else: nt.links.new(f,m.inputs[0])
    for i,v in ((6,a),(7,b)):
        if isinstance(v,tuple): m.inputs[i].default_value=v
        else: nt.links.new(v,m.inputs[i])
    return m.outputs[2]
def noise(nt,scale,detail=6,rough=.6,co=None):
    n=N(nt,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough
    c=co or N(nt,'ShaderNodeNewGeometry').outputs['Position']; nt.links.new(c,n.inputs['Vector']); return n.outputs[0]
def bump(nt,p,h,strength=.3,dist=.02):
    b=N(nt,'ShaderNodeBump'); b.inputs['Strength'].default_value=strength; b.inputs['Distance'].default_value=dist
    nt.links.new(h,b.inputs['Height']); nt.links.new(b.outputs[0],p.inputs['Normal'])
def grime(nt,col,dark='#4b4438',dist=.55,amt=.75):
    ao=N(nt,'ShaderNodeAmbientOcclusion'); ao.samples=4; ao.inputs['Distance'].default_value=dist
    r=N(nt,'ShaderNodeMapRange'); r.inputs[1].default_value=.35; r.inputs[2].default_value=.95; r.inputs[3].default_value=amt; r.inputs[4].default_value=0
    nt.links.new(ao.outputs['AO'],r.inputs[0]); return mixc(nt,r.outputs[0],col,mixc(nt,1.0,col,lin(dark),'MULTIPLY'))
def stone(name,a,b,c,rough=.8,island=False,scale=1.6,bs=.35,gr=True):
    def f(nt,p):
        n=noise(nt,scale); col=ramp(nt,n,[(.3,a),(.52,b),(.72,c)])
        if island:
            g=N(nt,'ShaderNodeNewGeometry'); r=ramp(nt,g.outputs['Random Per Island'],[(0,'#a99f8e'),(.35,'#d8cfbe'),(.7,'#efe7d6'),(1,'#c0b9ab')])
            col=mixc(nt,.75,col,r,'MULTIPLY')
        if gr: col=grime(nt,col)
        nt.links.new(col,p.inputs['Base Color']); p.inputs['Roughness'].default_value=rough
        bump(nt,p,noise(nt,14,8,.65),bs,.02)
    return mat(name,f)
def plain(name,col,rough=.6,metal=0,var=.0,emit=0,bs=0,coat=0):
    def f(nt,p):
        if var:
            c=mixc(nt,noise(nt,5),lin(col),tuple(x*(1-var) for x in lin(col)[:3])+(1,)); nt.links.new(c,p.inputs['Base Color'])
        else: p.inputs['Base Color'].default_value=lin(col)
        p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; p.inputs['Coat Weight'].default_value=coat
        if emit: p.inputs['Emission Color'].default_value=lin(col); p.inputs['Emission Strength'].default_value=emit
        if bs: bump(nt,p,noise(nt,30,6),bs,.01)
    return mat(name,f)
def islandmat(name,cols,rough=.7,sheen=0,trans=0):
    def f(nt,p):
        g=N(nt,'ShaderNodeNewGeometry'); r=ramp(nt,g.outputs['Random Per Island'],[(i/(len(cols)-1),c) for i,c in enumerate(cols)])
        nt.links.new(r,p.inputs['Base Color']); p.inputs['Roughness'].default_value=rough
    return mat(name,f)
def brickwall(nt,p):
    g=N(nt,'ShaderNodeNewGeometry'); sep=N(nt,'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'],sep.inputs[0])
    add=N(nt,'ShaderNodeMath',operation='ADD'); nt.links.new(sep.outputs[0],add.inputs[0]); nt.links.new(sep.outputs[1],add.inputs[1])
    cb=N(nt,'ShaderNodeCombineXYZ'); nt.links.new(add.outputs[0],cb.inputs[0]); nt.links.new(sep.outputs[2],cb.inputs[1])
    b=N(nt,'ShaderNodeTexBrick'); nt.links.new(cb.outputs[0],b.inputs['Vector'])
    b.inputs['Scale'].default_value=1; b.inputs['Brick Width'].default_value=1.15; b.inputs['Row Height'].default_value=.46; b.inputs['Mortar Size'].default_value=.012; b.inputs['Mortar Smooth'].default_value=.3
    b.inputs['Color1'].default_value=lin('#d9cbb0'); b.inputs['Color2'].default_value=lin('#bfae92'); b.inputs['Mortar'].default_value=lin('#a59780')
    c=mixc(nt,.8,b.outputs['Color'],ramp(nt,noise(nt,.9),[(.3,'#b9ac98'),(.5,'#efe6d6'),(.75,'#fff8ea')]),'MULTIPLY')
    nt.links.new(grime(nt,c,dist=.6,amt=.5),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.88
    h=N(nt,'ShaderNodeMath',operation='MULTIPLY_ADD'); nt.links.new(b.outputs['Fac'],h.inputs[0]); h.inputs[1].default_value=-1.2; nt.links.new(noise(nt,11,8,.65),h.inputs[2])
    bump(nt,p,h.outputs[0],.45,.025)
def watermat(nt,p):
    g=N(nt,'ShaderNodeNewGeometry')
    col=ramp(nt,noise(nt,1.1,3),[(.3,'#0e6f74'),(.55,'#1c9a96'),(.8,'#4cc5b4')]); nt.links.new(col,p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=.06; p.inputs['IOR'].default_value=1.33
    nt.links.new(col,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.45
    bump(nt,p,noise(nt,3.2,3,.5),.35,.05)
def rugmat(nt,p):
    tc=N(nt,'ShaderNodeTexCoord'); sep=N(nt,'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sep.inputs[0])
    def edge(o,k):
        a=N(nt,'ShaderNodeMath',operation='SUBTRACT'); nt.links.new(o,a.inputs[0]); a.inputs[1].default_value=.5
        b=N(nt,'ShaderNodeMath',operation='ABSOLUTE'); nt.links.new(a.outputs[0],b.inputs[0])
        c=N(nt,'ShaderNodeMath',operation='SUBTRACT'); c.inputs[0].default_value=.5; nt.links.new(b.outputs[0],c.inputs[1])
        d=N(nt,'ShaderNodeMath',operation='MULTIPLY'); nt.links.new(c.outputs[0],d.inputs[0]); d.inputs[1].default_value=k; return d.outputs[0]
    m=N(nt,'ShaderNodeMath',operation='MINIMUM'); nt.links.new(edge(sep.outputs[0],1.9),m.inputs[0]); nt.links.new(edge(sep.outputs[1],4.6),m.inputs[1])
    r=ramp(nt,m.outputs[0],[(0,'#d8c48e'),(.07,'#1d5560'),(.15,'#d8c48e'),(.18,'#24707a')]); r.node.color_ramp.interpolation='CONSTANT'
    w=N(nt,'ShaderNodeTexVoronoi'); w.inputs['Scale'].default_value=3.4; w.distance='MANHATTAN'; nt.links.new(N(nt,'ShaderNodeNewGeometry').outputs['Position'],w.inputs['Vector']); w.inputs['Randomness'].default_value=0
    c=mixc(nt,.35,r,ramp(nt,w.outputs['Distance'],[(.0,'#e8d7a4'),(.3,'#cfe0d8'),(.34,'#ffffff')]),'MULTIPLY')
    nt.links.new(c,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.95; bump(nt,p,noise(nt,60,2),.5,.01)
def glass(nt,p):
    nt.nodes.remove(p); e=N(nt,'ShaderNodeEmission'); o=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]
    c=ramp(nt,noise(nt,.7,3),[(.3,'#bfe6ea'),(.55,'#eef7ee'),(.8,'#ffeccb')]); nt.links.new(c,e.inputs[0]); e.inputs[1].default_value=2.2; nt.links.new(e.outputs[0],o.inputs[0])
M=dict(
 floor=stone('floor','#b5a488','#d3c4a6','#e4d8bf',.55,True), trim=stone('trim','#b7a98f','#d9ccb2','#ece2cd',.7),
 col=stone('col','#c3b59b','#e0d4bc','#f0e8d6',.6,scale=2.4), wall=mat('wall',brickwall), water=mat('water',watermat),
 rug=mat('rug',rugmat), glass=mat('glass',glass), brass=plain('brass','#d9a441',.26,1,.25), dark=plain('iron','#2c2a2b',.45,.8),
 wood=plain('wood','#7a4b2b',.55,0,.5,bs=.3), wood2=plain('wood2','#4e2f20',.5,0,.5,bs=.3),
 leaf=islandmat('leaf',['#2f5d2a','#4b7f33','#6f9c3d','#39692f','#8db04c'],.55), pot=plain('pot','#b5633c',.75,0,.35,bs=.2),
 books=islandmat('books',['#7b2d26','#23545b','#c49a4a','#3c4a2e','#d9ccb2','#4a2f45','#a4552f','#1f3b46'],.7),
 banner=plain('banner','#1f6270',.9,0,.25), gold=plain('gold','#dcbf77',.8), globe=None,
 pa=plain('pa','#c9563c',.45,0,.4), pb=plain('pb','#3f8f95',.4,0,.4), pc=plain('pc','#e6dcc4',.5,0,.4), sun=plain('sunball','#ffd9a0',.4,0,0,3.0))
def globemat(nt,p):
    n=noise(nt,2.1,7,.55); c=ramp(nt,n,[(.0,'#2b6f7d'),(.5,'#3f8c94'),(.52,'#cdb27a'),(.7,'#8c8a4c')]); nt.links.new(c,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.3; p.inputs['Coat Weight'].default_value=.5
M['globe']=mat('globe',globemat)

# ---------- geometry helpers ----------
def obj(name,bm,m,smooth=False,bev=0,seg=2,angle=.6):
    me=bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); S.collection.objects.link(o); me.materials.append(M[m] if isinstance(m,str) else m)
    if smooth:
        for f in me.polygons: f.use_smooth=True
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=angle
        for f in me.polygons: f.use_smooth=True
        w=o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def addbox(bm,x0,x1,y0,y1,z0,z1,rot=0,tilt=0):
    c=Vector(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)); mt=Matrix.Translation(c)@Matrix.Rotation(rot,4,'Z')@Matrix.Rotation(tilt,4,'X')@Matrix.Diagonal((x1-x0,y1-y0,z1-z0,1))
    bmesh.ops.create_cube(bm,size=1,matrix=mt)
def lathe(bm,prof,cx,cy,cz=0,n=28,sx=1,sy=1):
    rings=[[bm.verts.new((cx+r*math.cos(a)*sx,cy+r*math.sin(a)*sy,cz+z)) for a in [2*math.pi*i/n for i in range(n)]] for r,z in prof]
    for a,b in zip(rings,rings[1:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    bm.faces.new(rings[-1]); bm.faces.new(rings[0][::-1])
def slab(bm,poly,t0,t1,to3):
    """extrude a shapely polygon between t0 and t1; to3(u,v,t)->xyz"""
    polys=[poly] if poly.geom_type=='Polygon' else list(poly.geoms)
    for P in polys:
        cache={}
        def v(u,w,t):
            k=(round(u,5),round(w,5),t)
            if k not in cache: cache[k]=bm.verts.new(to3(u,w,t))
            return cache[k]
        for tr in constrained_delaunay_triangles(P).geoms:
            c=list(tr.exterior.coords)[:3]
            for t in (t0,t1):
                try: bm.faces.new([v(a,b,t) for a,b in c])
                except ValueError: pass
        for ring in [P.exterior,*P.interiors]:
            c=list(ring.coords)
            for a,b in zip(c,c[1:]):
                try: bm.faces.new((v(*a,t0),v(*b,t0),v(*b,t1),v(*a,t1)))
                except ValueError: pass
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
def arch(c,half,z0,zs,n=20): 
    return Polygon([(c-half,z0),(c+half,z0)]+[(c+half*math.cos(a),zs+half*math.sin(a)) for a in [math.pi*i/n for i in range(n+1)]])
def torus(bm,R,r,mt,n=72,k=12):
    vs=[[bm.verts.new(mt@Vector(((R+r*math.cos(b))*math.cos(a),(R+r*math.cos(b))*math.sin(a),r*math.sin(b)))) for b in [2*math.pi*j/k for j in range(k)]] for a in [2*math.pi*i/n for i in range(n)]]
    for i in range(n):
        for j in range(k): bm.faces.new((vs[i][j],vs[(i+1)%n][j],vs[(i+1)%n][(j+1)%k],vs[i][(j+1)%k]))
def ball(bm,r,c,u=32): bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=u//2,radius=r,matrix=Matrix.Translation(c))
def rod(bm,a,b,r,n=12):
    a,b=Vector(a),Vector(b); d=b-a; bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r,depth=d.length,matrix=Matrix.Translation((a+b)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4())

# ---------- floor, channel, steps ----------
bm=bmesh.new()
def tiles(x0,x1,y0,y1,z,s=.92,gap=.014,skip=None):
    nx=max(1,round((x1-x0)/s)); ny=max(1,round((y1-y0)/s)); dx=(x1-x0)/nx; dy=(y1-y0)/ny
    for i in range(nx):
        for j in range(ny):
            addbox(bm,x0+i*dx+gap/2,x0+(i+1)*dx-gap/2,y0+j*dy+gap/2,y0+(j+1)*dy-gap/2,z-.12,z+random.uniform(-.007,.007),tilt=random.uniform(-.004,.004))
tiles(-8,8,-13,CH[0]-.3,0); tiles(-8,8,CH[1]+.3,6.0,0,s=.8); tiles(-8,8,7.2,10.5,.8)
obj('floor',bm,'floor',bev=.012)
bm=bmesh.new(); addbox(bm,-8,8,-13,CH[0]-.02,-.6,-.1); addbox(bm,-8,8,CH[1]+.02,7.3,-.6,-.1); addbox(bm,-8,8,7.15,10.6,-.6,.68); addbox(bm,-8,8,CH[0],CH[1],-1.2,-1.0); obj('under',bm,'wall')
bm=bmesh.new()                                                      # kerbs
for y0,y1 in ((CH[0]-.3,CH[0]),(CH[1],CH[1]+.3)):
    x=-8
    while x<8:
        w=min(random.uniform(1.0,1.5),8-x); addbox(bm,x+.007,x+w-.007,y0,y1,-.7,.03); x+=w
for i in range(4):                                                  # steps
    x=-8
    while x<8: 
        w=min(random.uniform(1.4,2.2),8-x); addbox(bm,x+.005,x+w-.005,6.0+.3*i,7.25,.2*i-.02,.2*(i+1)+(.004 if i<3 else 0)); x+=w
obj('trim',bm,'trim',bev=.022)
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=1,matrix=Matrix.Translation((0,(CH[0]+CH[1])/2,WATER))@Matrix.Diagonal((8,(CH[1]-CH[0])/2,1,1))); obj('water',bm,'water')
# bridge: arched slab, z(y)
def bz(y): 
    t=(y-(CH[0]-.5))/(CH[1]-CH[0]+1.0); return .03+.30*math.sin(math.pi*min(1,max(0,t)))
ys=[CH[0]-.5+(CH[1]-CH[0]+1.0)*i/18 for i in range(19)]
P=Polygon([(y,bz(y)) for y in ys]+[(y,max(-.55,bz(y)-.34-.5*abs((y-3.15)/1.6)**3)) for y in ys[::-1]])
bm=bmesh.new(); 
for i in range(6): slab(bm,P,-BR+i*2*BR/6+.005,-BR+(i+1)*2*BR/6-.005,lambda u,v,t:(t,u,v))
obj('bridge',bm,'trim',bev=.014,angle=.9)
bm=bmesh.new()
for sx in (-1,1):
    P2=Polygon([(y,bz(y)+.20) for y in ys]+[(y,bz(y)-.1) for y in ys[::-1]]); slab(bm,P2,sx*BR-.09,sx*BR+.09,lambda u,v,t:(t,u,v))
obj('bridgekerb',bm,'col',bev=.02,angle=.9)
# balustrade on the near bank
bm=bmesh.new(); br=bmesh.new(); BY=CH[0]-.15
for x0,x1 in ((-7.9,-BR-.35),(BR+.35,7.9)):
    addbox(br,x0,x1,BY-.13,BY+.13,.03,.13); addbox(br,x0-.03,x1+.03,BY-.16,BY+.16,.68,.79)
    n=round((x1-x0)/.31)
    for i in range(n+1):
        x=x0+(x1-x0)*i/n
        if i%7==0 or i==n: addbox(br,x-.13,x+.13,BY-.15,BY+.15,.03,.68); continue
        lathe(bm,[(.075,.13),(.075,.16),(.045,.18),(.085,.29),(.088,.33),(.05,.47),(.04,.56),(.07,.6),(.07,.68)],x,BY,0,14)
obj('balusters',bm,'col',True); obj('rail',br,'col',bev=.015)

# ---------- walls ----------
W=box(-13,-.5,10.5,8)
for y in WIN['ys']: W=W.difference(arch(y,WIN['half'],WIN['sill'],WIN['spring']))
bm=bmesh.new(); slab(bm,W,-8.5,-8.0,lambda u,v,t:(t,u,v)); obj('lwall',bm,'wall')
bm=bmesh.new(); fr=bmesh.new()
for y in WIN['ys']:
    a=arch(y,WIN['half']+.16,WIN['sill']-.02,WIN['spring']).difference(arch(y,WIN['half']-.01,WIN['sill']-.1,WIN['spring'])); slab(bm,a,-8.02,-7.86,lambda u,v,t:(t,u,v))
    addbox(bm,-8.02,-7.7,y-WIN['half']-.24,y+WIN['half']+.24,WIN['sill']-.16,WIN['sill'])
    full=arch(y,WIN['half'],WIN['sill'],WIN['spring']); bars=[box(y-.025,0,y+.025,8)]+[box(y-2,z-.02,y+2,z+.02) for z in (2.3,3.1,3.9,4.75)]+[box(y+s*.44-.015,0,y+s*.44+.015,4.75) for s in (-1,1)]
    slab(fr,unary_union(bars).intersection(full).union(full.difference(full.buffer(-.05))),-8.3,-8.24,lambda u,v,t:(t,u,v))
obj('winframe',bm,'trim',bev=.015); obj('muntin',fr,'dark')
bm=bmesh.new(); W=box(-8.5,-.5,8.5,8).difference(Point(0,4.05).buffer(1.75,32)); slab(bm,W,10.5,11,lambda u,v,t:(u,t,v)); obj('bwall',bm,'wall')
bm=bmesh.new(); C=Point(0,4.05); slab(bm,C.buffer(2.0,32).difference(C.buffer(1.72,32)),10.3,10.56,lambda u,v,t:(u,t,v)); obj('rosering',bm,'trim',bev=.03)
bm=bmesh.new(); bars=[C.buffer(.42,24).difference(C.buffer(.36,24)),C.buffer(1.76,32).difference(C.buffer(1.68,32)),C.buffer(1.1,32).difference(C.buffer(1.05,32))]
for i in range(8):
    a=math.pi*i/8+.0; d=(math.cos(a),math.sin(a)); bars.append(Polygon([(d[0]*s*1.75-d[1]*q*.022,4.05+d[1]*s*1.75+d[0]*q*.022) for s,q in ((-1,-1),(1,-1),(1,1),(-1,1))]).difference(C.buffer(.38,24)))
slab(bm,unary_union(bars),10.6,10.68,lambda u,v,t:(u,t,v)); obj('rosebars',bm,'dark')
bm=bmesh.new(); slab(bm,C.buffer(1.8,32),10.8,10.82,lambda u,v,t:(u,t,v)); obj('roseglass',bm,'glass')
bm=bmesh.new(); addbox(bm,8,8.5,-13,10.5,-.5,8); obj('rwall',bm,'wall')
bm=bmesh.new(); addbox(bm,-8.5,8.5,-13,11,8,8.3); obj('ceil',bm,'wall')
# ---------- columns and arcades ----------
prof=[(.60,0),(.60,.16),(.56,.18),(.56,.26),(.50,.30),(.52,.36),(.47,.42),(CR,.47),(CR*.985,1.8),(CR*.93,3.55),(.40,3.6),(.42,3.66),(.38,3.70),(.40,3.76),(.54,4.0),(.56,4.05)]
bm=bmesh.new(); bx=bmesh.new()
for x,y in COLS:
    lathe(bm,prof,x,y,0,40); addbox(bx,x-.62,x+.62,y-.62,y+.62,4.04,4.2); addbox(bx,x-.66,x+.66,y-.66,y+.66,-.02,.07)
o=obj('cols',bm,'col',True); e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=.7
bmesh.ops  # abaci and arcade
obj('abaci',bx,'col',bev=.02)
A=box(-13,4.2,10.5,8)
for y in (-9,-5,-1,3,7,11): A=A.difference(arch(y,1.55,4.1,4.25))
bm=bmesh.new(); b2=bmesh.new()
for sx in (-1,1):
    slab(bm,A,sx*4.4-.36,sx*4.4+.36,lambda u,v,t:(t,u,v))
    for y in (-9,-5,-1,3,7): slab(b2,arch(y,1.75,4.2,4.25).difference(arch(y,1.54,4.1,4.25)),sx*4.4-.43,sx*4.4+.43,lambda u,v,t:(t,u,v))
obj('arcade',bm,'wall'); obj('archivolt',b2,'trim',bev=.02)
# ---------- shelves on the dais ----------
bm=bmesh.new(); bk=bmesh.new()
for x0,x1 in ((-7.6,-4.95),(-3.9,-2.35),(2.35,3.9),(4.95,7.6)):
    y0,y1=9.95,10.48; z0=.8; H=3.0
    for a in (x0,x1): addbox(bm,a-.04,a+.04,y0,y1,z0,z0+H)
    addbox(bm,x0-.1,x1+.1,y0-.06,y1,z0+H,z0+H+.1); addbox(bm,x0,x1,y1-.03,y1,z0,z0+H)
    for k in range(6):
        z=z0+.08+k*.49; addbox(bm,x0,x1,y0,y1,z-.03,z)
        x=x0+.06
        while x<x1-.1:
            w=random.uniform(.03,.075)
            if random.random()<.06: x+=random.uniform(.05,.25); continue
            h=random.uniform(.27,.42); d=random.uniform(.24,.34)
            if x+w<x1-.05: addbox(bk,x,x+w,y0+.05,y0+.05+d,z,z+h)
            x+=w+.004
obj('shelves',bm,'wood2',bev=.008); obj('books',bk,'books')
# ---------- orrery ----------
OR=Vector((0,8.75,0)); Zc=2.95
bm=bmesh.new(); lathe(bm,[(1.0,.8),(1.0,.92),(.9,.95),(.9,1.05),(.55,1.12),(.48,1.35),(.52,1.42),(.4,1.46)],0,8.75,0,48); o=obj('plinth',bm,'col',True); e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=.6
bm=bmesh.new(); lathe(bm,[(.2,1.46),(.2,1.5),(.07,1.56),(.05,1.8),(.09,1.84),(.05,1.9),(.05,2.6)],0,8.75,0,24)
C=Vector((0,8.75,Zc)); R=lambda a,b,c:Matrix.Translation(C)@Matrix.Rotation(a,4,'X')@Matrix.Rotation(b,4,'Y')@Matrix.Rotation(c,4,'Z')
rings=[(1.42,.045,(math.pi/2,0,0)),(1.32,.028,(1.0,.5,0)),(1.12,.024,(.35,-.35,0)),(.9,.02,(-.25,.45,0)),(.62,.018,(.1,-.2,0))]
for Rr,r,a in rings: torus(bm,Rr,r,R(*a),96,10)
for i in range(48):                                               # tick marks on the outer ring
    a=2*math.pi*i/48; mt=R(math.pi/2,0,a); l=.10 if i%4==0 else .05; bmesh.ops.create_cube(bm,size=1,matrix=mt@Matrix.Translation((1.42+l/2,0,0))@Matrix.Diagonal((l,.014,.03,1)))
ball(bm,.07,C+Vector((0,0,1.5)),16)
obj('orrery',bm,'brass',True)
def onring(k,t): Rr,r,a=rings[k]; return R(*a)@Vector((Rr*math.cos(t),Rr*math.sin(t),0))
for m,r,p in (('sun',.21,C),('pa',.15,onring(1,2.7)),('pb',.19,onring(2,-.5)),('pc',.10,onring(3,2.2)),('pa',.07,onring(4,.6)),('pc',.08,onring(1,-.7))):
    bm=bmesh.new(); ball(bm,r,p); obj('planet',bm,m,True)
# ---------- globe, crates, pots, rug, banners ----------
G=(2.75,-.9); bm=bmesh.new(); ball(bm,.5,(G[0],G[1],1.12),48); obj('globe',bm,'globe',True)
bm=bmesh.new(); torus(bm,.58,.03,Matrix.Translation((*G,1.12)),64,10); torus(bm,.56,.02,Matrix.Translation((*G,1.12))@Matrix.Rotation(.5,4,'Z')@Matrix.Rotation(math.pi/2,4,'X'),64,10); obj('globering',bm,'brass',True)
bm=bmesh.new()
for i in range(4):
    a=math.pi/4+i*math.pi/2; rod(bm,(G[0]+.58*math.cos(a),G[1]+.58*math.sin(a),1.12),(G[0]+.42*math.cos(a),G[1]+.42*math.sin(a),0),.032); 
torus(bm,.44,.025,Matrix.Translation((*G,.28)),40,8); obj('globestand',bm,'wood',True)
bm=bmesh.new(); ir=bmesh.new()
for cx,cy,s,z,r in ((-6.9,-1.55,.85,0,.12),(-6.75,-.55,.7,0,-.2),(-6.95,-1.4,.6,.85,.35),(6.9,-1.1,.8,0,.1)):
    addbox(bm,cx-s/2,cx+s/2,cy-s/2,cy+s/2,z,z+s,r)
    for q in (-1,1):
        mt=Matrix.Translation((cx,cy,z+s/2))@Matrix.Rotation(r,4,'Z')
        for ax in (0,1):
            d=[s+.05,s+.05,.07]; bmesh.ops.create_cube(bm,size=1,matrix=mt@Matrix.Translation((0,0,q*(s/2-.05)))@Matrix.Diagonal((*d,1)))
obj('crates',bm,'wood',bev=.01)
bm=bmesh.new(); lf=bmesh.new()
def leaf(c,d,up,l,w):
    d=d.normalized(); s=d.cross(up); s=s.normalized() if s.length>1e-4 else Vector((1,0,0)); n=s.cross(d)
    a,b,c1,e=c,c+d*l*.5+s*w+n*l*.08,c+d*l-n*l*.12,c+d*l*.5-s*w+n*l*.08; m0=c+d*l*.5
    v=[lf.verts.new(p) for p in (a,b,c1,e,m0)]
    for t in ((0,1,4),(1,2,4),(2,3,4),(3,0,4)): lf.faces.new([v[i] for i in t])
rv=lambda s=1:Vector((random.gauss(0,s),random.gauss(0,s),random.gauss(0,s)))
def pot(x,y,z,s):
    lathe(bm,[(.20*s,0),(.30*s,.42*s),(.34*s,.44*s),(.34*s,.52*s),(.28*s,.52*s),(.27*s,.46*s)],x,y,z,28)
    for i in range(int(150*s)):
        a=random.uniform(0,6.283); t=random.uniform(.15,1); r=.62*s*t; h=.5*s+s*(.95*math.sin(t*2.3)*random.uniform(.5,1.15))
        p=Vector((x+r*math.cos(a),y+r*math.sin(a),z+h)); leaf(p,Vector((math.cos(a),math.sin(a),random.uniform(-.6,.6)))+rv(.35),Vector((0,0,1)),random.uniform(.18,.32)*s,random.uniform(.035,.065)*s)
POTS=[(-5.55,-3.3,1.0),(3.45,-3.55,.85),(5.5,.75,1.1),(-1.95,7.75,.8,.8),(1.95,7.75,.8,.8),(-7.2,4.95,1.0)]
for p in POTS: pot(p[0],p[1],p[3] if len(p)>3 else 0,p[2])
obj('pots',bm,'pot',True)
def vine(p,step,n,drift,surf):
    for i in range(n):
        p=surf(p+drift+rv(step))
        for k in range(3): leaf(p+rv(.05),rv()+Vector((0,-.5,-.8)),rv(),random.uniform(.10,.17),random.uniform(.035,.055))
    return p
def oncol(cx,cy,r):
    def f(p):
        d=Vector((p.x-cx,p.y-cy)); d=d.normalized()*(r+.03); return Vector((cx+d.x,cy+d.y,max(.05,p.z)))
    return f
for cx,cy,n in ((-4.4,-3,60),(-4.4,1,50),(4.4,-3,34)):
    for a0 in (random.uniform(3.4,4.2),random.uniform(4.6,5.8),random.uniform(5.2,6.2)): vine(Vector((cx+.4*math.cos(a0),cy+.4*math.sin(a0),4.0)),.035,random.randint(n//2,n),Vector((.012,0,-.055)),oncol(cx,cy,.42))
for sx,y0,y1 in ((-1,-4.4,2.4),(1,-4.6,-1.4),(1,1.0,4.6)):               # hanging from the arches
    for i in range(26):
        y=random.uniform(y0,y1); yy=((y+1)%4)-2 if False else y; c=min((-9,-5,-1,3,7),key=lambda q:abs(q-y)); dy=y-c; zz=4.25+math.sqrt(max(0,1.75**2-dy*dy)) if abs(dy)<1.75 else 4.3
        L=random.randint(5,17); x=sx*4.4+(.46 if sx<0 else -.46)
        vine(Vector((x,y,zz+.05)),.018,L,Vector((0,0,-.06)),lambda p:p)
for y in (-4.2,-.8,2.7):                                                  # on the window wall
    for i in range(5): vine(Vector((-7.93,y+random.uniform(-.5,.5),random.uniform(4.4,6.2))),.045,random.randint(20,60),Vector((0,0,-.055)),lambda p:Vector((-7.95,p.y,p.z)))
obj('leaves',lf,'leaf')
bm=bmesh.new(); addbox(bm,-.95,.95,-9,1.35,.008,.028); obj('rug',bm,'rug')
def banner(x,y,z,w,h,axis):
    b=bmesh.new(); g=bmesh.new(); nx,nz=24,40; f=lambda i,j,o=0:(lambda u,v:(u*w,(.05*math.sin(u*9+1)+.03*math.sin(u*17+v*3))*(.3+v)-o,z-v*h-(.32*(1-abs(u)*2) if j==nz else 0)))(i/nx-.5,j/nz)
    P=lambda q:(x+q[0],y+q[1],q[2]) if axis=='x' else (x+q[1],y+q[0],q[2])
    vs=[[b.verts.new(P(f(i,j))) for j in range(nz+1)] for i in range(nx+1)]
    for i in range(nx):
        for j in range(nz): b.faces.new((vs[i][j],vs[i+1][j],vs[i+1][j+1],vs[i][j+1]))
    for i in range(nx):
        for j in range(nz):
            u=(i+.5)/nx-.5; v=(j+.5)/nz; d=math.hypot(u*w,(v-.42)*h)
            if (.30<d<.36) or d<.12 or (.40<abs(u)<.46): 
                q=[g.verts.new(P(f(a,c,.012 if axis=='x' else -.012))) for a,c in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]; g.faces.new(q)
    obj('banner',b,'banner',True); obj('bannergold',g,'gold',True)
    r=bmesh.new(); rod(r,P((-w/2-.12,0,z+.02)),P((w/2+.12,0,z+.02)),.03); obj('rodb',r,'brass',True)
for x in (-3.12,3.12): banner(x,10.25,6.3,1.0,2.1,'x')
# ---------- the game draws the orrery's rings and planets live, so leave them out when asked ----------
if 'noorrery' in sys.argv:
    for o in list(S.objects):
        if o.name.startswith('planet') or o.name.startswith('orrery'): bpy.data.objects.remove(o)
    bm=bmesh.new(); lathe(bm,[(.2,1.46),(.2,1.5),(.07,1.56),(.05,1.8),(.09,1.84),(.05,1.9),(.05,2.72)],0,8.75,0,24); obj('orrerypost',bm,'brass',True)
# ---------- lights, camera ----------
def light(name,kind,loc,energy,color,size=None,direction=None,group=None):
    l=bpy.data.lights.new(name,kind); l.energy=energy; l.color=lin(color)[:3]; o=bpy.data.objects.new(name,l); o.location=loc; S.collection.objects.link(o)
    if direction: o.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
    if size: l.shape='RECTANGLE'; l.size,l.size_y=size
    if group: o.lightgroup=group
    return o
S.view_layers[0].lightgroups.add(name='sun') if hasattr(S.view_layers[0],'lightgroups') else None
s=light('sun','SUN',(0,0,20),15,'#ffd9a0',direction=SUN,group='sun'); s.data.angle=.012
for y in WIN['ys']: 
    a=light('sky','AREA',(-8.7,y,3.6),150,'#a9d3ea',(1.9,4.4),(1,0,-.12)); a.visible_camera=False
r=light('rose','AREA',(0,10.45,4.05),130,'#e6f3ee',(2.8,2.8),(0,-1,-.35)); r.visible_camera=False
f=light('fill','AREA',(3,-12.5,7.2),620,'#c4dbe6',(9,3),(-.15,1,-.35)); f.visible_camera=False; f.visible_glossy=False
f=light('fill2','AREA',(7.6,-1,6.8),190,'#ffd9b0',(10,2),(-1,0,-.8)); f.visible_camera=False; f.visible_glossy=False
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background'); 
if bg: bg.inputs[0].default_value=lin('#bfe0ee'); bg.inputs[1].default_value=1.0
c=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',c); S.collection.objects.link(co); S.camera=co
co.location=CAM; co.rotation_euler=(TGT-CAM).to_track_quat('-Z','Y').to_euler(); c.sensor_fit='VERTICAL'; c.angle_y=math.radians(VFOV); c.clip_end=200

# ---------- render ----------
S.render.engine='CYCLES'; cy=S.cycles; cy.device='CPU'; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03
cy.max_bounces=7; cy.diffuse_bounces=5; cy.glossy_bounces=3; cy.transmission_bounces=2; cy.sample_clamp_indirect=6; cy.caustics_reflective=False; cy.caustics_refractive=False
scale={'preview':.32,'final':1,'depth':1,'sun':.5,'beam':1}[MODE]; S.render.resolution_x=int(RES[0]*scale); S.render.resolution_y=int(RES[1]*scale); S.render.resolution_percentage=100
cy.samples=int(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2].isdigit() else {'preview':18,'final':64,'depth':1,'sun':24,'beam':1}[MODE]
vl=S.view_layers[0]; im=S.render.image_settings
try: im.media_type='MULTI_LAYER_IMAGE'
except Exception: pass
im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='32'
if MODE=='sun':          # direct sunlight only: tells the game which pixels a shadow may darken
    for o in list(S.objects):
        if o.type=='LIGHT' and o.data.type!='SUN': bpy.data.objects.remove(o)
    if bg: bg.inputs[1].default_value=0
    cy.max_bounces=0; cy.use_denoising=False; cy.use_adaptive_sampling=False
if MODE=='depth':
    vl.use_pass_z=True; cy.pixel_filter_type='BLACKMAN_HARRIS'; cy.filter_width=.01; cy.use_denoising=False; cy.max_bounces=0; cy.use_adaptive_sampling=False
elif MODE!='sun':
    cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; vl.cycles.denoising_store_passes=False
S.render.filepath=os.path.join(OUT,MODE+('_bare' if 'noorrery' in sys.argv else '')+'.exr')
if 'noorrery' in sys.argv and MODE=='final':      # only the patch around the orrery changes
    S.render.use_border=True; S.render.use_crop_to_border=True; a=(985/1920,1-576/1280,1312/1920,1-180/1280); S.render.border_min_x,S.render.border_min_y,S.render.border_max_x,S.render.border_max_y=a; S.render.use_persistent_data=False
if MODE!='beam': bpy.ops.render.render(write_still=True)
else:                      # light shafts: march each view ray, ask whether the sun reaches the point
    import numpy as np, OpenEXR
    Z=[p.channels['ViewLayer.Depth.Z'].pixels for p in OpenEXR.File(os.path.join(OUT,'depth.exr')).parts if p.name()=='ViewLayer.Depth'][0]
    W,H=480,320; q=RES[0]//W; Z=Z[q//2::q,q//2::q]; bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); mw=co.matrix_world.to_3x3(); X,Y,Zc_=[np.array(mw.col[i]) for i in range(3)]
    ty=math.tan(math.radians(VFOV)/2); tx=ty*RES[0]/RES[1]; sun=np.array(SUN); beam=np.zeros((H,W)); STEPS=44; n=0; back=-SUN; rng=np.random.default_rng(1)
    for j in range(H):
        for i in range(W):
            d=X*((i+.5)/W*2-1)*tx+Y*(1-(j+.5)/H*2)*ty-Zc_; zmax=min(Z[j,i],27.0); z0=6.0
            if zmax<=z0: continue
            zs=z0+(np.arange(STEPS)+rng.random())*(zmax-z0)/STEPS; P=np.array(CAM)+zs[:,None]*d
            t=(P[:,0]+8.25)/sun[0]; py=P[:,1]-t*sun[1]; pz=P[:,2]-t*sun[2]; k=np.abs(py[:,None]-np.array(WIN['ys'])).min(1)
            ok=(P[:,0]>-8)&(k<WIN['half'])&(pz>WIN['sill'])&(pz<WIN['spring']+np.sqrt(np.maximum(0,WIN['half']**2-k**2)))
            c=0
            for a in np.nonzero(ok)[0]:
                p=Vector(P[a]); n+=1
                if not S.ray_cast(dg,p,back,distance=max(.01,t[a]-.35))[0]: c+=1
            beam[j,i]=c/STEPS*(zmax-z0)
    np.save(os.path.join(OUT,'beam.npy'),beam); print('beam rays',n,beam.max())
if MODE=='depth': bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'room.blend'))
