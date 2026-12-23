"""Walkmeshes + camera data for every screen -> ../rooms/<name>/room.json"""
import json, math, os, sys
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles, affinity
P=lambda x,y,r:Point(x,y).buffer(r,5); B=lambda *a,r=.2:box(*a).buffer(r,3)
def nrm(a): l=math.sqrt(sum(x*x for x in a)); return [x/l for x in a]
def crs(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
CH=(2.05,4.25); bz=lambda y:.03+.30*math.sin(math.pi*min(1,max(0,(y-(CH[0]-.5))/(CH[1]-CH[0]+1.0)))); ys=[1.45+(4.5-1.45)*i/8 for i in range(9)]
f0=lambda x,y:.01
ROOMS=dict(
 hall=dict(cam=(2.6,-15.2,6.5),target=(-.75,2.4,1.55),vfov=31.0,size=(1920,1280),near=6,far=60,sun=(1,-.3,-.62),start=(0,-2.6),kind=0,view=(.03,.97,.36,.965),
  light=dict(up=[.40,.50,.56],dn=[.30,.25,.19],fill=[.26,.25,.22],sun=[2.6,2.1,1.35]),lamps=[[0,8.75,2.95,-9]],
  reg=[(box(-7.55,-6,7.55,1.45),f0),(box(-7.55,4.5,7.55,5.7),f0),(box(-7.55,5.7,7.55,6.9),lambda x,y:.01+(y-5.7)/1.2*.8),(box(-7.55,6.9,7.55,9.6),lambda x,y:.81)]+[(box(-1.0,a,1.0,b),(lambda a,b:lambda x,y:bz(a)+(bz(b)-bz(a))*(y-a)/(b-a))(a,b)) for a,b in zip(ys,ys[1:])],
  ob=[box(sx*4.4-.62,y-.62,sx*4.4+.62,y+.62).buffer(.2,3) for sx in (-1,1) for y in (-7,-3,1,5)]+[P(2.75,-.9,.84),box(-7.7,-2.2,-6.2,.1),box(6.3,-1.7,7.7,-.5),P(0,8.75,1.25),B(-1.6,8.6,1.6,8.9,r=.15)]+[P(x,y,.36*s+.24) for x,y,s in ((-5.55,-3.3,1),(3.45,-3.55,.85),(5.5,.75,1.1),(-1.95,7.75,.8),(1.95,7.75,.8),(-7.2,4.95,1))]),
 harbour=dict(cam=(0,-27,7.4),target=(0,3,4.0),vfov=24.0,size=(3240,1080),near=20,far=400,sun=(.80,.26,-.50),start=(-16.7,3.6),kind=1,view=(.012,.988,.3,.99),grid=(-20,0,17.2,6),
  light=dict(up=[.50,.62,.68],dn=[.42,.36,.28],fill=[.38,.35,.29],sun=[2.1,1.62,1.05]),lamps=[[-12.5,5.45,3.15,-7],[-5.3,5.45,3.15,-7],[1.6,.62,3.15,-7],[9.7,5.45,3.15,-7],[-16.7,6.2,2.2,-5],[19,6.6,6.5,-16]],
  reg=[(box(-18.6,.8,17.2,4.3),f0),(box(-13.5,4.3,11.35,5.5),f0),(box(-17.5,4.3,-15.9,5.35),f0),(box(12.5,4.3,13.6,4.45),lambda x,y:.13)],
  ob=[P(x,y,s*.62+.2) for x,y,s in ((-12.9,1.35,.75),(-12.15,1.5,.6),(-3.3,1.05,.7),(-2.62,1.1,.55),(.05,3.75,.52),(-11.3,4.9,.6),(10.7,5.2,.7))]+[P(x,y,.35*s+.22) for x,y,s in ((8.05,1,1),(8.75,1.15,.9),(-6.45,4.9,1),(11,4.35,.85),(-13.4,2.1,.9))]
   +[P(x,y,.38) for x,y in ((-12.5,5.45),(-5.3,5.45),(1.6,.62),(9.7,5.45))]+[B(-10.6,3.9,-7.0,5.7),B(1.4,4.75,4.4,5.8),B(9.5,4.6,9.9,5.8),affinity.rotate(box(4.35,3.0,8.35,4.5),6).buffer(.18,3),P(5,2.75,.32),P(-4.45,1,.48),P(5,1.15,.45),P(19,6.6,2.0)]+[P(x,y,.34*s+.18) for x,y,s in ((12.05,4.2,.62),(14.1,4.25,.55),(16,4.2,.7),(-14.95,4.2,.8),(-18.4,4.2,.8))]),
 market=dict(cam=(0,-26,8.0),target=(0,3,2.85),vfov=22.5,size=(3240,1080),near=16,far=400,sun=(.50,.55,-.70),start=(-16.3,2.6),kind=1,night=1,view=(.012,.988,.2,.985),grid=(-18,0,18,12),
  light=dict(up=[.20,.26,.42],dn=[.13,.12,.13],fill=[.17,.18,.25],sun=[.22,.28,.44]),lamps=[[-10.95,4.55,2.95,-15,'l1'],[6.0,4.5,2.95,-15,'l2'],[-.2,10.7,2.95,-26,'l3'],[14.9,4.3,2.45,-16,'l4'],[-3.6,4.0,1.9,.9],[-12.7,4.6,1.9,.55],[8.2,4.6,1.7,.35]],
  reg=[(box(-17.7,.5,10.6,5.05),f0),(box(10.6,.5,11.5,5.05),lambda x,y:.01-(x-10.6)/.9*.5),(box(11.5,.5,17.2,5.05),lambda x,y:-.49),(box(-1.05,5.05,.65,11.2),f0)],
  ob=[box(-13.75,4.35,-11.65,5.3).buffer(.2,3),box(-4.95,3.85,-1.55,5.3).buffer(.16,3),P(2.7,1.5,1.36),box(-15.4,.65,-12.6,1.95).buffer(.1,3)]+[P(x,y,s*.62+.2) for x,y,s in ((-6.9,4.55,.6),(-9.0,1.0,.7),(-8.3,1.15,.52),(10.1,4.5,.6),(-.75,8.9,.6),(.6,9.6,.7),(17.2,3.9,.7))]+[P(x,y,.35*s+.22) for x,y,s in ((9.7,1.2,1),(8.95,1.05,.9),(12.6,3.9,1),(3.35,4.75,.9))]+[P(x,y,.36) for x,y in ((-10.95,4.55),(6.0,4.5),(-.2,10.7),(14.9,4.3),(-5.3,.35))]+[P(x,y,.34*s+.16) for x,y,s in ((-15.4,4.9,.6),(-10.5,4.95,.45),(-8.95,4.9,.6),(1.75,4.85,.6),(5.55,4.9,.55),(8.5,4.9,.6))]+[affinity.rotate(box(14.2,.75,17.8,2.25),7).buffer(.12,3)]),
 wenna=dict(cam=(-1.45,-6.7,4.45),target=(.10,2.4,1.02),vfov=29.5,size=(1620,1080),near=4,far=20,sun=(.35,.45,-.82),start=(-1.0,.0),kind=1,night=1,view=(.05,.95,.2,.965),grid=(-3,-1.6,3,4.4),
  light=dict(up=[.36,.30,.25],dn=[.30,.19,.12],fill=[.36,.29,.21],sun=[0,0,0]),lamps=[[-1.1,2.15,1.15,.75],[1.42,3.6,.6,1.5],[-2.6,1.6,1.7,.5],[-.2,3.9,1.8,.6]],
  reg=[(box(-2.6,-1.5,2.7,4.1),f0)],
  ob=[B(-1.37,1.72,.17,2.58,r=.2),P(-.55,1.38,.34),B(.70,3.42,2.16,4.4),P(.55,2.95,.36),B(1.93,.52,3,2.58),P(2.55,.0,.5),P(2.5,3.4,.52),P(-2.62,3.75,.46),P(-2.05,3.95,.38),P(-2.66,.15,.42)]),
 slip=dict(cam=(0,-24,8.4),target=(0,3,2.75),vfov=23.0,size=(2430,1080),near=16,far=400,sun=(-.55,.45,-.50),start=(-7,1.5),kind=1,night=1,view=(.012,.988,.2,.985),grid=(-13.5,-1.2,12.5,5.4),
  light=dict(up=[.40,.40,.58],dn=[.24,.22,.26],fill=[.34,.30,.36],sun=[.95,.62,.50]),lamps=[[-5.95,.1,2.95,.9],[9.55,2.75,2.1,.7]],
  reg=[(box(-12.2,-1.0,-3.0,4.95),f0),(box(-3.0,1.85,4.0,3.35),f0),(box(4.0,.4,12.0,4.6),f0)],
  ob=[box(-14,4.9,-3,6),P(-11.65,4.3,.75),P(-10.7,4.5,.52),P(-3.75,4.6,.5),P(-5.95,.1,.38),P(-3.9,.3,.5),P(-12.2,.4,.65),P(-10.2,-.75,.36),P(-6.9,-.75,.36),P(-4.0,-.75,.36)]+[B(x-.42,3.72,x+.42,4.8,r=.2) for x in (-9.4,-7.1,-4.8)]+[P(8.4,6.0,2.95),P(5.4,4.4,.5),P(11.2,2.2,.6)]),
 tower=dict(cam=(0,-26,17.2),target=(0,1.6,6.05),vfov=28.0,size=(1280,2100),near=16,far=60,sun=(-.4,.45,-.8),start=(-2.9,1.6),kind=1,night=1,layers=1,view=(.02,.98,.0,1),grid=(-4,-.4,4,3.7),
  light=dict(up=[.52,.52,.58],dn=[.36,.28,.20],fill=[.46,.42,.40],sun=[0,0,0]),lamps=[[3.4,2.3,2.4,.5],[-3.4,2.2,2.5,.5],[3.4,2.1,5.7,.5],[-3.4,2.3,9.1,.5],[3.4,1.0,12.5,.6]],
  reg=[(box(-3.7,-.2,3.7,2.5).union(box(-3.7,2.4,-2.6,3.0)).difference(unary_union([P(0,.92,.84),P(-3.33,.75,.36),P(3.33,.75,.36),P(-3.45,3.2,.62)])),f0),
   (box(-2.6,2.93,2.6,3.40),lambda x,y:(x+2.6)/5.2*3.4),(box(2.6,.98,3.78,3.40).difference(P(3.33,1.25,.36)),lambda x,y:3.4),
   (box(-2.6,1.93,2.6,2.40),lambda x,y:3.4+(2.6-x)/5.2*3.4),(box(-3.78,.98,-2.6,3.40).difference(P(-3.33,1.25,.36)),lambda x,y:6.8),
   (box(-2.6,2.93,2.6,3.40),lambda x,y:6.8+(x+2.6)/5.2*3.4),(box(2.6,.98,3.78,3.40).difference(P(3.35,1.5,.66)),lambda x,y:10.2)],ob=[]),
 works=dict(cam=(.6,-9.6,6.0),target=(0,2.4,1.45),vfov=31.0,size=(1620,1080),near=5,far=30,sun=(-.3,.4,-.85),start=(0,-.4),kind=1,night=1,view=(.03,.97,.2,.95),grid=(-5,-2.4,5,4.7),
  light=dict(up=[.36,.46,.46],dn=[.20,.26,.24],fill=[.34,.40,.40],sun=[0,0,0]),lamps=[[-4.3,.9,2.6,.7],[4.3,.9,2.6,.7],[4.3,3.5,3.0,.7],[-4.3,3.5,3.0,.6]],
  reg=[(box(-3.85,-2.2,4.7,4.45),f0)],ob=[B(x-.6,1.05,x+.6,3.3,r=.22) for x in (-2.05,0,2.0)]+[P(4.45,2.5,.52),P(4.5,1.7,.46),B(3.95,-1.0,4.8,-.2,r=.18),box(3.3,4.2,3.85,4.7).buffer(.1),box(-4.6,.5,-4.2,1.2).buffer(.15),box(4.3,.5,5,1.2).buffer(.12)]),
 basin=dict(cam=(0,-24,9.6),target=(0,2.6,.62),vfov=23.6,size=(2430,1080),near=16,far=400,sun=(.58,.50,-.66),start=(-.5,4.4),kind=1,view=(.012,.988,.05,1.35),grid=(-13.5,-5,13.5,8),stairs=[-9.2,1.7,-5.1,3.05],
  light=dict(up=[.50,.60,.66],dn=[.40,.34,.26],fill=[.38,.35,.30],sun=[2.0,1.55,1.05]),lamps=[[.3,3.75,3.22,-9,'lampLit']],
  reg=[(box(-12.6,3.3,12.6,8.0),f0),(box(-10.1,2.0,-9.2,3.3),f0),(box(-9.2,2.0,-5.17,2.78),lambda x,y:-(x+9.2)/4.03*2.6),(box(-5.17,1.35,-4.5,2.72),lambda x,y:-2.62),(box(-4.5,-3.6,11.6,2.72),lambda x,y:-2.60-.055*(2.8-y)),(box(-11.6,-3.6,-4.5,1.35),lambda x,y:-2.60-.055*(2.8-y))],
  ob=[P(.3,3.75,.42),B(-2.0,5.05,-1.1,5.5,r=.16),P(6.9,4.6,.32),P(6.9,5.6,.34)]+[P(x,3.25,.40) for x in (-7.4,-4.6,2.4,5.4,11.6)]+[P(3.35,4.35,.52),B(8.5,6.2,10.2,7.2,r=.16),P(9.4,5.7,.45),P(-6.9,6.7,.60),P(-6.1,6.8,.55),P(-11.9,6.4,.66),P(-12.8,6.7,.5),P(12.9,5.3,.62),P(10.9,6.7,.55),P(4.6,6.9,.52),box(-10.35,1.4,-5.1,1.95)]+[P(x,2.15,.5) for x in (-3.2,.3,3.8)]+[P(1.7,-1.6,1.0),P(-1.3,-3.5,.8),box(-14,-4,-7.9,-2.7).buffer(.1),P(5.0,-4.6,1.0),P(-12.6,-.4,1.1)]+[P(x,8.1,.5) for x in (-11.2,-7.7,-.9,3.0,8.6,2.2)]),
 loft=dict(cam=(1.35,-6.6,4.5),target=(-.12,2.45,1.02),vfov=29.5,size=(1620,1080),near=4,far=20,sun=(.86,-.16,-.60),start=(-.6,.35),kind=1,view=(.04,.95,.2,.965),grid=(-3,-1.6,3,4.6),
  light=dict(up=[.40,.38,.34],dn=[.32,.22,.15],fill=[.40,.34,.26],sun=[2.7,2.0,1.2]),lamps=[[-2.6,2.12,1.1,1.1],[-2.62,2.12,1.12,-9]],
  reg=[(box(-2.72,-1.5,2.75,4.2),f0)],
  ob=[B(-3,1.92,-2.1,3.48),P(-1.7,2.6,.45),B(1.82,1.9,3,4.6),B(1.94,1.13,2.9,1.7),B(2.5,-.4,3,1.05),B(.1,4.12,.68,4.6),P(-2.62,3.95,.46),P(-2.6,.75,.36),B(-2.75,.03,-1.55,.07),P(1.28,4.4,.42)]))
def layered(name,r):
    V=[];ix={};T=[];E=[]; reg=r['reg']
    def vid(*p):
        k=tuple(round(q,3) for q in p)
        if k not in ix: ix[k]=len(V); V.append(k)
        return ix[k]
    for n,(a,h) in enumerate(reg):
        x0,y0,x1,y1=a.bounds
        for i in range(max(1,round((x1-x0)/1.3))):
            k=max(1,round((x1-x0)/1.3)); c=a.intersection(box(x0+(x1-x0)*i/k,y0,x0+(x1-x0)*(i+1)/k,y1))
            for p in (c.geoms if hasattr(c,'geoms') else [c]):
                if p.geom_type=='Polygon' and p.area>.001:
                    for t in constrained_delaunay_triangles(p).geoms: T.append([vid(x,y,h(x,y)) for x,y in list(t.exterior.coords)[:3]])
        b=a.boundary
        for m in (n-1,n+1):                       # open the seam where one floor runs on into the next
            if 0<=m<len(reg):
                o,oh=reg[m]; s=b.intersection(o.buffer(.02))
                for q in (s.geoms if hasattr(s,'geoms') else [s]):
                    if q.is_empty or q.geom_type not in('LineString','MultiLineString'): continue
                    c=q.centroid
                    if abs(h(c.x,c.y)-oh(c.x,c.y))<.3: b=b.difference(q.buffer(.021))
        for q in (b.geoms if hasattr(b,'geoms') else [b]):
            co=list(q.simplify(.012).coords)
            if q.length>.01: E.append([[round(x,3),round(y,3),round(h(x,y),3)] for x,y in co])
    d={k:r[k] for k in ('cam','target','vfov','size','near','far','start','kind','light','lamps','grid','night','layers') if k in r}; d.update(sun=[round(x,5) for x in nrm(r['sun'])],verts=V,tris=T,edge=E)
    os.makedirs(f'../rooms/{name}',exist_ok=True); json.dump(d,open(f'../rooms/{name}/room.json','w'),separators=(',',':')); print(name,'tris',len(T),'edges',[len(e) for e in E])
def build(name):
    r=ROOMS[name]
    if r.get('layers'): return layered(name,r)
    C=r['cam']; F=nrm([a-b for a,b in zip(r['target'],C)]); R=nrm(crs(F,(0,0,1))); U=crs(R,F); ty=math.tan(math.radians(r['vfov'])/2); tx=ty*r['size'][0]/r['size'][1]
    def g(u,v): d=[F[i]+R[i]*(2*u-1)*tx+U[i]*(1-2*v)*ty for i in range(3)]; t=-C[2]/d[2]; return (C[0]+d[0]*t,C[1]+d[1]*t)
    u0,u1,v0,v1=r['view']; view=Polygon([g(u0,v1),g(u1,v1),g(u1,max(v0,.36)),g(u0,max(v0,.36))]); ob=unary_union(r['ob'])
    W=unary_union([a.difference(ob).intersection(view) for a,_ in r['reg']]).buffer(1e-4); st=Point(r['start']); parts=list(W.geoms) if hasattr(W,'geoms') else [W]
    W=[p for p in parts if p.contains(st)]; assert W,(name,'start is not walkable',[round(p.area,1) for p in parts]); W=W[0]
    V=[];ix={};T=[]
    def vid(*p):
        k=tuple(round(q,3) for q in p)
        if k not in ix: ix[k]=len(V); V.append(k)
        return ix[k]
    for a,h in r['reg']:
        q=a.difference(ob).intersection(view).intersection(W); x0,y0,x1,y1=a.bounds; nx=max(1,round((x1-x0)/1.5)); ny=max(1,round((y1-y0)/1.5))
        for i in range(nx):
            for j in range(ny):
                c=q.intersection(box(x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny,x0+(x1-x0)*(i+1)/nx,y0+(y1-y0)*(j+1)/ny))
                for p in (c.geoms if hasattr(c,'geoms') else [c]):
                    if p.geom_type!='Polygon' or p.area<.001: continue
                    for t in constrained_delaunay_triangles(p).geoms: T.append([vid(x,y,h(x,y)) for x,y in list(t.exterior.coords)[:3]])
    E=W.simplify(.012); edge=[[[round(a,3) for a in q] for q in ring.coords] for ring in [E.exterior,*E.interiors]]
    d={k:r[k] for k in ('cam','target','vfov','size','near','far','start','kind','light','lamps','grid','night','stairs') if k in r}; d.update(sun=[round(x,5) for x in nrm(r['sun'])],verts=V,tris=T,edge=edge)
    os.makedirs(f'../rooms/{name}',exist_ok=True); json.dump(d,open(f'../rooms/{name}/room.json','w'),separators=(',',':'))
    print(name,'tris',len(T),'area',round(W.area,1),'other bits',[round(p.area,1) for p in parts],'front edge y',[round(g(u,v1)[1],2) for u in (.1,.5,.9)])
for n in (sys.argv[1:] or ROOMS): build(n)
