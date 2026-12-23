# A player who only follows the marker and reads the goal. python3 tests/follow.py
from helpers import *
from day_look import begin_day
BOT='''(async(day)=>{ const G=game,GU=G.GUIDE,seen=[]; const P=await import('./js/puzzles.js'); let last='', same=0; const q=s=>document.querySelector(s);
 const click=async()=>{ for(let i=0;i<400;i++){ await T(.12); if(!q('#end').hidden){ log.push('*** '+q('#endT').textContent); if(day) return 'end'; q('#keep').click(); await T(.3); continue }
   if(!q('#sheet').hidden){ const b=[...document.querySelectorAll('.buy')].find(b=>!b.disabled); if(b){ log.push('buys: '+b.closest('li').querySelector('b').textContent); b.click(); continue } const w=[...document.querySelectorAll('.pick button')]; if(w.length){ const n=(G.S.f.lines||[]).length; w[[1,0,0][n]].click(); continue } const c=q('#closeB'); if(!q('#book').hidden&&!c.hidden){ c.click(); continue } q('#shut').click(); continue }
   const o=[...document.querySelectorAll('#opts2 button')]; if(o.length){ const t=o.map(b=>b.textContent); let k=t.findIndex(x=>/Write in the low|Put the gear back|Sign the wall|Close the book|I'll write it/.test(x)); if(k<0) k=t.findIndex(x=>/go out again|Whose names/.test(x)); if(k<0&&G.room==='market'&&/what you sell/.test(t[0])) k=bought?2:(bought=1,0); if(k<0&&/^Pour/.test(t[0])){ const [a,b]=P.nextPour(G.S.f.tank||P.TANK0)[0]; k=t.findIndex(x=>x.includes('the '+P.TNAME[b]+' tank')) } o[Math.max(0,k)].click(); continue }
   if(!q('#say').hidden){ G.use(); continue } if(!G.busy) return } return 'stuck' };
 let bought=0; for(let n=0;n<140;n++){ await click(); if(G.S.f.done3) return log.push('FINISHED in '+n+' steps'); const [text]=GU.goal(G.g), t=GU.targets(G.g,G.room), key=G.room+text; bought=0;
   if(text!==last){ log.push(G.room+' | '+text+' -> '+JSON.stringify(t)); last=text; same=0 } else if(++same>30){ log.push('STUCK'); return }
   let p=t[0]; 
   if(/winches/.test(text)){ if(!G.g.has('crank')&&!G.S.f.crankIn) p=[-11.2,3.2]; else { const k=P.turnsLeft(G.S.f.pon||P.PON0).findIndex(v=>v); p=t[k] } } if(/mirrors/.test(text)){ const m=G.S.f.mir||P.MIR0, w=[2,3,2,2]; p=t[m.findIndex((v,i)=>v!==w[i])] } if(/Pour water/.test(text)) p=t[P.nextPour(G.S.f.tank||P.TANK0)[0][0]];
   if(!t.length){ if(/only thing that still moves/.test(text)) p=[.38,4.0]; else { log.push('NO MARKER'); return } }
   if(typeof p==='string'){ const h=G.people[p]; if(!h||h.x==null){ log.push('PERSON NOT HERE '+p); return } p=[h.x+Math.sin(h.yaw)*.75,h.y-Math.cos(h.yaw)*.75,h.z] }
   const r0=G.room; Object.assign(G.st,{x:p[0],y:p[1],v:0,pan:null,z:p[2]??G.heightAt(p[0],p[1],0)??0}); await T(.35); if(G.room!==r0||G.busy){ for(let i=0;i<200&&G.busy&&q('#say').hidden;i++) await T(.1); continue } if(!G.near||(/Collect coins/.test(text)&&typeof t[0]!=='string')){ if(/Collect coins/.test(text)) continue; log.push('NOTHING NEAR at '+p); return } if(day&&G.near.label&&typeof G.near.label==='function'&&/desk/.test(text)===false&&0) return; G.use(); if(await click()==='end') return log.push('DAY DONE') } })'''
def story(pg):
    pg.evaluate("game.stop();document.querySelector('#start').click()"); pg.evaluate(START); pg.evaluate('log.length=0'); pg.evaluate(BOT+'(false)'); print('\n'.join(pg.evaluate('log')))
def day(pg):
    begin_day(pg); pg.evaluate('log.length=0'); pg.evaluate(BOT+'(true)'); print('\n'.join(pg.evaluate('log')))
if __name__=='__main__': session(story); print('=== day'); session(day)
