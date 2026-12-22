from play import *
D2=dict(met=1,bram=1,wenna=1,unlocked=1,portrait=1,journal=1,told=1,done=1,c2=1,oil=1,mark=1,askedSea=1,done2=1,l1=1,l2=1,l3=1,l4=1)
def st8(**k): d=dict(room='harbour',x=-1.2,y=2.9,yaw=1,f=dict(D2),items=['table','key','page','oil'],coins=12,xp=280,gear=dict(boots=1,lantern=1)); f=k.pop('f',{}); d.update(k); d['f'].update(f); return d
START="(async()=>{for(let i=0;i<500&&(!game.room||game.busy);i++){game.step(1/60);await new Promise(r=>setTimeout(r,40))}})()"
def begin(pg): pg.evaluate("game.stop();document.querySelector('#cont').click()"); pg.evaluate(START)
def run(pg,js,t=''):
    pg.evaluate('(async()=>{log.length=0;const room=async r=>{for(let i=0;i<900&&(game.room!==r||game.busy);i++){game.step(1/60);if(!document.querySelector("#say").hidden&&i%20==0)game.use();await new Promise(q=>setTimeout(q,10))} if(game.room!==r)log.push("NEVER REACHED "+r)};const walk=async(k,s)=>{game.keys.add(k);await T(s);game.keys.clear()};const click=async()=>{for(let i=0;i<30&&game.busy;i++){game.use();await T(.25)}};'+js+'})()'); print('--',t); print('\n'.join(pg.evaluate('log')),'\n   =>',pg.evaluate('[game.room,game.busy,game.st.x.toFixed(2),game.st.y.toFixed(2),game.st.z.toFixed(2),JSON.stringify(game.S.f.pon||0),JSON.stringify(game.S.f.mir||0),JSON.stringify(game.S.f.tank||0),game.S.xp]'))
def strip(names,out='sheet'):
    import cv2,numpy as np; a=[cv2.imread(f'build/{n}.jpg') for n in names]; h=min(x.shape[0] for x in a); a=[cv2.resize(x,(int(x.shape[1]*h/x.shape[0]),h),interpolation=cv2.INTER_AREA) for x in a]; m=np.hstack(a); k=min(1,1900/m.shape[1]); cv2.imwrite(f'build/{out}.jpg',cv2.resize(m,None,fx=k,fy=k,interpolation=cv2.INTER_AREA))
