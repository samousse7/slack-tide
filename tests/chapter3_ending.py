from helpers import *
def go(pg):
    begin(pg); run(pg,"at(-2.4,-.4,-1);await talk(['Sign'],220);await T(1)",'ending'); shot(pg,'c1')
    pg.wait_for_timeout(300); pg.screenshot(path='build/c2.jpg',type='jpeg'); pg.evaluate("document.querySelector('#keep').click()"); run(pg,"await T(1);at(-1.2,2.9,1);await talk()",'after'); shot(pg,'c3')
    run(pg,"at(15.6,2.3,1.5);await walk('ArrowRight',.8);await room('market');at(-9,2.6,1);await T(1)",'market after'); shot(pg,'c4'); run(pg,"at(-9.9,4.4,3);await talk();await room('wenna');at(-1.4,.85,3);await talk();at(.15,.3,0);await walk('ArrowDown',.8);await room('market')",'wenna home'); run(pg,"at(15.4,2.75,2);await talk();await room('slip');await T(1)",'slip after'); shot(pg,'c5'); run(pg,"at(-9.35,-.45,0);await talk();await room('market')",'row back')
    run(pg,"at(-16.8,2.6,-1.5);await walk('ArrowLeft',.9);await room('harbour');at(-16.7,4.0,3.1);await walk('ArrowUp',1);await room('hall');await T(1)",'hall'); shot(pg,'c6')
    print('hint hidden',pg.evaluate("(()=>{document.querySelector('#bagB').click();return document.querySelector('#hintB').hidden+' '+document.querySelector('#goal').textContent})()"))
F3=dict(c3=1,rowed=1,slipSeen=1,slipW=1,crankIn=1,crank2=1,pon=[1,1,1,1],p1=1,towerSeen=1,mir=[2,3,2,2],lampOn=1,p2=1,worksSeen=1,tank=[4,4,0],p3=1,grey3=1,names=1)
session(go,state=st8(room='works',x=-2.4,y=-.4,yaw=-1,f=F3,xp=500))
strip(['c1','c2','c3','c4','c5','c6'],'sheet2')
