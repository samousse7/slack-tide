from helpers import *
from day_look import begin_day
def a(pg):
    pg.evaluate("window.keepCards=1;game.stop();document.querySelector('#start').click()"); pg.wait_for_timeout(700)
    for n in range(4): pg.screenshot(path=f'build/g{n}.jpg',type='jpeg'); pg.evaluate("document.querySelector('#openN').click()"); pg.wait_for_timeout(250)
    pg.evaluate(START); run(pg,"await T(1)"); shot(pg,'g4'); run(pg,"game.S.f.met=1;at(-1,6,0);await T(.6)"); shot(pg,'g5')
def b(pg): begin(pg); run(pg,"at(-9,3,1);await T(1)"); shot(pg,'g6')
def c(pg): begin_day(pg); run(pg,"game.S.f.met=1;await T(1)"); shot(pg,'g7')
session(a); session(b,state=st8(room='harbour',x=-9,y=3,yaw=1,f=dict(done2=0,done=0,bram=1,wenna=0,c2=0,met=1,journal=0,unlocked=0),items=['table'])); session(c)
strip(['g0','g1','g2','g3'],'sheet'); strip(['g4','g5','g6','g7'],'sheet2')
session(lambda pg:(begin_day(pg),run(pg,"await T(1)"),shot(pg,'g8'),pg.evaluate("window.keepCards=1;document.querySelector('#menuB').click();document.querySelector('#about').click()"),pg.wait_for_timeout(400),pg.screenshot(path='build/g9.jpg',type='jpeg')),w=1100,h=560,dpr=1); strip(['g8','g9'],'sheet3')
