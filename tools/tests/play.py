# Plays the game in headless Chrome. Run tests from the tools folder: python3 tests/chapter1.py
import http.server, threading, functools, sys, json, os
os.makedirs('build',exist_ok=True)
CHROME=os.environ.get('CHROME'); THREE=os.environ.get('THREE_MODULE')      # optional: path to a browser, and to an offline copy of three.module.min.js
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
Q.extensions_map={**Q.extensions_map,'.js':'text/javascript'}
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='..')); threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{srv.server_port}/index.html'
HELP='''window.T=async(s)=>{for(let i=0;i<s*30;i++){game.step(1/30); if(i%10===0) await new Promise(r=>setTimeout(r,0))}};
window.at=(x,y,yaw)=>{Object.assign(game.st,{x,y,yaw:yaw??game.st.yaw,v:0,pan:null,z:game.heightAt(x,y)??0})};
window.log=[]; const say=()=>{const b=document.querySelector('#say'); return b.hidden?null:(document.querySelector('#who').hidden?'':document.querySelector('#who').textContent+': ')+document.querySelector('#line').textContent};
window.talk=async(choices=[],max=60)=>{ // press the action button and click through, picking the given choices
  await T(.3); if(!game.near) {log.push('NOTHING NEAR'); return} game.use(); await T(.1);
  for(let i=0;i<max;i++){ await T(.1); const o=[...document.querySelectorAll('#opts2 button')]; if(!document.querySelector('#end').hidden){log.push('END CARD');return} if(o.length){const c=choices.shift()??0; const k=typeof c==='string'?o.findIndex(b=>b.textContent.includes(c)):c; log.push('   ? '+o.map(b=>b.textContent).join(' | ')+' -> '+(o[k]?.textContent)); if(!o[k]) return; o[k].click(); await T(.1); continue}
    if(document.querySelector('#say').hidden){ await T(.4); if(!game.busy) return; if(document.querySelector('#say').hidden) continue } game.use(); await T(.05); const s=say(); if(s&&s!==log.at(-1)) log.push(s); game.use(); await T(.05) } };
setInterval(()=>{const o=document.querySelector('#open'); if(o&&!o.hidden&&!window.keepCards) document.querySelector('#openS').click()},40);
window.draw=()=>{game.st.pan=null;game.draw();game.draw()};'''
def session(fn,w=390,h=700,dpr=2,state=None,touch=True):
    with sync_playwright() as p:
        b=p.chromium.launch(**({'executable_path':CHROME} if CHROME else {}),args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        c=b.new_context(viewport=dict(width=w,height=h),device_scale_factor=dpr,has_touch=touch); pg=c.new_page()
        pg.on('console',lambda m:print('CONSOLE',m.text[:1800]) if m.type in('error','warning') and not any(k in m.text for k in('GPU stall','ERR_TUNNEL','GL Driver')) else None); pg.on('pageerror',lambda e:print('PAGEERR',e))
        if THREE: pg.route('**/npm/three@0.170.0/**',lambda r:r.fulfill(path=THREE,content_type='text/javascript',headers={'access-control-allow-origin':'*'}))
        pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
        if state: pg.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('slacktide.v1',%s)}"%json.dumps(json.dumps(state)))
        pg.goto(URL); 
        try: pg.wait_for_function('window.game',timeout=60000)
        except Exception: print('did not load:',pg.inner_text('#msg')); b.close(); return
        pg.evaluate(HELP); fn(pg); b.close()
def shot(pg,n): pg.evaluate('draw()'); pg.screenshot(path=f'build/{n}.jpg',type='jpeg',quality=88)
