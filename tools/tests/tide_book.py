# Plays the tide book. python3 tests/tide_book.py [best|worst|low]
from day_look import *
import sys
DESK="at(-1.55,4.5,3)"
WRITE=lambda v:f"{DESK};await T(.3);game.use();await T(.3);for(let i=0;i<8&&document.querySelector('#sheet').hidden;i++){{const o=[...document.querySelectorAll('#opts2 button')];o.length?o[0].click():game.use();await T(.2)}}const b=[...document.querySelectorAll('.pick button')].find(b=>b.textContent.startsWith('{v}'));if(!b){{log.push('NO BUTTON');return}}b.click();for(let i=0;i<500;i++){{await T(.2);const o=[...document.querySelectorAll('#opts2 button')];if(o.length){{o[0].click();continue}}if(!document.querySelector('#say').hidden){{game.use();await T(.05);const s=(document.querySelector('#who').hidden?'':document.querySelector('#who').textContent+': ')+document.querySelector('#line').textContent;if(s!==log.at(-1))log.push(s);game.use()}}if(!game.busy)break}}log.push('tide '+game.day.S.z.toFixed(2)+' busy '+game.busy)"
def talk(pg,x,y,c='[]',t='',z=None): run(pg,f"at({x},{y},1);await talk({c})",t)
ASK=dict(keeper=(9.2,5.0),fenn=(2.1,5.9),odile=(5.6,6.0),wenna=(-4.6,4.9))
def intro(pg,yes): 
    run(pg,"at(-.9,5.1,1);await talk()",'grey')
    for n,(x,y) in ASK.items(): talk(pg,x,y,"[%s]"%("0" if n in yes else "2" if n!='x' else 0),n)
def finish(pg,n): 
    run(pg,DESK+";await T(.3);game.use();await T(.4);document.querySelector('#closeB').click();for(let i=0;i<400;i++){await T(.2);if(!document.querySelector('#end').hidden)break;const o=[...document.querySelectorAll('#opts2 button')];if(o.length){o[0].click();continue}if(!document.querySelector('#say').hidden){game.use();await T(.05);const s=document.querySelector('#who').textContent+': '+document.querySelector('#line').textContent;if(s!==log.at(-1))log.push(s);game.use()}}log.push('END: '+document.querySelector('#endT').textContent+' | '+document.querySelector('#endP').textContent)",'epilogue'); pg.wait_for_timeout(200); pg.screenshot(path=f'build/{n}.jpg',type='jpeg')
def best(pg):
    begin_day(pg); intro(pg,['keeper','fenn','odile','wenna']); pg.evaluate("document.querySelector('#bagB').click()"); pg.wait_for_timeout(200); pg.screenshot(path='build/t1.jpg',type='jpeg'); pg.evaluate("document.querySelector('#shut').click()")
    run(pg,"at(-9.6,3.6,0);await walk('ArrowDown',1);log.push(document.querySelector('#line').textContent);game.use();await T(.1);game.use();await T(.3)",'steps under water')
    run(pg,WRITE('Low'),'write morning low'); run(pg,"at(-9.7,3.9,0);await walk('ArrowDown',.55);await walk('ArrowRight',1.7);log.push('foot of the steps '+[game.st.x,game.st.y,game.st.z].map(v=>v.toFixed(2)))",'walk down'); shot(pg,'t2')
    run(pg,"at(9.2,1.0,3);await talk()",'keeper at the wall'); shot(pg,'t3'); run(pg,"at(-3.2,1.3,3);await talk()",'dig left'); run(pg,"at(.3,1.3,3);await talk()",'dig again'); talk(pg,-4.6,4.9,'[]','give box')
    run(pg,WRITE('High'),'write noon high'); shot(pg,'t4'); talk(pg,5.6,6.0,'[]','odile'); talk(pg,2.1,5.9,'[]','fenn'); run(pg,"at(.3,4.5,3);await talk()",'lamp')
    pg.reload(); pg.wait_for_function('window.game',timeout=60000); pg.evaluate(HELP); pg.evaluate("game.stop();document.querySelector('#dayB').click()"); pg.evaluate("(async()=>{for(let i=0;i<900&&(game.room!=='basin'||game.busy);i++){game.step(1/60);await new Promise(r=>setTimeout(r,20))}})()"); print('after reload',pg.evaluate("JSON.stringify([game.S.f,game.S.items,game.day.S.z])"))
    run(pg,WRITE('High'),'write evening high'); shot(pg,'t5'); finish(pg,'t6')
    pg.evaluate("document.querySelector('#keep').click()"); run(pg,"await T(3)"); print('again',pg.evaluate("JSON.stringify(game.S.f)+game.busy")); shot(pg,'t7')
def worst(pg): begin_day(pg); intro(pg,['keeper','fenn','odile','wenna']); run(pg,WRITE('High'),'M high'); shot(pg,'u1'); run(pg,WRITE('Low'),'N low'); talk(pg,-4.4,1.0,'[]','wenna below'); shot(pg,'u2'); run(pg,WRITE('Low'),'E low'); finish(pg,'u3')
def low(pg): begin_day(pg); intro(pg,[]); run(pg,WRITE('Low'),'M'); run(pg,WRITE('Low'),'N'); run(pg,WRITE('High'),'E high no lamp'); talk(pg,2.1,5.9,'[]','fenn'); finish(pg,'u4')
if __name__=='__main__':
    for k in sys.argv[1:] or ['best','worst','low']: print('=====',k); session(globals()[k])
