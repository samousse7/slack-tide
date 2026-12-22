from play import *
def go(pg):
    pg.evaluate("game.stop();document.querySelector('#start').click()"); pg.evaluate("(async()=>{for(let i=0;i<60;i++){game.step(1/30);await new Promise(r=>setTimeout(r,20))}})()"); pg.wait_for_timeout(2500)
    def say(js): 
        pg.evaluate('(async()=>{log.length=0;'+js+'})()'); print('\n'.join(pg.evaluate('log'))); print('  ->',pg.evaluate('[game.room,game.busy,JSON.stringify(game.S)]'))
    # intro is running: click it through
    say("for(let i=0;i<12;i++){await T(.2);game.use();const l=document.querySelector('#line').textContent;if(l&&l!==log.at(-1))log.push(l)} await T(.5)")
    print('--- leave before talking'); say("at(0,-3.0,0);game.keys.add('ArrowDown');await T(1.2);game.keys.clear();log.push(document.querySelector('#line').textContent);for(let i=0;i<4;i++){game.use();await T(.2)}")
    say("at(-.6,6.4,3);await talk([0])"); say("at(1.6,6.9,3);await talk()"); say("at(2.7,.4,3);await talk()"); say("at(0,3.2,3);await talk()"); say("at(-3.2,9.2,3);await talk()")
    print('--- walk out'); say("at(0,-2.6,0);game.keys.add('ArrowDown');await T(1.4);game.keys.clear();await T(1);await new Promise(r=>setTimeout(r,800));await T(1.5)")
    say("at(6.3,2.4,3);await talk()"); say("at(13.05,4.0,3);await talk()"); say("at(-1.2,2.9,1);await talk([1])"); say("await talk()"); say("at(8.2,2.8,1);await talk([1])"); say("at(-1.2,2.9,1);await talk([1])"); say("at(6.3,2.4,3);await talk()"); say("at(6.3,2.4,3);await talk()"); say("at(-1.2,2.9,1);await talk()"); say("at(8.2,2.8,1);await talk()")
    print('--- cottage'); say("at(13.05,4.0,3);await talk();await new Promise(r=>setTimeout(r,1500));await T(2)"); shot(pg,'e1')
    say("at(-.5,3.7,3);await talk()"); say("at(.45,3.6,3);await talk([1])"); say("at(-1.6,1.4,3);await talk()"); say("at(1.25,3.5,3);await talk()"); say("at(1.4,2.5,3);await talk()"); pg.evaluate("at(.45,3.4,3.1);T(1)"); shot(pg,'e2'); say("at(.45,3.6,3);await talk([0])"); 
    pg.evaluate("document.querySelector('#bagB').click()"); pg.wait_for_timeout(300); pg.screenshot(path='build/e3.jpg',type='jpeg'); pg.evaluate("document.querySelector('#shut').click()")
    print('--- back out'); say("at(-.7,.6,0);game.keys.add('ArrowDown');await T(1.2);game.keys.clear();await new Promise(r=>setTimeout(r,800));await T(1.5)")
    say("at(-1.2,2.9,1);await talk([0])"); say("await talk([1])"); say("at(8.2,2.8,1);await talk()")
    print('--- to the hall'); say("at(-16.7,4.0,3.1);game.keys.add('ArrowUp');await T(1.0);game.keys.clear();await new Promise(r=>setTimeout(r,800));await T(1.5)")
    say("at(-.6,6.4,3);await talk(['not the keeper','high water','Not yet'])"); say("at(1.6,6.9,3);await talk([1])"); say("await talk([0],200)"); shot(pg,'e4'); pg.screenshot(path='build/e5.jpg',type='jpeg')
    pg.evaluate("document.querySelector('#keep').click()"); pg.evaluate('T(2)'); shot(pg,'e6'); say("at(1.6,6.9,3);await talk()")
    say("at(0,-2.6,0);game.keys.add('ArrowDown');await T(1.4);game.keys.clear();await new Promise(r=>setTimeout(r,800));await T(1.5)"); say("at(-1.2,2.9,1);await talk()"); say("at(8.2,2.8,1);await talk()"); shot(pg,'e7'); print(pg.evaluate("localStorage.getItem('slacktide.v1')"))
session(go)
