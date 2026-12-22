// Every person in the game: a sculpted, skinned mesh (hero.json and people/*.json, made by sculpt.py and sculpt_people.py) with a live skeleton.
// Feet lock to the ground while they carry weight; the coat, scarf and hair are simulated.
import {COMMON,FRAG} from './shader.js';
const PI=Math.PI, lerp=(a,b,t)=>a+(b-a)*t, clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)), ss=(a,b,x)=>{const t=clamp((x-a)/(b-a)); return t*t*(3-2*t)};
const key=(k,x)=>{for(let i=1;i<k.length;i++) if(x<=k[i][0]){const a=k[i-1],b=k[i]; return lerp(a[1],b[1],ss(a[0],b[0],x))} return k.at(-1)[1]};
const wrapA=a=>((a+PI)%(2*PI)+2*PI)%(2*PI)-PI;

const LIGHT=`
in vec3 vN,vP,vR; in vec4 vC; in float vM; out vec4 o;
uniform vec3 uC,uF,uUp,uDn,uFill,uSunC; uniform float uBlink; uniform vec2 uGaze; uniform vec3 uEye,uEye2,uBrow;
float band(float x,float c,float w){float f=max(fwidth(x),w*.3); return (1.-smoothstep(w-f*.5,w+f*.5,abs(x-c)))*min(1.,w*2./f);}
void face(inout vec3 b,inout float sp){          // eyes, brows and mouth are drawn here, so they stay sharp at any size
  vec3 r=vR; if(r.z<.035||r.y<1.50) return; float s=sign(r.x), ax=abs(r.x);
  b=mix(b,vec3(.93,.50,.42),.34*exp(-(pow(ax-.043,2.)+pow(r.y-1.577,2.))/.00026));
  vec2 e=vec2(ax-.0335,r.y-1.6065); e.y-=e.x*.10; float u=e.x/.0205, top=.0165*(1.-uBlink)*sqrt(max(0.,1.-u*u*.92))-.0095*uBlink, bot=-.0125*(1.-.35*uBlink)*(1.-u*u);
  if(abs(u)<1.02){ float in_=smoothstep(-.0008,.0008,top-e.y)*smoothstep(-.0008,.0008,e.y-bot)*smoothstep(1.,.93,abs(u)); vec3 w=mix(vec3(.96,.95,.93),vec3(.66,.67,.74),smoothstep(top-.007,top,e.y));
    vec2 q=vec2(e.x*s,e.y)-vec2(uGaze.x*.0065,-.0004+uGaze.y*.005); float d=length(q*vec2(1.,.90)); w=mix(w,vec3(.10,.17,.17),smoothstep(.0112,.0100,d)); w=mix(w,mix(uEye,uEye2,smoothstep(.006,-.010,q.y)),smoothstep(.0098,.0088,d)); w=mix(w,vec3(.04,.05,.07),smoothstep(.0052,.0042,d)); w=mix(w,vec3(1.),smoothstep(.0032,.0022,length(q-vec2(.0036,.0046)))); b=mix(b,w,in_); sp=mix(sp,.7,in_); }
  float lash=smoothstep(.0030,.0014,abs(e.y-top-.0006))*smoothstep(1.16,1.0,abs(u)); b=mix(b,vec3(.13,.07,.10),lash); b=mix(b,vec3(.50,.27,.24),.55*smoothstep(.0016,.0006,abs(e.y-bot))*smoothstep(1.,.8,abs(u)));
  float by=1.6385-.0040*pow((ax-.034)/.02,2.)+(ax-.034)*.02; b=mix(b,uBrow,smoothstep(.0030,.0016,abs(r.y-by)*(1.+.5*max(0.,(ax-.036)/.018)))*smoothstep(.0235,.0205,abs(ax-.0345)));
  float my=1.5485+.0012*cos(r.x*260.); b=mix(b,vec3(.50,.22,.20),smoothstep(.0019,.0008,abs(r.y-my))*smoothstep(.0165,.0125,ax)); b=mix(b,vec3(.86,.50,.44),.45*smoothstep(.0045,.001,abs(r.y-1.5435))*smoothstep(.012,.007,ax)); }
void main(){
  vec3 n=normalize(vN), v=normalize(uC-vP), base=vC.rgb; float z=dot(vP-uC,uF), ao=vC.a, sp=.08, gl=18., rimk=1., wrap=.10; vec3 r=vR; float m=floor(vM+.5);
  bool back=!gl_FrontFacing;
#ifdef CLOTH
  if(back){n=-n;}
  if(m<2.5){ if(back){base=vec3(.42,.17,.22); ao*=.55;} else { base=mix(base,vec3(.90,.85,.74),band(r.y,.955,.026)); base=mix(base,vec3(.90,.85,.74),.9*smoothstep(.030,.018,r.x)*step(.0,r.x)); base*=1.-.10*band(fract(r.x*4.),.5,.04); } }
  else { base=mix(base,vec3(.98,.86,.72),band(r.y,.80,.022)+band(r.y,.88,.022)); base*=.97+.03*sin(r.x*30.); }
#else
  if(m<.5) face(base,sp);
#endif
  bool skn=m<.5||(m>10.5&&m<11.5);
  if(skn){ wrap=.32; sp=max(sp,.10); gl=14.; }
  else if(m>11.5){ if(m<12.5){ sp=.04; base*=.975+.025*sin(r.y*700.)*sin(r.x*700.+r.z*500.); } else if(m<13.5){ sp=.02; wrap=.2; base*=.90+.10*sin(r.y*330.); } else { sp=.42; gl=30.; } }
  else if(m<1.5){ vec3 t=normalize(vec3(0.,0.,-1.)+.25*n*vec3(1.,1.,0.)); vec3 h=normalize(v-uSun), h2=normalize(v+normalize(vec3(.15,-.7,.8))); float a=dot(t,h),b=dot(t,h2); sp=0.; base*=.97+.05*sin(r.x*190.+r.z*150.); base+=base*(1.15*pow(sqrt(max(0.,1.-b*b)),18.))*ao*smoothstep(1.60,1.72,r.y); }
  else if(m<2.5){
#ifndef CLOTH
    float edge=-(.050+.020*smoothstep(1.20,1.42,r.y)-.03*smoothstep(1.38,1.47,r.y)); if(r.z>.02&&r.y<1.46&&abs(r.x)<.12) base=mix(base,vec3(.90,.85,.74),band(r.x,edge,.0032)); base=mix(base,vec3(.90,.85,.74),step(1.43,r.y)*smoothstep(1.520,1.524,r.y+.10*max(r.z,0.))*step(abs(r.x),.12)); if(abs(r.x)<.15) base*=1.-.35*band(r.y+.10*r.x*r.x*8.,1.372,.0028);
#endif
    sp=.05; base*=.97+.03*sin(r.y*900.)*sin(r.x*900.); }
  else if(m<3.5){ float t=dot(vec3(abs(r.x),r.y,r.z)-vec3(.2384,1.1455,-.0086),vec3(.1688,-.9839,.0599)); base=mix(base,vec3(.88,.66,.30),band(t,.183,.0045)); sp=.06; }
  else if(m<4.5) sp=.03;
  else if(m<6.5){ sp=.30; gl=26.; }
  else if(m<7.5){ sp=.04; wrap=.2; }
  else if(m<8.5){ sp=.26; gl=22.; if(r.x<-.10&&r.y>1.30){ float t=dot(vec3(-r.x,r.y,r.z)-vec3(.168,1.408,-.014),vec3(.2570,-.9664,.0200)); base*=1.-.45*band(t,.0215,.0016); base*=1.-.45*band(t,.0675,.0016); base=mix(base,vec3(.86,.65,.28),smoothstep(.0052,.0040,length(vec2(t-.050,r.z+.014)))); } }
  else if(m<9.5){ sp=1.6; gl=34.; }
  else { sp=.22; gl=20.; }
  vec3 b2=base*base, day=mix(vec3(1.),DUSK*DUSK*1.9,uDusk); float vis=sunVis(vP)*(1.-uDusk)*smoothstep(.10,.55,ao), ndl=dot(n,-uSun), nl=clamp((ndl+wrap)/(1.+wrap),0.,1.);
  vec3 l=mix(uDn,uUp,n.z*.5+.5)+uUp*max(-n.x,0.)*.45+uDn*max(-n.z,0.)*.35+uFill*(max(dot(n,normalize(vec3(.1,-1.,.45))),0.)*1.15); l*=day*(.18+.82*ao)*1.12;
  vec3 warm=skn?mix(vec3(1.18,.80,.68),vec3(1.),smoothstep(0.,.5,nl)):vec3(1.); l+=uSunC*nl*vis*warm;
  for(int i=0;i<8;i++){ float w=uLamp[i].w; if(w==0.)continue; vec3 d=uLamp[i].xyz-vP; float k=w<0.?-w*uLampK*.30:w; l+=vec3(1.,.60,.26)*k*ao*(.25+max(dot(n,normalize(d)),0.))/(.4+dot(d,d)*.5); }
  float rim=pow(1.-max(dot(n,v),0.),3.5)*ao; vec3 c=b2*l+rim*rimk*(uUp*.16*day+vec3(.60,.46,.24)*vis*max(ndl+.45,0.));
  vec3 h1=normalize(v-uSun), h2=normalize(v+normalize(vec3(-.2,-.75,.65))), tint=m>8.5&&m<9.5?base:vec3(1.); c+=tint*sp*(uSunC*.55*pow(max(dot(n,h1),0.),gl)*vis+uFill*.9*day*pow(max(dot(n,h2),0.),gl*.7)*ao);
  if(uKind<.5){ float b=0.; vec3 d=(vP-uC)/z; for(int i=0;i<8;i++) b+=sunVis(uC+d*mix(8.,z,(float(i)+.5)/8.)); c+=vec3(1.,.80,.52)*b/8.*(z-8.)*.0085*(1.-uDusk); }
  c=sqrt(max(c,0.)/(1.+c*.32)); if(uMode>.5&&uMode<1.5)c=depthCol(z); o=vec4(fin(c),1.); }`;

export const loadHero=async(THREE,buf)=>{
  const dv=new DataView(buf), hl=dv.getUint32(0,true), H=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,hl))); let o=4+hl; const {n,t}=H;
  const take=(C,len)=>{const a=new C(buf,o,len); o+=len*C.BYTES_PER_ELEMENT; o+=(4-o%4)%4; return a}; const g=new THREE.BufferGeometry(), at=(k,a,s,nm)=>g.setAttribute(k,new THREE.BufferAttribute(a,s,nm));
  at('position',take(Uint16Array,n*4),4,true); at('normal',take(Int8Array,n*4),4,true); at('aC',take(Uint8Array,n*4),4,true); at('aI',take(Uint8Array,n*4),4,false); at('aW',take(Uint8Array,n*4),4,true); at('aM',take(Uint8Array,n),1,false); g.setIndex(new THREE.BufferAttribute(take(Uint16Array,t*3),1)); return {H,g} };

export const makeHero=(THREE,sh,scene,{H,g},OP={})=>{
  const CL=OP.cloth!==false, SZ=OP.size||1, HK=OP.head||1, col=c=>{const k=new THREE.Color(c).convertLinearToSRGB(); return {value:new THREE.Vector3(k.r,k.g,k.b)}};
  const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z), Q=()=>new THREE.Quaternion(), NB=H.bones.length, id=Object.fromEntries(H.bones.map((b,i)=>[b[0],i]));
  const rest=H.bones.map(b=>V(b[2],b[3],b[4])), par=H.bones.map(b=>b[1]), off=rest.map((r,i)=>par[i]<0?r.clone():r.clone().sub(rest[par[i]]));
  const bones=new Float32Array(NB*16), own={uBlink:{value:0},uGaze:{value:new THREE.Vector2()},uScl:{value:new THREE.Vector4(0,0,0,SZ)},uEye:col(OP.eye?.[0]||'#216b66'),uEye2:col(OP.eye?.[1]||'#61bd9e'),uBrow:col(OP.brow||'#402436')}, uni={...sh,...own};
  const body=new THREE.Mesh(g,new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,uniforms:{...uni,uB:{value:bones},uLo:{value:V(...H.lo)},uSz:{value:V(...H.hi).sub(V(...H.lo))}},
    vertexShader:`in vec4 aC,aI,aW; in float aM; out vec3 vN,vP,vR; out vec4 vC; out float vM; uniform mat4 uB[${NB}]; uniform vec3 uLo,uSz; uniform vec4 uScl;
    void main(){ vR=uLo+position*uSz; mat4 m=uB[int(aI.x)]*aW.x+uB[int(aI.y)]*aW.y+uB[int(aI.z)]*aW.z+uB[int(aI.w)]*aW.w; vec4 w=m*vec4(vR,1.); w.xyz=uScl.xyz+(w.xyz-uScl.xyz)*uScl.w; vec3 n=mat3(m)*normal; vP=vec3(w.x,-w.z,w.y); vN=vec3(n.x,-n.z,n.y); vC=aC; vM=aM; gl_Position=projectionMatrix*viewMatrix*w; }`,fragmentShader:FRAG+LIGHT})); body.frustumCulled=false; scene.add(body);
  const clothMat=(col,m)=>new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,side:THREE.DoubleSide,defines:{CLOTH:1},uniforms:{...uni,uCol:{value:new THREE.Color(col).convertLinearToSRGB()}},vertexShader:`out vec3 vN,vP,vR; out vec4 vC; out float vM; uniform vec3 uCol; void main(){ vP=vec3(position.x,-position.z,position.y); vN=vec3(normal.x,-normal.z,normal.y); vR=vec3(uv,0.); vC=vec4(uCol,${m===2?'mix(.62,1.,smoothstep(0.,.45,uv.y))':'mix(.7,1.,smoothstep(0.,.2,uv.y))'}); vM=${m}.; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`,fragmentShader:FRAG+LIGHT});

  /* ---------- skeleton ---------- */
  const lq=rest.map(Q), wq=rest.map(Q), wp=rest.map(()=>V()), root=V(), rq=Q(), t1=V(),t2=V(),t3=V(),t4=V(),t5=V(), q1=Q(),q2=Q(), e1=new THREE.Euler(), m1=new THREE.Matrix4(), Y=V(0,1,0);
  const rot=(n,x=0,y=0,z=0,ord='YXZ')=>lq[id[n]].setFromEuler(e1.set(x,y,z,ord));
  const fk=i=>{const p=par[i]; if(p<0){wq[i].copy(rq).multiply(lq[i]); wp[i].copy(root)} else {wq[i].copy(wq[p]).multiply(lq[i]); wp[i].copy(off[i]).applyQuaternion(wq[p]).add(wp[p])}};
  const at=(n,x,y,z,out)=>{const i=id[n]; return out.set(x,y,z).sub(rest[i]).applyQuaternion(wq[i]).add(wp[i])};      // a point given in the sculpt's own coordinates
  const Bm=(d,f,m)=>{const x=t4.crossVectors(d,f).normalize(), z=t5.crossVectors(x,d); return m.set(x.x,d.x,z.x,0,x.y,d.y,z.y,0,x.z,d.z,z.z,0,0,0,0,1)}, mA=new THREE.Matrix4(), mB=new THREE.Matrix4();
  const aim=(i,rd,rf,d,f)=>wq[i].setFromRotationMatrix(Bm(d,f,mA).multiply(Bm(rd,rf,mB).transpose()));
  const two=(a,b,c,target,pole,k,twist)=>{ // bend a two-bone limb so its end reaches the target
    const la=off[b].length(), lb=off[c].length(), H0=wp[a], d=t1.subVectors(target,H0); let L=d.length(); const mx=(la+lb)*.9995; if(L>mx){L=mx} d.normalize(); const x=(la*la-lb*lb+L*L)/(2*L), h=Math.sqrt(Math.max(0,la*la-x*x)); const pl=t2.copy(pole).addScaledVector(d,-pole.dot(d)).normalize(); const kn=t3.copy(H0).addScaledVector(d,x).addScaledVector(pl,h);
    const da=V().subVectors(kn,H0).normalize(), en=V().copy(H0).addScaledVector(d,L), db=en.clone().sub(kn).normalize(), P=pole.clone(); const ra=off[b].clone().normalize(), rb=off[c].clone().normalize(), f=k; const qa=wq[a].clone(), qb=wq[b].clone(); aim(a,ra,f,da,P); wp[b].copy(kn); aim(b,rb,f,db,P); wp[c].copy(en); if(twist<1){ wq[a].slerpQuaternions(qa,wq[a].clone(),twist); wp[b].copy(off[b]).applyQuaternion(wq[a]).add(wp[a]); wq[b].slerpQuaternions(qb,wq[b].clone(),twist); wp[c].copy(off[c]).applyQuaternion(wq[b]).add(wp[b]) } };

  /* ---------- cloth: the coat below the belt, and the two scarf tails ---------- */
  const PC=13, RW=9, CN=PC*2, P=[], O=[], RS=[], links=[]; const ix=(c,r)=>c*RW+r;
  for(let c=0;c<CN;c++){ const pan=c<PC?0:1, k=pan?(c-PC)/(PC-1):c/(PC-1); for(let r=0;r<RW;r++){ const t=r/(RW-1), a0=lerp(.05,.42,t), a=pan?lerp(PI,2*PI-a0,k):lerp(a0,PI,k), e=t**.85, pl=.012*Math.sin(a*7+.6)*t; RS.push(V(Math.sin(a)*(lerp(.147,.222,e)+pl),lerp(.984,.455,t),Math.cos(a)*(lerp(.116,.212,e)+pl)-.004)); P.push(V()); O.push(V()) } }
  const link=(a,b,s)=>links.push([a,b,RS[a].distanceTo(RS[b]),s]); for(let c=0;c<CN;c++) for(let r=0;r<RW;r++){ const i=ix(c,r); if(r<RW-1) link(i,ix(c,r+1),1); if(r<RW-2) link(i,ix(c,r+2),.35); if(c<CN-1&&c!==PC-1){ link(i,ix(c+1,r),.9); if(r<RW-1){link(i,ix(c+1,r+1),.4); link(ix(c+1,r),ix(c,r+1),.4)} if(c<CN-2&&c!==PC-2) link(i,ix(c+2,r),.25) } }
  const FC=PC*2-1, FR=RW*2-1, sg=new THREE.BufferGeometry(), sp=new Float32Array(FC*FR*2*3), su=new Float32Array(FC*FR*2*2), si=[]; for(let p=0;p<2;p++) for(let c=0;c<FC;c++) for(let r=0;r<FR;r++){ const i=(p*FC+c)*FR+r; su[i*2]=p?1-c/(FC-1)*1:c/(FC-1); su[i*2+1]=r/(FR-1); if(c<FC-1&&r<FR-1){const a=i,b=i+1,d=i+FR,e=d+1; si.push(a,b,d,b,e,d)} }
  for(let i=0;i<su.length;i+=2) su[i]=i/2<FC*FR?su[i]:1-(((i/2-FC*FR)/FR)|0)/(FC-1);
  sg.setAttribute('position',new THREE.BufferAttribute(sp,3)); sg.setAttribute('uv',new THREE.BufferAttribute(su,2)); sg.setIndex(si); const skirt=new THREE.Mesh(sg,clothMat('#2f3f78',2)); skirt.frustumCulled=false; if(CL) scene.add(skirt);
  const TN=13, tails=[[.044,1.470,-.098,.72,1],[-.020,1.466,-.104,.55,-1]].map(([x,y,z,len,s])=>{ const ge=new THREE.BufferGeometry(), W=5, uv=[], ii=[]; for(let i=0;i<TN;i++)for(let j=0;j<W;j++){uv.push(j/(W-1),i/(TN-1)); if(i<TN-1&&j<W-1){const a=i*W+j; ii.push(a,a+W,a+1,a+1,a+W,a+W+1)}} ge.setAttribute('position',new THREE.BufferAttribute(new Float32Array(TN*W*3),3)); ge.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(uv),2)); ge.setIndex(ii); const m=new THREE.Mesh(ge,clothMat('#f25a3c',7)); m.frustumCulled=false; if(CL) scene.add(m); return {x,y,z,s,W,seg:len/(TN-1),m,ge,p:Array.from({length:TN},()=>V()),o:Array.from({length:TN},()=>V())} });

  /* ---------- state ---------- */
  const foot=()=>({on:true,lock:V(),yaw:0,from:V(),fy:0,to:V(),ty:0,t:1,step:0,pos:V(),pitch:0,cur:V(),h:0});
  const F=[foot(),foot()], SG=[1,-1], ANK=.085, L0=off[id.shinL].length()+off[id.footL].length();
  const me={o:OP,size:SZ,x:0,y:0,z:0,yaw:0,v:0,look:0,on:true,ground:()=>me.z,focus:null, bones:wp, show:on=>{body.visible=skirt.visible=on; tails.forEach(t=>t.m.visible=on); if(me.prop) me.prop.visible=on; me.on=on}, reset:()=>{fresh=true}, feet:F, reach:null, prop:null, scene:{body,skirt,tails}};
  let sv=0, slope=0, fresh=true, ph=0, go=0, moving=false, T=0, lastYaw=0, yr=0, acc=0, lv=0, drop=0, last=V(), hy=0, hp=0, sprX=0, spdX=0, sprZ=0, spdZ=0, blinkT=2, gest=6, gk=0, reachK=0, rk=null, bounce=0;
  const fwd=V(), rgt=V(), loc=(x,y,z,o)=>o.set(me.x,me.z,-me.y).addScaledVector(rgt,x).addScaledVector(fwd,z).setY(me.z+y), gnd=p=>me.ground(p.x,-p.z)??me.z;
  const n1=(t,s)=>Math.sin(t*.61+s)*.6+Math.sin(t*1.13+s*2.1)*.4;

  const sole=f=>{ q1.setFromEuler(e1.set(f.pitch,f.yaw,0,'YXZ')); q2.setFromEuler(e1.set(0,f.yaw,0,'YXZ')); const pz=f.pitch>0?.098:-.045, py=f.pitch>0?-.062:-.078; t1.set(0,py,pz).applyQuaternion(q2); t2.set(0,py,pz).applyQuaternion(q1); f.cur.copy(f.pos).add(t1).sub(t2) };
  me.pose=(dt,caps)=>{
    T+=dt; if(Math.hypot(me.x-last.x,-me.y-last.z)>.6) fresh=true;
    fwd.set(Math.sin(me.yaw),0,Math.cos(me.yaw)); rgt.set(Math.cos(me.yaw),0,-Math.sin(me.yaw)); sv=fresh?me.v:lerp(sv,Math.min(4.2,Math.hypot(me.x-last.x,-me.y-last.z)/dt),1-Math.exp(-dt*22)); const v=sv;
    if(fresh){ lastYaw=me.yaw; yr=acc=drop=0; lv=v; go=v>.2?1:0; F.forEach((f,i)=>{loc(SG[i]*.085,ANK,0,f.lock); f.lock.y=gnd(f.lock)+ANK; f.on=true; f.step=0; f.yaw=me.yaw+SG[i]*.12; f.pos.copy(f.lock); f.pitch=0}); last.set(me.x,me.z,-me.y) }
    const dr=wrapA(me.yaw-lastYaw)/dt; lastYaw=me.yaw; yr=lerp(yr,clamp(dr,-9,9),1-Math.exp(-dt*9)); acc=lerp(acc,clamp((v-lv)/dt,-14,14),1-Math.exp(-dt*8)); lv=v; go=lerp(go,moving?1:0,1-Math.exp(-dt*(moving?10:7)));
    const w=ss(1.75,3.0,v), D=lerp(.58,.29,w); const rise=v>.2?clamp((me.z-last.y)/dt/v,-1,1):0; slope=fresh?0:lerp(slope,Math.abs(rise),1-Math.exp(-dt*7)); const st=ss(.12,.5,slope), L=lerp(1.22,2.36,w)*(.55+.45*clamp(v/1.35))*lerp(1,.80,st);
    /* feet */
    const was=moving; moving=v>(was?.32:.42); if(moving&&!was){ const b=F.map(f=>(f.pos.x-me.x)*fwd.x+(f.pos.z+me.y)*fwd.z), k=b[0]<=b[1]?0:1; ph=(D+.002+(k?.5:0))%1; F.forEach(f=>f.step=0) }
    if(moving) ph=(ph+v*dt/L)%1;
    F.forEach((f,i)=>{ const s=SG[i], wd=lerp(.070,.050,w), toe=s*lerp(.10,.05,w);
      if(moving){ const p=(ph+i*.5)%1; f.step=0;
        if(p<D){ if(!f.on){ f.on=true; f.lock.copy(f.to); f.yaw=f.ty } const q=p/D; f.pitch=lerp(key([[0,-.30],[.15,0],[.56,0],[1,.86]],q),key([[0,-.06],[.12,0],[.45,0],[1,.98]],q),w)*clamp(v/1.0); f.pos.copy(f.lock); f.h=0 }
        else { if(f.on){ f.on=false; f.from.copy(f.lock); f.fy=f.yaw } const t=(p-D)/(1-D), ah=L*((1-t)*(1-D)+D*lerp(.43,.40,w)); loc(s*wd,0,ah,f.to); f.to.y=gnd(f.to)+ANK; f.ty=me.yaw+toe; const e=t*t*(3-2*t); f.pos.lerpVectors(f.from,f.to,e); f.h=lerp(.055,.235,w)*Math.sin(PI*t**lerp(.85,.70,w))*clamp(v/1.0,.5,1); f.pos.y+=f.h+Math.max(0,f.to.y-f.from.y)*Math.sin(PI*t)*.5; f.yaw=f.fy+wrapA(f.ty-f.fy)*e; f.pitch=lerp(key([[0,.86],[.22,.80],[.62,.05],[1,-.30]],t),key([[0,.98],[.28,1.25],[.70,.22],[1,-.06]],t),w)*clamp(v/1.0) } }
      else { // standing: settle into a relaxed stance with small steps
        OP.sit?loc(s*.135,0,s>0?.44:.37,f.to):loc(s*.088+(s>0?.004:0),0,s>0?.035:-.030,f.to); f.to.y=gnd(f.to)+ANK; f.ty=me.yaw+s*(s>0?.10:.24); const far=Math.hypot(f.to.x-f.pos.x,f.to.z-f.pos.z), tw=Math.abs(wrapA(f.ty-f.yaw)), other=F[1-i];
        if(!f.step&&(!f.on||far>.075||tw>.45)&&!(other.step&&other.step<.75)){ f.step=.0001; f.from.copy(f.pos); f.fy=f.yaw; f.p0=f.pitch; f.on=true }
        if(f.step){ f.step=Math.min(1,f.step+dt/.27); const t=f.step, e=t*t*(3-2*t); f.pos.lerpVectors(f.from,f.to,e); f.pos.y+=.045*Math.sin(PI*t)*clamp(far*6+.4)-Math.max(0,f.from.y-f.to.y)*(1-e)*ss(0,.5,t)*.6; f.yaw=f.fy+wrapA(f.ty-f.fy)*e; f.pitch=lerp(f.p0||0,0,e)+.22*Math.sin(PI*t); if(t===1){f.step=0; f.lock.copy(f.pos)} } else { f.pitch=lerp(f.pitch,0,1-Math.exp(-dt*14)); f.lock.copy(f.pos) } }
      // roll over the toe or the heel, so the sole stays on the floor
      sole(f) });
    /* hips */
    const c1=Math.cos(2*PI*ph), idle=1-go, cw=Math.cos(4*PI*(ph-.31)), cr=-Math.cos(4*PI*(ph-.165)); bounce=lerp(bounce,0,1-Math.exp(-dt*7)); if(was&&!moving) bounce=.030;
    const sway=n1(T*.55,1)*.022*idle, lat=go*lerp(.017,.008,w)*Math.cos(2*PI*(ph-.31))+sway; let y=.93+go*(lerp(-.024,-.050,w)+lerp(.017,.034,w)*lerp(cw,cr,w))-idle*(.013+Math.abs(sway)*.18+.003*Math.sin(T*1.6))-bounce-clamp(-acc*.004,0,.03);
    const A=lerp(.10,.13,w)*go, py=-A*c1, pr=go*lerp(.050,.035,w)*Math.cos(2*PI*(ph-.25))+sway*1.6, lean=go*lerp(.035,.165,w)+clamp(acc*.013,-.11,.12), bank=clamp(-yr*v*.022,-.17,.17), pt=lean*.45+.02;
    if(OP.sit) y=.605+.003*Math.sin(T*1.6); rq.setFromEuler(e1.set(0,me.yaw,0)); lq[0].setFromEuler(e1.set(pt,py,pr+bank*.7,'YXZ')); loc(lat,y,lean*.02,root);
    fk(0); let need=0; for(const [i,n] of [[0,'thighL'],[1,'thighR']]){ const f=F[i]; if(!f.on&&moving) continue; const hj=V().copy(off[id[n]]).applyQuaternion(wq[0]).add(root); if(moving&&f.on&&(f.pos.x-hj.x)*fwd.x+(f.pos.z-hj.z)*fwd.z<-.05) for(let k=0;k<9&&f.pitch<1.12&&hj.distanceTo(f.cur)>L0*.985;k++){ f.pitch+=.09; sole(f) } t1.copy(hj); const hx=Math.hypot(t1.x-f.cur.x,t1.z-f.cur.z), top=f.cur.y+Math.sqrt(Math.max(.05,(L0*.997)**2-hx*hx)); need=Math.max(need,t1.y-top) } drop=need>drop?lerp(drop,need,1-Math.exp(-dt*40)):lerp(drop,need,1-Math.exp(-dt*14)); root.y-=Math.min(drop,.17);
    /* spine, head */
    const br=Math.sin(T*1.55), cy=A*2.0*c1, fo=me.focus; let ty=0,tp=0; if(fo&&!(v>2)){ ty=wrapA(Math.atan2(fo.x-me.x,-(fo.y-me.y))-me.yaw); const d=Math.hypot(fo.x-me.x,fo.y-me.y); tp=clamp(Math.atan2(me.z+(OP.sit?1.22:1.60)*SZ-fo.z,Math.max(.5,d)),-.5,.55)+(me.talk&&OP.cloth===false?.035*Math.sin(T*4.6)*Math.max(0,Math.sin(T*1.3)):0); if(Math.abs(ty)>1.9){ty=tp=0} ty=clamp(ty,-1.05,1.05) } else if(idle>.6){ const g=Math.sin(T*.31+1)*Math.max(0,Math.sin(T*.19)); ty=g*.75; tp=.04*n1(T,3) } ty=clamp(ty+yr*.055*go,-1.1,1.1); hy=lerp(hy,ty,1-Math.exp(-dt*7)); hp=lerp(hp,tp,1-Math.exp(-dt*6));
    rot('spine',lean*.30-.01+(OP.sit?.16:0)+(OP.stoop||0),cy*.45,-pr*.75+bank*.15); rot('chest',lean*.28+br*.014*idle-go*.01+go*w*.03*Math.cos(4*PI*(ph-.1)),cy*.55+hy*.14,-pr*.45+bank*.1); const cp=lean+pt*.2; rot('neck',-cp*.32+hp*.35+.03,-cy*.40+hy*.34,-bank*.5+pr*.1); rot('head',-cp*.40+hp*.6-.01,-(cy+py)*.45+hy*.52,-bank*.45);
    for(const n of ['spine','chest','neck','head']) fk(id[n]);
    /* arms */
    gest-=dt; if(!CL) gest=9; if(go>.3||me.talk) gest=Math.max(gest,3.5); if(gest<0) gest=9+Math.random()*7; gk=lerp(gk,gest>0&&gest<2.6&&go<.2?1:0,1-Math.exp(-dt*5));
    SG.forEach((s,i)=>{ const n=i?'R':'L', sw=-s*Math.cos(2*PI*(ph-.035)), f=lerp(sw*.27+.0,sw*.60-.16,w)*go, el=lerp(.20,lerp(.30+.17*Math.max(0,sw),1.52+.22*sw,w),go);
      rot('clav'+n,0,s*f*-.16,s*(-.02+.020*br*idle+w*go*.03)); rot('arm'+n,-f+idle*(.05+.02*br),s*lerp(.0,-.30,w)*go,-s*(.085-go*w*.10+n1(T*.8,i*2)*.012*idle),'XYZ'); rot('fore'+n,-el,s*-lerp(.20,.55,w*go),-s*.05-s*w*go*.10,'YXZ'); rot('hand'+n,-.06-.05*sw*go,0,s*.07); for(const k of ['clav','arm','fore','hand']) fk(id[k+n]) });
    const arm=(n,tg,k,pole,palm)=>{ if(k<.01) return; two(id['arm'+n],id['fore'+n],id['hand'+n],tg,pole,V(0,0,-1),k); const i=id['hand'+n]; wq[i].copy(wq[id['fore'+n]]).multiply(lq[i]) };
    if(OP.arms){ const tk=me.talk?.5+.5*Math.sin(T*2.1):0; SG.forEach((s,i)=>{ const n=i?'R':'L', tg=V(), pl=V().copy(rgt).multiplyScalar(s*.75).addScaledVector(Y,-.7).addScaledVector(fwd,-.35);
        if(OP.arms==='clasp') at('chest',s*.030,1.055+.015*tk,.185,tg); else if(OP.arms==='net'){ const q=Math.sin(T*2.2+i*2.1); at('chest',s*(.085+.03*q),1.02+.035*Math.cos(T*2.2+i),.285+.03*q,tg) } else if(OP.arms==='apron'){ if(i) at('hips',-.185,1.035,-.01,tg); else at('chest',.12+.05*tk,1.06+.16*tk,.20+.06*tk,tg) } else if(OP.arms==='pole'){ if(!i) return; loc(-.27,.93,.20,tg) } else if(OP.arms==='hips') at('hips',s*.235,1.045,.02,tg);
        arm(n,tg,1,pl) }) }
    if(gk>.01){ at('chest',-.005,1.262,.148,t1); const tg=t1.clone().addScaledVector(fwd,.012*Math.sin(T*9)*gk); arm('R',tg,ss(0,1,gk),V().copy(rgt).multiplyScalar(-.8).addScaledVector(Y,-.75).addScaledVector(fwd,-.25)) }
    const re=me.reach; if(re){ rk=re; } reachK=lerp(reachK,re?1:0,1-Math.exp(-dt*(re?6:5))); if(reachK>.01&&rk){ const c=wp[id.armR], tg=V(rk.x,rk.z,-rk.y), d=tg.clone().sub(c), l=d.length(); if(l>.47) tg.copy(c).addScaledVector(d,.47/l); arm('R',tg,ss(0,1,reachK),V().copy(rgt).multiplyScalar(-.7).addScaledVector(Y,-.8).addScaledVector(fwd,-.3)) }
    /* legs */
    SG.forEach((s,i)=>{ const n=i?'R':'L', f=F[i], a=id['thigh'+n], b=id['shin'+n], c=id['foot'+n]; lq[a].identity(); lq[b].identity(); fk(a); const py_=me.yaw+wrapA(f.yaw-me.yaw)*.6+s*.05, pole=V(Math.sin(py_),.12,Math.cos(py_)); two(a,b,c,f.cur,pole,V(0,0,1),1); if(f.on&&!f.step){ const ex=wp[c].x-f.cur.x, ez=wp[c].z-f.cur.z; if(Math.hypot(ex,ez)>.012){ f.lock.x+=ex*.7; f.lock.z+=ez*.7; f.pos.x+=ex*.7; f.pos.z+=ez*.7 } f.cur.copy(wp[c]) } wq[c].setFromEuler(e1.set(f.pitch,f.yaw,0,'YXZ')); const tb=id['toe'+n], bend=f.pitch>0?-Math.min(f.pitch,.95)*(f.on||!moving?1:.35):0; wq[tb].copy(wq[c]).multiply(q1.setFromEuler(e1.set(bend,0,0))); wp[tb].copy(off[tb]).applyQuaternion(wq[c]).add(wp[c]) });
    /* hair and bag follow with a little delay */
    t1.subVectors(root,last); const ax=(t1.dot(fwd)/dt), k=90, dm=11, dd=Math.min(dt,.033); const tgtX=clamp(-ax*.030-(y-.92)*2.2*go,-.34,.2), tgtZ=clamp(yr*.030,-.25,.25); spdX+=((tgtX-sprX)*k-spdX*dm)*dd; sprX+=spdX*dd; spdZ+=((tgtZ-sprZ)*k-spdZ*dm)*dd; sprZ+=spdZ*dd;
    rot('hairF',sprX*.45+.02*Math.sin(T*2.3),0,sprZ*.6); rot('hairB',sprX*.9+.03*Math.sin(T*1.9+1),0,sprZ); rot('bag',-sprX*.35+.05*Math.sin(4*PI*ph)*go,0,-.05*go*(1+Math.cos(4*PI*ph))*.5); fk(id.hairF); fk(id.hairB); fk(id.bag);
    if(HK!==1) for(const n of ['hairF','hairB']) wp[id[n]].copy(off[id[n]]).multiplyScalar(HK).applyQuaternion(wq[id.head]).add(wp[id.head]);
    own.uScl.value.set(me.x,me.z,-me.y,SZ);
    for(let i=0;i<NB;i++){ m1.makeRotationFromQuaternion(wq[i]); const hk=HK!==1&&(i===id.head||i===id.hairF||i===id.hairB)?HK:1; if(hk!==1) m1.scale(t3.set(hk,hk,hk)); const r=t2.copy(rest[i]).multiplyScalar(hk).applyQuaternion(wq[i]); m1.setPosition(wp[i].x-r.x,wp[i].y-r.y,wp[i].z-r.z); m1.toArray(bones,i*16) }
    /* cloth */ if(CL){
    const mvx=me.x-last.x, mvy=me.z-last.y, mvz=-me.y-last.z, steps=fresh?40:Math.max(1,Math.min(3,Math.round(dt*60))), h=1/60, knees=[0,1].map(i=>[wp[id[i?'thighR':'thighL']],wp[id[i?'shinR':'shinL']],wp[id[i?'footR':'footL']]]), hips0=wp[0], tgt=me._tg??=RS.map(()=>V());
    RS.forEach((r,i)=>at('hips',r.x,r.y,r.z,tgt[i])); if(fresh) RS.forEach((r,i)=>{P[i].copy(tgt[i]); O[i].copy(tgt[i])}); else P.forEach((p,i)=>{const k=.42; p.x+=mvx*k; p.y+=mvy*k; p.z+=mvz*k; O[i].x+=mvx*k; O[i].y+=mvy*k; O[i].z+=mvz*k});
    const cap=(p,a,b,ra,rb)=>{ const bx=b.x-a.x,by=b.y-a.y,bz=b.z-a.z, l=bx*bx+by*by+bz*bz, t=clamp(((p.x-a.x)*bx+(p.y-a.y)*by+(p.z-a.z)*bz)/l), r=ra+(rb-ra)*t; let dx=p.x-a.x-bx*t,dy=p.y-a.y-by*t,dz=p.z-a.z-bz*t; const d=Math.hypot(dx,dy,dz); if(d<r){ const ox=p.x-hips0.x,oz=p.z-hips0.z,ol=Math.hypot(ox,oz)||1; dx+=ox/ol*.03; dz+=oz/ol*.03; const e=Math.hypot(dx,dy,dz)||1; p.x+=dx/e*(r-d); p.y+=dy/e*(r-d)*.4; p.z+=dz/e*(r-d) } };
    const fl=me.z+.03; for(let q=0;q<steps;q++){ const wx=n1(T*1.7,0)*.35, wz=n1(T*1.3,4)*.35;
      for(let c=0;c<CN;c++) for(let r=0;r<RW;r++){ const i=ix(c,r), p=P[i], o=O[i], a=tgt[i]; if(r===0){o.copy(p); p.copy(a); continue} const vx=(p.x-o.x)*.955, vy=(p.y-o.y)*.955, vz=(p.z-o.z)*.955; o.copy(p); p.x+=vx+wx*h*h; p.y+=vy-8.2*h*h; p.z+=vz+wz*h*h; const k=r===1?.55:lerp(.17,.020,(r-2)/(RW-3)); p.x+=(a.x-p.x)*k; p.y+=(a.y-p.y)*k*.7; p.z+=(a.z-p.z)*k }
      for(let it=0;it<5;it++){ for(const [a,b,l,s] of links){ const pa=P[a],pb=P[b],dx=pb.x-pa.x,dy=pb.y-pa.y,dz=pb.z-pa.z,d=Math.sqrt(dx*dx+dy*dy+dz*dz)||1e-6, ka=a%RW===0?0:1, kb=b%RW===0?0:1, sm=ka+kb; if(!sm) continue; const m=(d-l)/d*s/sm; pa.x+=dx*m*ka; pa.y+=dy*m*ka; pa.z+=dz*m*ka; pb.x-=dx*m*kb; pb.y-=dy*m*kb; pb.z-=dz*m*kb }
        for(let r=1;r<4;r++){const a=P[ix(PC-1,r)],b=P[ix(PC,r)]; a.lerp(b,.5); b.copy(a)}
        for(let i=0;i<P.length;i++){ if(i%RW===0) continue; const p=P[i]; for(const [a,b,c] of knees){ cap(p,a,b,.100,.080); cap(p,b,c,.080,.074) } if(p.y<fl) p.y=fl } } }
    const cat=(a,b,c,d,k)=>(-a[k]+9*b[k]+9*c[k]-d[k])/16; for(let pn=0;pn<2;pn++){ const c0=pn*PC; const w3=(c,r,x,y,z)=>{const i=((pn*FC+c)*FR+r)*3; sp[i]=x; sp[i+1]=y; sp[i+2]=z}, rd=(c,r)=>{const i=((pn*FC+c)*FR+r)*3; return {x:sp[i],y:sp[i+1],z:sp[i+2]}};
      for(let c=0;c<PC;c++) for(let r=0;r<RW;r++){ const g=k=>P[ix(c0+c,clamp(k,0,RW-1))], b=g(r); w3(c*2,r*2,b.x,b.y,b.z); if(r<RW-1){const a=g(r-1),d=g(r+1),e=g(r+2); w3(c*2,r*2+1,cat(a,b,d,e,'x'),cat(a,b,d,e,'y'),cat(a,b,d,e,'z'))} }
      for(let c=0;c<PC-1;c++) for(let r=0;r<FR;r++){ const a=rd(Math.max(0,c-1)*2,r),b=rd(c*2,r),d=rd(c*2+2,r),e=rd(Math.min(PC-1,c+2)*2,r); w3(c*2+1,r,cat(a,b,d,e,'x'),cat(a,b,d,e,'y'),cat(a,b,d,e,'z')) } } sg.attributes.position.needsUpdate=true; sg.computeVertexNormals();
    for(const t of tails){ at('chest',t.x,t.y,t.z,t1); const anchor=t1.clone(); if(fresh) t.p.forEach((p,i)=>{p.copy(anchor).addScaledVector(fwd,-.03-.01*i); p.y-=i*t.seg; t.o[i].copy(p)}); else t.p.forEach((p,i)=>{const k=.16; p.x+=mvx*k; p.y+=mvy*k; p.z+=mvz*k; const o=t.o[i]; o.x+=mvx*k; o.y+=mvy*k; o.z+=mvz*k});
      const ca=wp[id.chest], cb=V(wp[0].x,wp[0].y-.05,wp[0].z), nk=at('chest',0,1.40,-.015,V()); for(let q=0;q<steps;q++){ for(let i=1;i<TN;i++){ const p=t.p[i],o=t.o[i],vx=(p.x-o.x)*.965,vy=(p.y-o.y)*.965,vz=(p.z-o.z)*.965; o.copy(p); const wv=Math.sin(T*(5+v*1.6)-i*.75+t.s*1.3)*(.25+v*1.05), up=v*.55*Math.sin(T*6.1-i*.6+t.s); p.x+=vx+(rgt.x*wv-fwd.x*v*.55)*h*h; p.y+=vy+(-7.6+up)*h*h; p.z+=vz+(rgt.z*wv-fwd.z*v*.55)*h*h }
        for(let k=0;k<9;k++){ t.p[0].copy(anchor); for(let i=1;i<TN;i++){ const a=t.p[i-1],b=t.p[i],d=t2.subVectors(b,a),l=d.length()||1e-5; d.multiplyScalar((l-t.seg)/l); if(i===1) b.sub(d); else {a.addScaledVector(d,.5); b.addScaledVector(d,-.5)} if(i>1){const c=t.p[i-2],e=t3.subVectors(b,c),m=e.length()||1e-5,mn=t.seg*1.72; if(m<mn){e.multiplyScalar((m-mn)/m*.5); c.add(e); b.sub(e)}} cap(b,nk,cb,.135,.165); if(i>4) for(const [a2,b2] of knees) cap(b,a2,b2,.17,.17) } } }
      const pos=t.ge.attributes.position, W=t.W; for(let i=0;i<TN;i++){ const a=t.p[Math.max(0,i-1)],b=t.p[Math.min(TN-1,i+1)],d=t2.subVectors(b,a).normalize(), tw=.35*Math.sin(T*1.7-i*.42+t.s)*(.3+go), sd=t3.copy(rgt).multiplyScalar(Math.cos(tw)).addScaledVector(fwd,Math.sin(tw)); sd.addScaledVector(d,-sd.dot(d)).normalize(); const nn=t4.crossVectors(sd,d), hw=lerp(.020,.052,ss(0,.30,i/(TN-1))), p=t.p[i]; for(let j=0;j<W;j++){ const u=j/(W-1)*2-1, bow=(1-u*u)*.012+.004*Math.sin(u*5+i*.5); pos.setXYZ(i*W+j,p.x+sd.x*u*hw+nn.x*bow,p.y+sd.y*u*hw+nn.y*bow,p.z+sd.z*u*hw+nn.z*bow) } } pos.needsUpdate=true; t.ge.computeVertexNormals() }
    } /* eyes */
    blinkT-=dt; if(blinkT<-.16) blinkT=1.6+Math.random()*3.4; own.uBlink.value=blinkT<0?Math.sin(clamp(-blinkT/.16)*PI):0; own.uGaze.value.set(clamp((ty-hy)*1.4+(idle>.5?.35*n1(T*.7,7):0),-.8,.8),clamp(-(tp-hp)*1.2,-.6,.6));
    last.set(me.x,me.z,-me.y); fresh=false;
    if(me.prop){ me.prop.position.copy(loc(-.27*SZ,0,.20*SZ,V())); me.prop.rotation.y=me.yaw }
    if(caps){ const sx=me.x,sy=me.z,sz=-me.y,set=(c,a,b,r)=>{c[0].set(sx+(a.x-sx)*SZ,-(sz+(a.z-sz)*SZ),sy+(a.y-sy)*SZ,r*SZ); c[1].set(sx+(b.x-sx)*SZ,-(sz+(b.z-sz)*SZ),sy+(b.y-sy)*SZ,r*SZ)};
      if(caps.length<6){ set(caps[0],OP.sit?wp[0].clone():at('hips',0,OP.robe?.24:.60,0,V()),at('chest',0,1.32,0,V()),OP.robe?.215:.172); set(caps[1],wp[id.head],at('head',0,1.67,-.01,V()),.110*HK); set(caps[2],wp[id.shinL],wp[id.footL].clone().lerp(wp[id.footR],.5),OP.robe?.0:.10); return } set(caps[0],wp[id.shinL].clone().lerp(wp[id.thighL],.5),wp[id.footL],.062); set(caps[1],wp[id.shinR].clone().lerp(wp[id.thighR],.5),wp[id.footR],.062); set(caps[2],at('hips',0,.64,-.01,V()),at('chest',0,1.32,0,V()),.172); set(caps[3],wp[id.head],at('head',0,1.67,-.01,V()),.108); set(caps[4],wp[id.armL],wp[id.handL],.050); set(caps[5],wp[id.armR],wp[id.handR],.050) }
  };
  return me;
};
