"""Shared Blender helpers for every screen: materials, geometry, lights, and the render modes."""
import bpy, bmesh, math, random, sys, json, os
from mathutils import Vector, Matrix
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
ROOT=os.path.dirname(os.path.abspath(__file__))
MODE=sys.argv[1] if len(sys.argv)>1 else 'preview'
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)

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


def light(name,kind,loc,energy,color,size=None,direction=None):
    l=bpy.data.lights.new(name,kind); l.energy=energy; l.color=lin(color)[:3]; o=bpy.data.objects.new(name,l); o.location=loc; S.collection.objects.link(o)
    if direction: o.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
    if size: l.shape='RECTANGLE'; l.size,l.size_y=size
    return o
def hidden(o): o.visible_camera=False; o.visible_glossy=False; return o
def nrm(v): return Vector(v).normalized()
def finish(name,cam,tgt,vfov,res,sun,samples,grid=None,beam=None,sunname='sun',bounces=6,far=200):
    """modes: preview | final | depth | sun (key light only) | light (sun visibility grid + light shafts)"""
    out=os.path.join(ROOT,'build',name); os.makedirs(out,exist_ok=True); cam,tgt,sun=Vector(cam),Vector(tgt),nrm(sun)
    c=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',c); S.collection.objects.link(co); S.camera=co
    co.location=cam; co.rotation_euler=(tgt-cam).to_track_quat('-Z','Y').to_euler(); c.sensor_fit='VERTICAL'; c.angle_y=math.radians(vfov); c.clip_end=5000
    S.render.engine='CYCLES'; cy=S.cycles; cy.device='CPU'; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03
    cy.max_bounces=bounces; cy.diffuse_bounces=min(4,bounces); cy.glossy_bounces=3; cy.transmission_bounces=2; cy.transparent_max_bounces=6; cy.sample_clamp_indirect=6; cy.caustics_reflective=False; cy.caustics_refractive=False
    sc={'preview':float(os.environ.get('SCALE',.33)),'final':1,'depth':1,'sun':.5,'light':1,'albedo':.5}[MODE]
    S.render.resolution_x=int(res[0]*sc); S.render.resolution_y=int(res[1]*sc); S.render.resolution_percentage=100
    cy.samples={'preview':16,'final':samples,'depth':1,'sun':20,'light':1,'albedo':12}[MODE]
    vl=S.view_layers[0]; im=S.render.image_settings
    try: im.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='32'
    if MODE=='sun':
        for o in list(S.objects):
            if o.type=='LIGHT' and not o.name.startswith(sunname): bpy.data.objects.remove(o)
        S.world=None; cy.max_bounces=0; cy.use_denoising=False; cy.use_adaptive_sampling=False
    elif MODE=='depth': vl.use_pass_z=True; cy.pixel_filter_type='BLACKMAN_HARRIS'; cy.filter_width=.01; cy.use_denoising=False; cy.max_bounces=0; cy.use_adaptive_sampling=False
    elif MODE=='albedo': vl.use_pass_diffuse_color=True; vl.use_pass_normal=True; cy.max_bounces=0; cy.use_denoising=False; cy.use_adaptive_sampling=False      # plain surface colour, so the game can light it live
    else: cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'
    if os.environ.get('SAVEBLEND'):      # a file to open in Blender by hand: plain PNG output, GPU when there is one
        try: im.media_type='IMAGE'
        except Exception: pass
        im.file_format='PNG'; im.color_depth='8'; cy.device='GPU'; cy.samples=64; S.render.filepath='//'+name+'_render.png'; S.view_settings.view_transform='AgX'; S.view_settings.exposure=.35
        S.render.resolution_x,S.render.resolution_y=res; bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.environ['SAVEBLEND']),compress=True); print('saved blend'); return
    S.render.filepath=os.path.join(out,MODE+'.exr')
    if MODE=='final' and os.environ.get('PATCH'):          # re-render only a rectangle of the picture: PATCH=x0,y0,x1,y1
        x0,y0,x1,y1=map(int,os.environ['PATCH'].split(',')); S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0/res[0],x1/res[0],1-y1/res[1],1-y0/res[1]
        S.render.filepath=os.path.join(out,'patch.exr'); json.dump([x0,y0,x1,y1],open(os.path.join(out,'patch.json'),'w'))
    if MODE!='light': bpy.ops.render.render(write_still=True)
    else:
        import numpy as np, OpenEXR
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); back=-sun
        x0,y0,x1,y1,cell,hf=grid; W=int(round((x1-x0)/cell)); H=int(round((y1-y0)/cell)); g=np.zeros((H,W,2))
        for j in range(H):
            for i in range(W):
                x=x0+(i+.5)*cell; y=y0+(j+.5)*cell; z=hf(x,y)
                for k,h in enumerate((.35,1.25)): g[j,i,k]=0 if S.ray_cast(dg,Vector((x,y,z+h)),back,distance=80)[0] else 1
        np.save(os.path.join(out,'grid.npy'),g); print('grid',g.shape,g.mean())
        if beam:
            Z=[p.channels['ViewLayer.Depth.Z'].pixels for p in OpenEXR.File(os.path.join(out,'depth.exr')).parts if p.name()=='ViewLayer.Depth'][0]
            q=4; W,H=res[0]//q,res[1]//q; Z=Z[q//2::q,q//2::q]; mw=co.matrix_world.to_3x3(); X,Y,Zc=[np.array(mw.col[i]) for i in range(3)]
            ty=math.tan(math.radians(vfov)/2); tx=ty*res[0]/res[1]; bm_=np.zeros((H,W)); ST=26; rng=np.random.default_rng(1); (bx0,by0,bz0),(bx1,by1,bz1),zn=beam
            for j in range(H):
                for i in range(W):
                    d=X*((i+.5)/W*2-1)*tx+Y*(1-(j+.5)/H*2)*ty-Zc; zm=min(Z[j,i],zn[1])
                    if zm<=zn[0]: continue
                    zs=zn[0]+(np.arange(ST)+rng.random())*(zm-zn[0])/ST; n=0
                    for p in np.array(cam)+zs[:,None]*d:
                        if bx0<p[0]<bx1 and by0<p[1]<by1 and bz0<p[2]<bz1 and not S.ray_cast(dg,Vector(p),back,distance=40)[0]: n+=1
                    bm_[j,i]=n/ST*(zm-zn[0])
            np.save(os.path.join(out,'beam.npy'),bm_); print('beam',bm_.max())
# ---------- props shared by several screens ----------
rv=lambda s=1:Vector((random.gauss(0,s),random.gauss(0,s),random.gauss(0,s)))
def leaf(bm,c,d,up,l,w):
    d=d.normalized(); s=d.cross(up); s=s.normalized() if s.length>1e-4 else Vector((1,0,0)); n=s.cross(d)
    v=[bm.verts.new(p) for p in (c,c+d*l*.5+s*w+n*l*.08,c+d*l-n*l*.12,c+d*l*.5-s*w+n*l*.08,c+d*l*.5)]
    for t in ((0,1,4),(1,2,4),(2,3,4),(3,0,4)): bm.faces.new([v[i] for i in t])
def plant(pots,leaves,x,y,z,s,flowers=None):
    lathe(pots,[(.20*s,0),(.30*s,.42*s),(.34*s,.44*s),(.34*s,.52*s),(.28*s,.52*s),(.27*s,.46*s)],x,y,z,20)
    for i in range(int(130*s)+20):
        a=random.uniform(0,6.283); t=random.uniform(.15,1); r=.55*s*t; h=.5*s+s*(.8*math.sin(t*2.3)*random.uniform(.5,1.15))
        tgt=flowers if flowers is not None and random.random()<.22 else leaves
        leaf(tgt,Vector((x+r*math.cos(a),y+r*math.sin(a),z+h)),Vector((math.cos(a),math.sin(a),random.uniform(-.6,.6)))+rv(.35),Vector((0,0,1)),random.uniform(.16,.3)*s*(.6 if tgt is flowers else 1),random.uniform(.035,.065)*s*(1.4 if tgt is flowers else 1))
def banner(x,y,z,w,h):
    b=bmesh.new(); g=bmesh.new(); nx,nz=24,40; f=lambda i,j,o=0:(lambda u,v:(x+u*w,y+(.05*math.sin(u*9+1)+.03*math.sin(u*17+v*3))*(.3+v)-o,z-v*h-(.32*(1-abs(u)*2) if j==nz else 0)))(i/nx-.5,j/nz)
    vs=[[b.verts.new(f(i,j)) for j in range(nz+1)] for i in range(nx+1)]
    for i in range(nx):
        for j in range(nz):
            b.faces.new((vs[i][j],vs[i+1][j],vs[i+1][j+1],vs[i][j+1])); u=(i+.5)/nx-.5; v=(j+.5)/nz; d=math.hypot(u*w,(v-.42)*h)
            if .30<d<.36 or d<.12 or .40<abs(u)<.46: g.faces.new([g.verts.new(f(a,c,.012)) for a,c in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))])
    obj('banner',b,'banner',True); obj('bannergold',g,'gold',True); r=bmesh.new(); rod(r,(x-w/2-.12,y,z+.02),(x+w/2+.12,y,z+.02),.03); obj('rodb',r,'brass',True)
def crate(bm,cx,cy,s,z,r):
    addbox(bm,cx-s/2,cx+s/2,cy-s/2,cy+s/2,z,z+s,r); mt=Matrix.Translation((cx,cy,z+s/2))@Matrix.Rotation(r,4,'Z')
    for q in (-1,1): bmesh.ops.create_cube(bm,size=1,matrix=mt@Matrix.Translation((0,0,q*(s/2-.05)))@Matrix.Diagonal((s+.05,s+.05,.07,1)))
def barrel(bm,hoop,x,y,z,s=1):
    lathe(bm,[(.26*s,0),(.32*s,.2*s),(.345*s,.42*s),(.32*s,.64*s),(.26*s,.84*s),(.24*s,.84*s),(.24*s,.79*s)],x,y,z,22)
    for h,r in ((.14,.313),(.3,.342),(.55,.342),(.71,.31)): torus(hoop,r*s,.014*s,Matrix.Translation((x,y,z+h*s)),24,6)
