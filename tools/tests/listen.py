# Renders the game's sound to a file and measures it. python3 tests/listen.py [place]
from play import *
import base64,numpy as np
JS='''async([place,fx,sec])=>{ const O=OfflineAudioContext, off=new O(2,44100*sec,44100); Object.defineProperty(off,'state',{get:()=>'running'}); off.resume_=off.resume.bind(off); off.resume=()=>Promise.resolve(); window.AudioContext=function(){return off};
 const {makeSound}=await import('./js/sound.js'); const s=makeSound(); s.start(); s.room(place); let k=0; for(let t=.1;t<sec;t+=.1) off.suspend(t).then(()=>{ s.tick(.1); if(fx&&Math.abs((t%1.5)-.1)<.05&&fx[k]) s.fx(fx[k++]); if(!fx&&k++%5==0) s.step('stone',1); off.resume_() });
 const b=await off.startRendering(), a=b.getChannelData(0), i=new Int16Array(a.length); for(let n=0;n<a.length;n++) i[n]=Math.max(-1,Math.min(1,a[n]))*32767; let r=''; const u=new Uint8Array(i.buffer); for(let n=0;n<u.length;n+=8192) r+=String.fromCharCode(...u.subarray(n,n+8192)); return btoa(r) }'''
def go(pg):
    import wave
    for place,fx,sec in (('harbour',None,30),('basin',None,30),('wenna',None,30),('works',None,30),('hall',['tap','item','coin','level','write','bell','door','lamp','winch','turn','pour','dig','done','tide'],24)):
        a=np.frombuffer(base64.b64decode(pg.evaluate(JS,[place,fx,sec])),np.int16)/32768; w=wave.open(f'build/{place}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes((a*32767).astype(np.int16).tobytes()); w.close()
        sg=[np.sqrt((a[i:i+22050]**2).mean()) for i in range(0,len(a)-22050,22050)]; print(place,'peak %.2f'%np.abs(a).max(),'rms %.3f'%np.sqrt((a**2).mean()),'half seconds',' '.join('%.3f'%x for x in sg[:32]))
session(go)
