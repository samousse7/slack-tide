"""Blender output -> the files the game loads. usage: python3 bakeroom.py hall|harbour|loft"""
import OpenEXR, numpy as np, cv2, os, sys, json
n=sys.argv[1]; J=json.load(open(f'../rooms/{n}/room.json')); W,H=J['size']; NEAR,FAR=J['near'],J['far']
D={'hall':'build/'}.get(n,f'build/{n}/'); O=f'../rooms/{n}/'
CFG=dict(hall=dict(exp=.92,beam=.040,glow=.20,sat=1.12,haze=0),harbour=dict(exp=.80,beam=0,glow=.10,sat=1.18,haze=1/1400),loft=dict(exp=1.15,beam=.055,glow=.16,sat=1.08,haze=0),market=dict(exp=2.15,beam=0,glow=.12,sat=1.12,haze=0),basin=dict(exp=.88,beam=0,glow=.10,sat=1.10,haze=1/1400),slip=dict(exp=1.9,beam=0,glow=.14,sat=1.12,haze=0),tower=dict(exp=1.45,beam=0,glow=.14,sat=1.06,haze=0),works=dict(exp=1.65,beam=0,glow=.14,sat=1.08,haze=0),wenna=dict(exp=1.45,beam=0,glow=.14,sat=1.02,haze=0))[n]
def part(f,k):
    for p in OpenEXR.File(D+f+'.exr').parts:
        if k in p.name() and 'sun' not in p.name(): return list(p.channels.values())[0].pixels
dn='depth_bare' if n=='hall' and os.path.exists(D+'depth_bare.exr') else 'depth'
zr=part(dn,'Depth'); z=np.clip(zr,NEAR,FAR); q=(1/z-1/FAR)/(1/NEAR-1/FAR); q=(np.round(q*8191)*(65535/8191)).round().astype(np.uint16)
cv2.imwrite(O+'depth.png',np.dstack([np.zeros_like(q,np.uint8),(q&255).astype(np.uint8),(q>>8).astype(np.uint8)]),[cv2.IMWRITE_PNG_COMPRESSION,9])
rs=lambda a:cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC) if a.shape[:2]!=(H,W) else a.astype(np.float32)
src='final' if os.path.exists(D+'final.exr') else 'preview'; c=np.maximum(rs(part(src,'Combined')[...,:3]),0)
if n=='hall':
    zold=part('depth_old','Depth'); znew=part('depth','Depth'); yy=np.arange(H)[:,None]
    leak=cv2.dilate(((np.abs(zold-znew)>1.0)&(yy>600)).astype(np.uint8),np.ones((5,5),np.uint8)); dark=cv2.erode(np.minimum(c,.9),np.ones((7,7),np.uint8)); c=np.where(leak[...,None]>0,dark,c)
    if os.path.exists(D+'final_bare.exr'):      # drop in the patch without the rings
        p=np.maximum(part('final_bare','Combined')[...,:3],0).astype(np.float32); h,w=p.shape[:2]; x0,y0=round(985),180; a=np.zeros((h,w),np.float32); a[14:-14,14:-14]=1; a=cv2.GaussianBlur(a,(0,0),6)[...,None]; c[y0:y0+h,x0:x0+w]=c[y0:y0+h,x0:x0+w]*(1-a)+p*a; print('patched orrery',p.shape)
if os.path.exists(D+'patch.exr') and n!='hall':
    x0,y0,x1,y1=json.load(open(D+'patch.json')); p=np.maximum(part('patch','Combined')[...,:3],0).astype(np.float32); h,w=p.shape[:2]; a=np.pad(np.ones((h,w),np.float32),1); a[0,:]=0 if y0>0 else 1; a[-1,:]=0; a[:,0]=0 if x0>0 else 1; a[:,-1]=0; a=np.clip(cv2.distanceTransform((a>0).astype(np.uint8),cv2.DIST_L2,5)[1:-1,1:-1]/12,0,1)[...,None]; c[y0:y0+h,x0:x0+w]=c[y0:y0+h,x0:x0+w]*(1-a)+p*a
sun=np.maximum(rs(part('sun','Combined')[...,:3]),0) if os.path.exists(D+'sun.exr') else c*0
beam=np.zeros((H,W,1),np.float32); bf=D+'beam.npy'
if CFG['beam'] and os.path.exists(bf):
    b=np.load(bf).astype(np.float32); b=cv2.GaussianBlur(cv2.medianBlur(b,3),(0,0),1.8); zl=z[2::4,2::4].astype(np.float32); acc=np.zeros((H,W),np.float32); ws=acc.copy(); yy,xx=np.mgrid[0:H,0:W]
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            j=np.clip(yy//4+dy,0,H//4-1); i=np.clip(xx//4+dx,0,W//4-1); w=np.exp(-((yy%4-1.5-4*dy)**2+(xx%4-1.5-4*dx)**2)/14)*np.exp(-np.abs(np.log(zl[j,i]/z))*30)+1e-6; acc+=w*b[j,i]; ws+=w
    beam=(acc/ws).astype(np.float32)[...,None]
gl=cv2.resize(np.minimum(c,6),(W//8,H//8),interpolation=cv2.INTER_AREA); gl=cv2.resize(cv2.GaussianBlur(np.maximum(gl-.9,0),(0,0),9),(W,H),interpolation=cv2.INTER_LINEAR)
if CFG['haze']: k=(1-np.exp(-np.minimum(zr,1500)*CFG['haze']))[...,None].astype(np.float32); k[zr>5000]=0; c=c*(1-k)+np.array([.92,.88,.78],np.float32)*k
add=beam*np.array([1.0,.78,.48],np.float32)*CFG['beam']+gl*CFG['glow']
def tone(x): x=x*CFG['exp']; x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); x=np.clip(x,0,1)**(1/2.2); l=x.mean(2,keepdims=True); return np.clip(l+(x-l)*CFG['sat'],0,1)
full=tone(c+add); shade=tone(np.maximum(c-sun*.97,0)+add); k=1-shade.mean(2)/np.maximum(full.mean(2),1e-3); k=cv2.medianBlur(np.clip(k,0,1).astype(np.float32),5); t=np.clip((k-.10)/.14,0,1); k=k*t*t*(3-2*t)
cv2.imwrite(O+'sun.png',cv2.resize(cv2.GaussianBlur(k,(0,0),1)*255,(W//2,H//2),interpolation=cv2.INTER_AREA).astype(np.uint8)//4*4,[cv2.IMWRITE_PNG_COMPRESSION,9])
cv2.imwrite(O+'pic.jpg',(full[...,::-1]*255+np.random.default_rng(0).random(full.shape)*.8).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,88,cv2.IMWRITE_JPEG_PROGRESSIVE,1])
if os.path.exists(D+'grid.npy') and n!='hall':
    g=np.load(D+'grid.npy').astype(np.float32); g=cv2.GaussianBlur(cv2.resize(g,None,fx=2,fy=2,interpolation=cv2.INTER_LINEAR),(0,0),.8); cv2.imwrite(O+'light.png',(np.dstack([g[...,0]*0,g[...,1],g[...,0]])*255).astype(np.uint8))
if J.get('night') and not os.path.exists(D+'grid.npy'): cv2.imwrite(O+'light.png',np.zeros((8,8,3),np.uint8))
if J.get('night') and os.path.exists(D+'albedo.exr'):      # plain surface colour, so street lamps and the hand lantern can light the picture live
    al=np.clip((lambda q:q if q is not None else part('albedo','Diffuse Color'))(part('albedo','DiffCol')) if os.path.exists(D+'albedo.exr') else np.full((H//2,W//2,3),.4),0,1)[...,:3].astype(np.float32); al=cv2.bilateralFilter(al,5,.1,3)**(1/2.2); cv2.imwrite(O+'albedo.jpg',(al[...,::-1]*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,82])
if J.get('night') and any(l[3]<0 for l in J['lamps']) and os.path.exists(D+'albedo.exr'):
    pn=[p for p in OpenEXR.File(D+'albedo.exr').parts if 'Normal' in p.name()][0].channels; nr=np.dstack([[v.pixels for k,v in pn.items() if k.endswith(c)][0] for c in ('X','Y','Z')]).astype(np.float32); nr=nr/np.maximum(np.linalg.norm(nr,axis=2,keepdims=True),1e-3); cv2.imwrite(O+'normal.jpg',np.clip((nr[...,::-1]*.5+.5)*255,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,88])
print(n,src,{f:os.path.getsize(O+f) for f in sorted(os.listdir(O))})
