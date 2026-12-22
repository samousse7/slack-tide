from helpers import *
import sys
def go(pg):
    begin(pg); run(pg,"at(-1.2,2.9,1);await talk([1])",'keeper starts chapter three'); run(pg,"await talk()")
    print('goal:',pg.evaluate("(()=>{document.querySelector('#bagB').click();const t=document.querySelector('#goal').textContent+' / hint button hidden: '+document.querySelector('#hintB').hidden;document.querySelector('#shut').click();return t})()"))
    run(pg,"at(15.6,2.3,1.5);await walk('ArrowRight',.8);await room('market')",'market'); run(pg,"at(-9.9,4.4,3);await talk();await room('wenna');await T(.3);log.push('wenna home: '+game.people.wenna.on);at(.15,.3,0);await walk('ArrowDown',.8);await room('market')",'wenna is out')
    run(pg,"at(15.4,2.75,2);await talk();await room('slip')",'boat'); run(pg,"at(-7.6,1.2,-1);await talk([1])",'wenna'); run(pg,"await talk()")
    run(pg,"at(-4.8,3.0,3);await talk()",'winch 3, no handle'); run(pg,"at(-11.2,3.0,3);await talk()",'handle')
    HINT="(()=>{document.querySelector('#bagB').click();const b=document.querySelector('#hintB');for(let i=0;i<4&&!b.hidden;i++)b.click();const t=[...document.querySelectorAll('#hintT p')].map(p=>p.textContent).join('\\n     ');document.querySelector('#shut').click();return t})()"
    print('hints:',pg.evaluate(HINT))
    W=[-9.4,-7.1,-4.8]
    for n,i in enumerate((2,0,1,0,2)): run(pg,f"at({W[i]},3.0,3);await T(.2);game.use();await T(.2);await click();await T(.4)",f'winch {i+1}'); n==2 and print('hints:',pg.evaluate(HINT))
    run(pg,"at(-3.4,2.6,1.5);await walk('ArrowRight',2.6)",'cross'); run(pg,"at(8.4,2.4,3);await talk();await room('tower')",'tower'); shot(pg,'b1')
    run(pg,"at(0,-.05,3);await talk()",'hatch'); run(pg,"at(1.8,2.2,3);await talk()",'plate'); run(pg,"at(2.7,1.2,1);await talk()",'mirror 4, no light')
    # climb the stairs for real
    run(pg,"game.S.f.mir=[0,0,0,0];at(-3.0,2.0,3);await walk('ArrowUp',.55);await walk('ArrowRight',2.6);log.push('after flight 1: '+[game.st.x,game.st.y,game.st.z].map(v=>v.toFixed(2)))",'climb'); shot(pg,'b2')
    run(pg,"at(3.0,2.15,-1.5);game.st.z=3.4;await walk('ArrowLeft',2.8);log.push('after flight 2: '+[game.st.x,game.st.y,game.st.z].map(v=>v.toFixed(2)))"); run(pg,"await walk('ArrowUp',.45);await walk('ArrowRight',2.8);log.push('after flight 3: '+[game.st.x,game.st.y,game.st.z].map(v=>v.toFixed(2)))"); run(pg,"await walk('ArrowDown',.3);await talk()",'light the lamp'); shot(pg,'b3')
    def mir(k,x,y,z,n): 
        for _ in range(n): run(pg,f"at({x},{y},1);game.st.z={z};await T(.2);game.use();await T(.3);await click();await T(.5)",f'mirror {k}')
    mir(1,-3.0,1.85,6.8,2); shot(pg,'b4'); mir(2,3.0,1.85,3.4,1); shot(pg,'b5'); print('hints:',pg.evaluate(HINT)); mir(2,3.0,1.85,3.4,2); mir(3,-2.75,1.2,0,2); mir(4,2.75,1.2,0,2); shot(pg,'b6')
    run(pg,"at(0,-.05,3);await talk();await room('works')",'down'); shot(pg,'b7'); print('hints:',pg.evaluate(HINT))
    X=[-2.05,0,2.0]; N=['big','middle','small']
    run(pg,"at(2,.75,3);await talk()",'empty tank')
    for n,(a,b) in enumerate(((0,2),(0,1),(1,2),(2,0),(1,2),(0,1),(1,2),(2,0))): 
        run(pg,f"at({X[a]},.75,3);await talk(['{N[b]} tank']);await T(.6)",f'pour {N[a]} to {N[b]}')
        if n==1: shot(pg,'b8'); run(pg,"await talk(['Put it all back'])"  if False else "at(0,.75,3);await talk(['Put it all back']);await T(1)",'reset'); run(pg,"at(-2.05,.75,3);await talk(['middle tank']);await T(.6)",'pour again')
        if pg.evaluate("game.S.f.p3"): break
    print('hints',pg.evaluate(HINT)); 
    run(pg,"await T(1)"); shot(pg,'b9'); run(pg,"at(-3.35,3.6,3);await talk()",'names'); run(pg,"at(-2.4,-.4,-1);await talk(['names','noon','Not yet'],90)",'grey'); run(pg,"await talk(['Sign'],220);await T(1)",'ending'); shot(pg,'c1')
    pg.wait_for_timeout(300); pg.screenshot(path='build/c2.jpg',type='jpeg'); pg.evaluate("document.querySelector('#keep').click()"); run(pg,"await T(1);at(-1.2,2.9,1);await talk()",'after'); shot(pg,'c3')
    run(pg,"at(15.6,2.3,1.5);await walk('ArrowRight',.8);await room('market');at(-9,2.6,1);await T(1)",'market after'); shot(pg,'c4'); run(pg,"at(15.4,2.75,2);await talk();await room('slip');await T(1)",'slip after'); shot(pg,'c5'); run(pg,"at(-9.35,-.45,0);await talk();await room('market')",'row back'); print(pg.evaluate("localStorage.getItem('slacktide.v1')"))
if __name__=='__main__': session(go,state=st8())
