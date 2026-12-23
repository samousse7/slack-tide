from helpers import *
import sys
def begin_day(pg): pg.evaluate("game.stop();document.querySelector('#dayB').click()"); pg.evaluate("(async()=>{for(let i=0;i<900&&(game.room!=='basin'||game.busy);i++){game.step(1/60);await new Promise(r=>setTimeout(r,20))}})()")
def setday(pg,f,x,y,yaw=0): pg.evaluate("([f,x,y,yaw])=>{Object.assign(game.S.f,f);game.day.set(game.S.f,1);game.g.refresh();at(x,y,yaw)}",[f,x,y,yaw]); run(pg,"await T(5)")
if __name__=='__main__':
    def go(pg):
        begin_day(pg); shot(pg,'a1')
        setday(pg,dict(met=1,lines=['L']),-3.4,1.2,2.6); shot(pg,'a2'); setday(pg,dict(lines=['L','H']),4.6,4.2,.6); shot(pg,'a3'); setday(pg,dict(lines=['L','H','H'],lampLit=1),-.8,4.3,.6); shot(pg,'a4')
    session(go); strip(['a1','a2','a3','a4'])
    def wide(pg): begin_day(pg); setday(pg,dict(met=1,lines=['H']),1.4,4.4,.3); shot(pg,'w1'); setday(pg,dict(lines=['L']),1.4,.4,.3); shot(pg,'w2')
    session(wide,w=1280,h=640,dpr=1); strip(['w1'],'sheet2')
