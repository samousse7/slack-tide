"""Sculpts the main character as smooth solid shapes, then turns them into one skinned mesh -> site/hero.json
Axes here match the game: x = his left, y = up, z = forward. Units are metres."""
import numpy as np, json, struct, math
from skimage.measure import marching_cubes
import fast_simplification as fs
A=lambda *v:np.array(v,np.float32); ln=lambda v:np.sqrt((v*v).sum(-1)); cl=lambda x,a=0,b=1:np.clip(x,a,b)
def ss(a,b,x): t=cl((x-a)/(b-a)); return t*t*(3-2*t)
def rc(P,a,b,ra,rb=None): a,b=A(*a),A(*b); rb=ra if rb is None else rb; ba=b-a; t=cl(((P-a)@ba)/(ba@ba)); return ln(P-a-t[:,None]*ba)-(ra+(rb-ra)*t)
def ell(P,c,r): q=P-A(*c); r=A(*r); k0=ln(q/r); k1=ln(q/(r*r))+1e-9; return k0*(k0-1)/k1
def rbox(P,c,h,r=.01): q=np.abs(P-A(*c))-A(*h)+r; return ln(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def smin(a,b,k): h=cl(.5+.5*(b-a)/k); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def U(k,*d):
    r=d[0]
    for q in d[1:]: r=smin(r,q,k)
    return r
mir=lambda P:P*A(-1,1,1)
def chain(P,pts,r0,r1):
    n=len(pts)-1; d=None
    for i in range(n): q=rc(P,pts[i],pts[i+1],r0+(r1-r0)*(i/n)**1.25,r0+(r1-r0)*((i+1)/n)**1.25); d=q if d is None else np.minimum(d,q)
    return d
# ---------- joints ----------
S=A(.168,1.408,-.014); d1=A(math.sin(.26),-math.cos(.26),.02); E=S+.272*d1; d2=A(math.sin(.17),-math.cos(.17),.06); W=E+.245*d2/ln(d2)
J=[('hips',-1,0,.93,0),('spine',0,0,1.05,-.005),('chest',1,0,1.19,-.010),('neck',2,0,1.445,-.016),('head',3,0,1.530,-.008)]
for s,n in ((1,'L'),(-1,'R')):
    b=len(J); J+=[('clav'+n,2,.03*s,1.41,-.012),('arm'+n,b,S[0]*s,S[1],S[2]),('fore'+n,b+1,E[0]*s,E[1],E[2]),('hand'+n,b+2,W[0]*s,W[1],W[2])]
for s,n in ((1,'L'),(-1,'R')):
    b=len(J); J+=[('thigh'+n,0,.090*s,.910,0),('shin'+n,b,.093*s,.490,.008),('foot'+n,b+1,.095*s,.085,-.016),('toe'+n,b+2,.100*s,.030,.085)]
J+=[('hairF',4,0,1.70,.055),('hairB',4,0,1.68,-.075),('bag',0,-.17,1.02,-.03)]
I={j[0]:i for i,j in enumerate(J)}
# ---------- shapes ----------
def head(P):
    d=U(.030,ell(P,(0,1.640,-.012),(.077,.090,.092)),ell(P,(0,1.592,.022),(.0625,.082,.070)),rc(P,(0,1.560,.030),(0,1.513,.058),.049,.023))
    for q in (P,mir(P)): d=smin(d,ell(q,(.036,1.576,.050),(.027,.026,.026)),.022); d=smax(d,-ell(q,(.034,1.608,.104),(.024,.015,.018)),.012); d=smin(d,ell(q,(.079,1.598,-.010),(.010,.026,.017)),.008)
    d=smin(d,rc(P,(0,1.616,.084),(0,1.584,.103),.0052,.0088),.011); d=smin(d,ell(P,(0,1.5485,.083),(.017,.0055,.0075)),.007)
    return smin(d,rc(P,(0,1.42,-.016),(0,1.56,-.010),.047,.043),.022)
R=np.random.default_rng(5); LOCKS=[]
def lock(*pts,r=.022,t=.003): LOCKS.append((pts,r,t))
lock((.030,1.728,.045),(.002,1.717,.094),(-.030,1.668,.114),(-.050,1.606,.104),r=.024); lock((.018,1.730,.040),(-.030,1.718,.086),(-.064,1.668,.092),(-.083,1.590,.072),r=.025)
lock((.040,1.726,.042),(.030,1.710,.098),(.010,1.672,.117),(-.010,1.628,.117),r=.019); lock((.046,1.724,.040),(.056,1.705,.088),(.062,1.655,.098),(.056,1.606,.096),r=.020)
lock((.050,1.715,.030),(.076,1.690,.066),(.088,1.635,.062),(.086,1.560,.050),r=.021); lock((-.040,1.725,.025),(-.080,1.692,.050),(-.095,1.635,.044),(-.093,1.552,.038),r=.022)
for s in (1,-1):
    lock((s*.056,1.705,.000),(s*.094,1.655,.008),(s*.100,1.590,.000),(s*.090,1.528,.004),r=.031); lock((s*.056,1.705,-.035),(s*.096,1.645,-.040),(s*.102,1.575,-.050),(s*.104,1.512,-.066),r=.033)
for i,a in enumerate(np.linspace(-1.12,1.12,5)):
    sx,cz=math.sin(a),-math.cos(a); q=(.010,-.012,.004,-.008,.012)[i]; lock((sx*.045,1.722,cz*.050-.012),(sx*.092,1.670,cz*.096-.012),(sx*.104,1.598+q,cz*.112-.012),(sx*.110+.010*(i%2),1.536+q,cz*.136-.012),r=.037)
for i,a in enumerate(np.linspace(-.95,.95,4)):
    sx,cz=math.sin(a),-math.cos(a); q=(-.008,.006,-.012,.004)[i]; lock((sx*.05,1.640,cz*.060-.012),(sx*.080,1.580,cz*.082-.012),(sx*.076,1.525+q,cz*.088-.012),(sx*.074,1.468+q,cz*.108-.012),r=.031)
for a,b,c,e in (((.012,1.728,.050),(.022,1.762,.010),(.030,1.768,-.050),(.050,1.758,-.112)),((-.020,1.728,.045),(-.034,1.760,.004),(-.046,1.764,-.052),(-.074,1.748,-.108)),((.046,1.718,.030),(.066,1.738,-.010),(.082,1.732,-.060),(.108,1.712,-.104)),((-.050,1.716,.028),(-.070,1.734,-.012),(-.086,1.726,-.060),(-.114,1.704,-.100)),
              ((.000,1.735,-.010),(-.006,1.765,-.050),(-.008,1.755,-.100),(-.010,1.728,-.152)),((.020,1.735,.030),(.004,1.772,.030),(-.022,1.785,.010),(-.056,1.792,-.018)),((.030,1.735,.010),(.046,1.768,.000),(.066,1.778,-.024),(.094,1.776,-.052))):
    lock(a,b,c,e,r=.030,t=.0025)
def hair(P):
    d=ell(P,(0,1.648,-.016),(.0885,.0955,.1005)); d=smax(d,-ell(P,(0,1.560,.098),(.080,.110,.080)),.014); d=smax(d,1.545-P[:,1]-.6*np.minimum(P[:,2]+.02,0),.01)
    for p,r,t in LOCKS: d=smin(d,chain(P,p,r,t),.0075)
    return d
def torso(P,folds=True):
    x,y,z=P.T; d=U(.050,ell(P,(0,1.300,-.006),(.152,.165,.106)),rc(P,(-.128,1.402,-.016),(.128,1.402,-.016),.056),ell(P,(0,1.095,.0),(.122,.170,.092)),ell(P,(0,.985,0),(.140,.085,.108)))
    for q in (P,mir(P)): d=smin(d,rc(q,(0,1.452,-.022),(.115,1.420,-.020),.042,.050),.03)
    d=smin(d,ell(P,(.055,1.315,.052),(.075,.075,.055)),.04); d=smin(d,ell(P,(-.055,1.315,.052),(.075,.075,.055)),.04)
    if folds:
        f=.0024*np.sin(y*120+x*38+np.sin(x*30)*1.2)*np.exp(-((y-1.045)/.055)**2)+.0016*np.sin((y+np.abs(x)*.9)*95)*np.exp(-((y-1.17)/.08)**2); d=d+f
        e=.050+.020*ss(1.20,1.42,y)-.03*ss(1.38,1.47,y); front=ss(.0,.03,z); d=d-.0045*front*ss(-e-.004,-e+.002,x)*(1-ss(e+.09,e+.14,x))
    return d
def coat(P): return smax(torso(P),.948-P[:,1],.006)
def collar(P):
    x,y,z=P.T; r=np.sqrt((x/1.10)**2+(z+.012)**2); R0=.064+.20*(y-1.45); d=np.abs(r-R0)-.0055; d=smax(d,np.maximum(1.435-y,y-(1.532-.10*np.maximum(z,0)-.0*x)),.004); return smax(d,np.minimum(.030-np.abs(x),z)*1.0,.006)
def armco(P,a,b): v=b-a; L=ln(v); t=((P-a)@v)/L; return t,L
def sleeve(P):
    q=P; t,L=armco(q,S,E); t2,L2=armco(q,E,W); ang=np.arctan2(q[:,2]-E[2],q[:,0]-E[0])
    d=U(.018,rc(q,S,E,.0585,.0480),rc(q,E,W,.0480,.0420),ell(q,S+A(-.006,.004,0),(.060,.056,.060)))
    d=d+.0030*np.sin((t-L)*105+np.sin(ang)*1.6)*np.exp(-((t-L)/.060)**2)+.0022*np.sin(t2*130+ang)*np.exp(-((t2-L2+.10)/.045)**2)+.0016*np.sin(t*80+ang*2)*np.exp(-((t-.09)/.06)**2)
    return smax(d,t2-L2+.012,.004)
def cuff(P): t2,L2=armco(P,E,W); return smax(smax(rc(P,E,W,.0530,.0505),-(rc(P,E,W,.040,.0365)),.003),np.maximum(t2-L2+.004,L2-.074-t2),.004)
hx=d2/ln(d2); 
def hand(P):
    q=P-W; y=-(q@hx); q=np.stack([q[:,0]-hx[0]*(q@hx),y,q[:,2]-hx[2]*(q@hx)],-1).astype(np.float32)
    d=U(.014,rbox(q,(0,-.048,.002),(.0135,.040,.034),.013),rc(q,(0,.01,0),(0,-.03,0),.026,.024))
    for i,z in enumerate((.0285,.0100,-.0085,-.0265)):
        l=(.92,1.05,1.0,.82)[i]; d=smin(d,chain(q,[(0,-.080,z),(-.003,-.080-.036*l,z*.97),(-.016,-.080-.064*l,z*.93),(-.030,-.080-.078*l,z*.90)],.0098,.0078),.004)
    return smin(d,chain(q,[(-.002,-.022,.026),(-.009,-.055,.049),(-.015,-.084,.052)],.0128,.0088),.008)
def legs1(P):
    x,y,z=P.T; an=np.arctan2(z,x-.09); d=U(.030,rc(P,(.088,.905,0),(.093,.49,.010),.080,.0560),rc(P,(.093,.49,.010),(.095,.33,-.002),.0560,.0500))
    return d+.0028*np.sin(y*105+an*1.5)*np.exp(-((y-.47)/.055)**2)+.0024*np.sin(y*140-an)*np.exp(-((y-.425)/.03)**2)
def trousers(P): return smin(np.minimum(legs1(P),legs1(mir(P))),ell(P,(0,.945,-.004),(.133,.090,.098)),.035)
def bootraw(P):
    d=U(.030,rc(P,(.095,.40,-.002),(.095,.115,-.016),.0580,.0440),rc(P,(.095,.060,-.040),(.099,.050,.065),.0400,.0385)); d=smin(d,ell(P,(.101,.040,.096),(.0410,.0320,.0520)),.022); return d+.0018*np.sin(P[:,1]*150)*np.exp(-((P[:,1]-.135)/.03)**2)
def boot(P): return smax(bootraw(P),.018-P[:,1],.004)
def sole(P): x,y,z=P.T; d=smax(bootraw(P*A(1,0,1)+A(0,.045,0))-.0045,np.abs(y-.012)-.012,.004); return smax(d,-rc(P,(.0,-.006,.022),(.2,-.006,.022),.020),.004)
def bcuff(P): x,y,z=P.T; return smax(smax(rc(P,(.095,.44,-.001),(.095,.36,-.003),.0695,.0655),-rc(P,(.095,.44,-.001),(.095,.36,-.003),.054,.052),.003),np.abs(y-.402-.10*(z+.002)*0)-.030,.006)
def straps(P):
    y=P[:,1]; d=bootraw(P)-.0055; return np.minimum(smax(d,np.abs(y-.285)-.010,.003),smax(d,np.abs(y-.150-.25*(P[:,2]+.02))-.0105,.003))
def bbuck(P): return np.minimum(rbox(P,(.1535,.285,.004),(.0045,.0145,.0125),.003),rbox(P,(.1445,.153,-.004),(.0045,.014,.0125),.003))
def zfront(f,x,y,lo=.02,hi=.2):
    z=np.linspace(lo,hi,721,dtype=np.float32); d=f(np.stack([np.full_like(z,x),np.full_like(z,y),z],-1)); i=np.nonzero(d<0)[0]; return float(z[i[-1]])
def belt(P): return smax(torso(P,False)-.0075,np.abs(P[:,1]-.985)-.0215,.004)
zb=zfront(torso,0,.985)
def buckle(P): return smax(rbox(P,(0,.985,zb+.008),(.030,.026,.0065),.006),-rbox(P,(0,.985,zb+.016),(.019,.015,.010),.003),.002)
BT=[(x,y,zfront(torso,x,y)) for y in (1.350,1.275,1.200,1.125,1.055) for x in (-.034,.056)]
def buttons(P): return np.minimum.reduce([ell(P,(x,y,z+.001),(.0088,.0088,.0048)) for x,y,z in BT])
p0=A(.095,1.45,0); n0=A(-.46,.27,0)/math.hypot(.46,.27)
def strap(P): return smax(smax(torso(P,False)-.0105,np.abs((P-p0)@n0)-.0145,.003),1.0-P[:,1],.004)
B0=(-.232,.885,-.030)
def bag(P): return smin(rbox(P,B0,(.034,.086,.108),.016),rbox(P,(B0[0]-.004,B0[1]+.026,B0[2]),(.040,.068,.114),.018),.004)
def bagst(P): return np.minimum(rbox(P,(B0[0]-.043,B0[1]-.012,B0[2]),(.005,.066,.013),.003),rc(P,(-.176,1.010,-.030),(B0[0],B0[1]+.075,B0[2]),.012))
def stud(P): return rbox(P,(B0[0]-.049,B0[1]-.036,B0[2]),(.0035,.013,.0115),.003)
def pad(P):
    t,L=armco(P,S,E); c=S+A(-.004,.004,0); o=lambda g:ell(P,c,(.0625+g,.0600+g,.0625+g)); th=lambda g,k:np.maximum(o(g),-o(g-k))
    a=smax(smax(o(.0140),-o(.004),.002),np.maximum(t-.026,-.072-t),.004); b=smax(smax(np.minimum(o(.0085),rc(P,S,E,.0680,.0590)),-np.minimum(o(-.004),rc(P,S,E,.054,.044)),.002),np.maximum(t-.072,.012-t),.004); return np.minimum(a,b)
def scarf(P):
    x,y,z=P.T; an=np.arctan2(x,z); o=None
    for cy,rx,rz,tr,tl,ph in ((1.462,.088,.080,.0330,.16,0),(1.4965,.080,.073,.0260,-.02,1.7)):
        r=np.sqrt((x/rx)**2+((z+.010)/rz)**2); rad=(r-1)*(rx+rz)/2; yy=(y-cy+tl*z+.006*np.sin(an+ph*2))/1.04; tb=np.arctan2(yy,rad); d=np.hypot(rad,yy)-tr-.0030*np.sin(tb*5+an*2+ph)-.0022*np.sin(an*7+tb*2+ph*3); o=d if o is None else smin(o,d,.007)
    return smin(o,rc(P,(.030,1.462,.078),(.046,1.405,.106),.030,.020),.014)
# ---------- parts: name, shape, box, cell, triangles, material, mirrored copy ----------
def bx(*v): return np.array(v,float)
PARTS=[('head',head,bx(-.10,1.40,-.12,.10,1.76,.13),.0036,3600,0,0),('hair',hair,bx(-.14,1.43,-.18,.14,1.83,.14),.0038,7000,1,0),('coat',coat,bx(-.22,.93,-.15,.22,1.51,.15),.0055,3600,2,0),('collar',collar,bx(-.11,1.42,-.11,.11,1.55,.10),.0032,900,2,0),
 ('sleeve',sleeve,bx(.08,.86,-.10,.36,1.49,.10),.0050,2000,2,1),('cuff',cuff,bx(.20,.88,-.07,.35,1.02,.09),.0035,620,3,1),('hand',hand,bx(.23,.70,-.07,.36,.94,.10),.0028,1900,10,1),('trousers',trousers,bx(-.18,.30,-.13,.18,1.02,.13),.0062,2600,4,0),
 ('boot',boot,bx(.02,.0,-.11,.18,.46,.17),.0045,1700,5,1),('sole',sole,bx(.02,-.01,-.11,.18,.05,.18),.0035,700,6,1),('bcuff',bcuff,bx(.01,.35,-.09,.18,.45,.09),.0038,700,5,1),('straps',straps,bx(.02,.10,-.10,.18,.31,.10),.0034,900,8,1),('bbuck',bbuck,bx(.13,.13,-.03,.17,.31,.03),.0020,260,9,1),
 ('belt',belt,bx(-.17,.95,-.14,.17,1.02,.14),.0045,900,8,0),('buckle',buckle,bx(-.04,.95,.06,.04,1.02,.15),.0020,420,9,0),('buttons',buttons,bx(-.06,1.03,.05,.08,1.37,.15),.0022,700,9,0),('strap',strap,bx(-.19,.98,-.15,.17,1.50,.15),.0042,1100,8,0),
 ('bag',bag,bx(-.29,.78,-.16,-.17,1.0,.10),.0042,900,8,0),('bagst',bagst,bx(-.29,.79,-.06,-.15,1.03,.0),.0032,420,5,0),('stud',stud,bx(-.295,.82,-.05,-.27,.88,-.01),.0015,160,9,0),('pad',pad,bx(-.27,1.31,-.10,-.06,1.51,.09),.0034,1500,8,2),('scarf',scarf,bx(-.14,1.36,-.13,.14,1.55,.15),.0042,2600,7,0)]
COL={0:'#f2c6a6',1:'#4a2b40',2:'#2f3f78',3:'#232c55',4:'#3d3944',5:'#6d432a',6:'#2b201c',7:'#f25a3c',8:'#7f4f2e',9:'#dba647',10:'#4d3225'}
rgb=lambda h:A(*[int(h[i:i+2],16)/255 for i in (1,3,5)])
fm=lambda f,m:(lambda P:f(mir(P))) if m else f
def mesh(f,b,h):
    n=np.ceil((b[3:]-b[:3])/h).astype(int)+3; ax=[b[i]-h+np.arange(n[i])*h for i in range(3)]; g=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3).astype(np.float32); d=np.concatenate([f(c) for c in np.array_split(g,max(1,len(g)//400000))]).reshape(n); d=np.pad(d,1,constant_values=.05)
    v,t,_,_=marching_cubes(d,0); return (v-1)*h+b[:3]-h,t[:,::-1]
def grad(f,v,e=.0009):
    v=v.astype(np.float32); g=np.stack([f(v+A(*(e*np.eye(3)[i])))-f(v-A(*(e*np.eye(3)[i]))) for i in range(3)],-1); return g/np.maximum(ln(g),1e-9)[:,None]
OCC=[]                                                    # everything that can shade everything else
def occ(P):
    d=np.full(len(P),.09,np.float32)
    for f,b in OCC:
        k=((P>b[:3]-.02)&(P<b[3:]+.02)).all(-1)
        if k.any(): d[k]=np.minimum(d[k],f(P[k]))
    return d
def weights(n,P,s):
    n=n.split(':')[0]
    x,y,z=P.T; L=len(P); w=np.zeros((L,len(J)),np.float32); side='L' if s>0 else 'R'; ax=np.abs(x)
    def limb(a,b,c,d,j1,j2,r=.045):
        t1=((P*A(s,1,1)-j1[0])@j1[1]); t2=((P*A(s,1,1)-j2[0])@j2[1]); u=ss(-r,r,t1); v=ss(-.022,.022,t2) if d else 0*t1; w[:,I[b]]+=1-u; w[:,I[c]]+=u*(1-v)
        if d: w[:,I[d]]+=u*v
    if n in ('head','headwear'): h=ss(1.475,1.525,y); w[:,4]=h; w[:,3]=1-h
    elif n=='hair': r=ln(P-A(0,1.64,-.01)); o=ss(.098,.150,r+.35*np.maximum(1.62-y,0)); f=ss(.0,.05,z)*o; b=(1-ss(-.03,.03,z))*o; w[:,I['hairF']]=f; w[:,I['hairB']]=b; w[:,4]=1-f-b
    elif n in ('coat','belt','buckle','buttons','strap'):
        a=ss(.985,1.075,y); b=ss(1.10,1.23,y); c=ss(1.405,1.475,y)*(1-ss(.05,.10,ax)); w[:,0]=1-a; w[:,1]=a*(1-b); w[:,2]=a*b*(1-c); w[:,3]=a*b*c
        for q,e in ((1,'L'),(-1,'R')): k=ss(.075,.165,x*q)*ss(1.25,1.36,y); u=ss(.150,.215,x*q)*ss(1.27,1.36,y); m=w[:,1:4].copy(); w[:,1:4]=m*(1-k)[:,None]; g=m.sum(1)*k; w[:,I['clav'+e]]+=g*(1-u); w[:,I['arm'+e]]+=g*u
    elif n in ('collar','scarf'): h=ss(1.50,1.54,y)*.6 if n=='collar' else ss(1.485,1.525,y)*.45; c=1-ss(1.42,1.47,y); w[:,4]=h; w[:,2]=c*(1-h); w[:,3]=1-w[:,4]-w[:,2]
    elif n in ('sleeve','cuff','hand'):
        limb(None,'arm'+side,'fore'+side,'hand'+side,(E,d1/ln(d1)),(W,d2/ln(d2))); k=(1-ss(-.075,.030,(P*A(s,1,1)-S)@(d1/ln(d1)))); m=w[:,I['arm'+side]]*k; w[:,I['arm'+side]]-=m; w[:,I['clav'+side]]+=m
        if n=='cuff': w[:]=0; w[:,I['fore'+side]]=1
        if n=='hand': w[:]=0; v=ss(-.03,.01,(P*A(s,1,1)-W)@(d2/ln(d2))); w[:,I['hand'+side]]=v; w[:,I['fore'+side]]=1-v
    elif n=='pad': k=1-ss(-.075,.030,(P*A(-1,1,1)-S)@(d1/ln(d1))); w[:,I['clavR']]=k; w[:,I['armR']]=1-k
    elif n=='trousers':
        for q,e in ((1,'L'),(-1,'R')): sd=ss(-.022,.022,x*q); t=1-ss(.845,.955,y+.10*(.09-ax)*0); k=1-ss(.440,.545,y); w[:,I['thigh'+e]]+=sd*t*(1-k); w[:,I['shin'+e]]+=sd*t*k; w[:,0]+=sd*(1-t)
    elif n in ('boot','sole','bcuff','straps','bbuck'):
        k=1-ss(.060,.150,y+.35*np.maximum(-(z+.016),0)*0); t=ss(.045,.090,z)*k; w[:,I['shin'+side]]=1-k; w[:,I['foot'+side]]=k-t; w[:,I['toe'+side]]=t
        if n=='bcuff': w[:]=0; w[:,I['shin'+side]]=1
    elif n=='skirt': w[:,0]=1
    else: w[:,I['bag']]=1
    w=np.maximum(w,0); i=np.argsort(-w,1)[:,:4]; v=np.take_along_axis(w,i,1); v/=v.sum(1,keepdims=True); q=np.round(v*255).astype(int); q[:,0]+=255-q.sum(1); return i.astype(np.uint8),q.astype(np.uint8)
def build(PARTS,COL,path,about,tipc='#6a3d50',dark=True):
    OCC.clear()
    for n,f,b,*_,m in PARTS:
        b=np.array(b,float)
        if n in ('buttons','stud','bbuck','buckle'): continue
        if m in (0,1): OCC.append((f,b))
        if m==1: OCC.append((fm(f,1),bx(-b[3],b[1],b[2],-b[0],b[4],b[5])))
    V=[];NN=[];C=[];BI=[];BW=[];T=[];off=0
    for n,f,b,h,tc,mt,m in PARTS:
        b=np.array(b,float); mt,hexc=mt if isinstance(mt,tuple) else (mt,None); nm=n; n=n.split(':')[0]
        v,t=mesh(f,b,h) if m!=2 else mesh(f,bx(-b[3],b[1],b[2],-b[0],b[4],b[5]),h)
        r=max(0,1-tc/len(t)); v,t=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_reduction=r) if r>.02 else (v,t); N0=grad(f,v)
        fc=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); 
        if (fc*N0[t[:,0]]).sum()<0: t=t[:,::-1]
        for s in ((1,-1) if m==1 else (-1,) if m==2 else (1,)):
            P=(v*A(s,1,1) if s<0 else v).astype(np.float32); Q=N0*A(s,1,1) if s<0 else N0; TT=t[:,::-1] if s<0 else t
            ao=np.zeros(len(P)); 
            for k,q in enumerate((.010,.022,.040,.062)): ao+=np.maximum(0,q-occ((P+Q*q).astype(np.float32)))/q*(.42,.30,.20,.16)[k]
            ao=np.clip(1-ao,.12,1); x,y,z=P.T; cnt=np.zeros(len(P)); 
            for _ in range(3):
                sm=ao.copy(); cnt=np.ones(len(P))
                for a,b in ((0,1),(1,2),(2,0)): np.add.at(sm,TT[:,a],ao[TT[:,b]]); np.add.at(cnt,TT[:,a],1)
                ao=sm/cnt
            if not dark: ao=.42+.58*ao
            col=np.tile(rgb(hexc or COL[mt]),(len(P),1)); mine=hexc is None
            if n=='trousers' and dark: ao*=.42+.58*(1-ss(.50,.74,y))
            if n=='hand' and mine: tip=ss(.090,.094,(P*A(s,1,1)-W)@hx); col=col*(1-tip[:,None])+rgb(COL[0])*tip[:,None]
            if n=='bcuff': col=col*1.22
            if n=='hair': k=ss(.105,.175,ln(P-A(0,1.64,-.01)))[:,None]; col=col*(1-k)+rgb(tipc)*k
            if n=='pad': col=col*.80
            if n=='bagst': col=col*.82
            mat=np.full(len(P),mt,float) if n!='hand' or not mine else np.where(tip>.5,11,10)
            i,w=weights(n,P,s if m else 1); V.append(P); NN.append(Q); C.append(np.concatenate([np.clip(col,0,1),ao[:,None]],1)); BI.append(np.concatenate([i,mat[:,None]],1)); BW.append(w); T.append(TT+off); off+=len(P)
        print(f'{nm:14s} verts {len(v):5d} tris {len(t):5d}')
    V=np.concatenate(V); NN=np.concatenate(NN); C=np.concatenate(C); BI=np.concatenate(BI).astype(np.uint8); BW=np.concatenate(BW); T=np.concatenate(T); lo,hi=V.min(0),V.max(0)
    q=np.round((V-lo)/(hi-lo)*65535).astype(np.uint16); nq=np.round(NN*127).astype(np.int8); pad4=lambda b:b+b'\0'*(-len(b)%4)
    hd=json.dumps(dict(n=len(V),t=len(T),lo=lo.tolist(),hi=hi.tolist(),bones=[[j[0],j[1],*[round(float(c),5) for c in j[2:]]] for j in J]),separators=(',',':')).encode(); hd+=b' '*(-len(hd)%4)
    blob=struct.pack('<I',len(hd))+hd+pad4(np.pad(q,((0,0),(0,1))).tobytes())+pad4(np.pad(nq,((0,0),(0,1))).tobytes())+(np.clip(C,0,1)*255).round().astype(np.uint8).tobytes()+pad4(np.pad(BI[:,:4],((0,0),(0,0))).tobytes())+BW.tobytes()+pad4(BI[:,4].tobytes())+pad4(T.astype(np.uint16).tobytes())
    import base64; json.dump(dict(about=about+' mesh is base64: header, then positions, normals, colours, bones and triangles.',mesh=base64.b64encode(blob).decode()),open(path,'w')); print('total verts',len(V),'tris',len(T),'KB',len(blob)//1024,'height',lo[1],hi[1])
if __name__=='__main__': build(PARTS,COL,'site/hero.json','The main character, made by sculpt.py.')
