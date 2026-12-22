from play import *
def go(pg):
    pg.click('#start'); pg.wait_for_function('game.room==="hall"&&!document.querySelector("#say").hidden',timeout=30000)
    for i in range(14):
        if pg.evaluate('document.querySelector("#say").hidden'): break
        pg.tap('#act') if pg.is_enabled('#act') else None; pg.wait_for_timeout(350)
    print('intro done, busy=',pg.evaluate('game.busy'))
    bb=pg.locator('#stick').bounding_box(); cx,cy=bb['x']+66,bb['y']+66; pg.mouse.move(cx,cy); pg.mouse.down(); pg.mouse.move(cx,cy-50); pg.wait_for_timeout(5000); pg.mouse.up(); print('walked to',pg.evaluate('[game.st.x,game.st.y,game.st.z]'))
    pg.click('#menuB'); pg.wait_for_timeout(500); pg.screenshot(path='build/m1.jpg',type='jpeg'); pg.click('[data-v="1"]'); pg.click('#retro'); pg.click('#shut'); pg.wait_for_timeout(1500); pg.screenshot(path='build/m2.jpg',type='jpeg')
    print('overflow',pg.evaluate('document.documentElement.scrollWidth-innerWidth')); pos=pg.evaluate('[game.st.x,game.st.y]')
    pg.evaluate("game.S.f.met=1"); pg.reload(); pg.wait_for_function('window.game',timeout=60000); print('continue shown',pg.is_visible('#cont'),pg.evaluate("localStorage.getItem('slacktide.v1')")); pg.wait_for_timeout(300); pg.screenshot(path='build/m3.jpg',type='jpeg'); pg.click('#cont'); pg.wait_for_timeout(3000); print('resumed',pos,pg.evaluate('[game.room,game.st.x,game.st.y,game.S.f.met]'))
    pg.evaluate("(()=>{game.st.x=0;game.st.y=-2.9})()"); pg.keyboard.down('ArrowDown'); pg.wait_for_timeout(4000); pg.keyboard.up('ArrowDown'); pg.wait_for_timeout(2500); print('door',pg.evaluate('[game.room,game.busy]'))
    pg.screenshot(path='build/m4.jpg',type='jpeg')
session(go,w=360,h=640,dpr=1)
import cv2,numpy as np
cv2.imwrite('build/sheet.jpg',np.hstack([cv2.imread(f'build/m{i}.jpg') for i in (1,2,3,4)]))
