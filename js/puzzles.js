// The three puzzles of chapter three: the rules (plain functions, easy to test) and the live objects that show them.

/* ---------- 1. pontoons: 0 = under water, 1 = level with the stage, 2 = too high ---------- */
export const NAMES=['coral','yellow','teal','cream'], WINCH=[[0,1],[1,2],[2,3]], PON0=[2,1,1,2];
export const pull=(p,i)=>p.map((v,k)=>WINCH[i].includes(k)?(v+1)%3:v);
export const level_=p=>p.every(v=>v===1);
// turns still needed on each winch. Only the end winches touch the end pontoons, so there is exactly one answer
export const turnsLeft=p=>{const n=v=>((1-v)%3+3)%3, a=n(p[0]), c=n(p[3]), b=n(p[1]+a); return [a,b,c]};

/* ---------- 2. mirrors: four of them, four positions each ---------- */
export const LAMP=[3.35,1.5,11.55], MIR=[[-3.35,1.25,8.35],[3.35,1.25,4.95],[-3.35,.75,1.55],[3.35,.75,1.55]], GLASS=[0,.75,1.55], HATCH=[0,.92,.10], MIR0=[0,0,0,0];
export const AIM=[
  [{p:[-1.4,3.66,10.0]},{p:[1.6,3.66,6.6]},{m:1},{p:[.6,2.2,13.5]}],
  [{p:[-1.5,3.66,3.4]},{hatch:1},{p:[-3.95,1.6,5.6]},{m:2}],
  [{p:[3.95,2.6,3.0]},{hatch:1},{m:3},{m:1}],
  [{p:[-.6,2.9,.02]},{m:2},{hatch:1},{m:1}]];
export const trace=s=>{ const segs=[], seen=new Set(); let from=LAMP, cur=0, blue=false, end='wall'; const add=(a,b)=>segs.push({a,b,blue});
  for(;;){ add(from,MIR[cur]); if(seen.has(cur)) break; seen.add(cur); from=MIR[cur]; const o=AIM[cur][s[cur]];
    if(o.hatch){ add(from,HATCH); end=blue?'blue':'white'; break }
    if(o.p){ add(from,o.p); break }
    if(cur+o.m===5&&!blue){ add(from,GLASS); from=GLASS; blue=true }       // the two ground mirrors shine through the blue glass
    cur=o.m }
  return {segs,end} };

/* ---------- 3. tanks of 8, 5 and 3: leave four in each of the first two ---------- */
export const CAP=[8,5,3], TANK0=[8,0,0], TNAME=['big','middle','small'];
export const pour=(t,a,b)=>{const n=Math.min(t[a],CAP[b]-t[b]), q=[...t]; q[a]-=n; q[b]+=n; return q};
export const even=t=>t[0]===4&&t[1]===4;
export const nextPour=t=>{ const key=String, from={[key(t)]:null}, list=[t]; // shortest way from here
  for(const s of list){ if(even(s)){ let k=key(s), way=[]; while(from[k]){way.unshift(from[k].mv); k=from[k].k} return way }
    for(let a=0;a<3;a++) for(let b=0;b<3;b++) if(a!==b&&s[a]&&s[b]<CAP[b]){ const q=pour(s,a,b), k=key(q); if(!(k in from)){from[k]={k:key(s),mv:[a,b]}; list.push(q)} } }
  return null };

/* ---------- what the player sees ---------- */
export const makePuzzles=(THREE,{mat,scene,glowTex,props})=>{
  const PI=Math.PI, V=(...a)=>new THREE.Vector3(...a), lerp=(a,b,t)=>a+(b-a)*t, room=n=>{const g=new THREE.Group(); g.rotation.x=-PI/2; g.visible=false; scene.add(g); props[n]=g; return g};   // Blender axes inside: x right, y in, z up
  const add=(g,ge,m,x=0,y=0,z=0,r)=>{const o=new THREE.Mesh(ge,m); o.position.set(x,y,z); if(r) o.rotation.set(...r); g.add(o); return o}, box=(x,y,z)=>new THREE.BoxGeometry(x,y,z), cyl=(a,b,h,n=20,o)=>new THREE.CylinderGeometry(a,b,h,n,1,!!o), tor=(R,r)=>new THREE.TorusGeometry(R,r,8,36);
  const wood=mat('#94673f'), wood2=mat('#7b5434'), dark=mat('#3b3f43',{shine:.4}), brass=mat('#c9963a',{metal:1}), COL=['#d9583e','#dd9f2e','#2b8a8a','#efe6d3'].map(c=>mat(c));
  // --- slipway
  const S1=room('slip'), PX=[-2.12,-.42,1.28,2.98], H=[-.66,0,.52], pon=PX.map((x,i)=>{ const g=new THREE.Group(); g.position.set(x,2.6,H[PON0[i]]); S1.add(g);
    for(let k=0;k<6;k++) add(g,box(1.60,.305,.09),k%2?wood:wood2,0,-.80+k*.32,-.045); for(const q of [-.62,.62]) add(g,box(.12,1.96,.12),wood2,q,0,-.15); add(g,box(1.62,.035,.13),COL[i],0,-.985,-.05); add(g,box(1.62,.035,.13),COL[i],0,.985,-.05);
    for(const q of [-.45,.45]) add(g,cyl(.17,.17,1.7,16),dark,q,0,-.33); add(g,tor(.15,.02),dark,0,1.09,-.03); return g });
  const wheels=[-9.4,-7.1,-4.8].map(x=>{ const g=new THREE.Group(); g.position.set(x-.52,4.2,.95); S1.add(g); add(g,tor(.31,.026),brass,0,0,0,[0,PI/2,0]); for(let k=0;k<3;k++) add(g,cyl(.014,.014,.62,8),brass,0,0,0,[k*PI/3,0,0]); add(g,cyl(.022,.022,.14,10),wood,-.08,.27,.12,[0,0,PI/2]); return {g,t:0} });
  const blob=add(S1,new THREE.CircleGeometry(.36,24),new THREE.MeshBasicMaterial({color:0,transparent:true,opacity:.34,depthWrite:false}));
  // --- lighthouse
  const S2=room('tower'), up=V(0,0,1), glass=mat('#dfeef2',{metal:1}), mirrors=MIR.map(m=>{ const g=new THREE.Group(); g.position.set(...m); S2.add(g); add(g,cyl(.43,.43,.02,40),glass,0,0,.014,[PI/2,0,0]); add(g,cyl(.45,.42,.03,40),brass,0,0,-.012,[PI/2,0,0]); add(g,tor(.44,.022),brass); return {g,q:null} });
  const blueG=add(S2,cyl(.39,.39,.03,40),new THREE.MeshBasicMaterial({color:new THREE.Color('#3f7fe0').convertLinearToSRGB(),transparent:true,opacity:.62,depthWrite:false}),...GLASS,[0,0,PI/2]); blueG.renderOrder=3;
  const beamM=()=>new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{c:{value:new THREE.Color()},k:{value:1}},vertexShader:`varying vec3 n,v; void main(){vec4 q=modelViewMatrix*vec4(position,1.); n=normalize(normalMatrix*normal); v=normalize(-q.xyz); gl_Position=projectionMatrix*q;}`,
    fragmentShader:`varying vec3 n,v; uniform vec3 c; uniform float k; void main(){ float f=max(dot(normalize(n),normalize(v)),0.); gl_FragColor=vec4((c*pow(f,3.)*.42+mix(vec3(.9),vec3(.15,.55,1.05),step(1.2,c.b))*pow(f,18.))*k,1.); }`});   // bright in the middle, fading to nothing at the edge
  const beams=Array.from({length:7},()=>{ const m=new THREE.Mesh(cyl(.17,.17,1,28,true),beamM()); m.renderOrder=4; S2.add(m); return m });
  const spr=(g,s)=>{const o=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,blending:THREE.AdditiveBlending,transparent:true,depthWrite:false})); o.scale.setScalar(s); o.renderOrder=6; g.add(o); return o}, lampS=spr(S2,3.4), endS=spr(S2,1.3); lampS.position.set(3.2,1.1,11.55);
  const lid=new THREE.Group(); lid.position.set(0,1.52,.085); S2.add(lid); add(lid,cyl(.60,.60,.05,48),dark,0,-.60,0,[PI/2,0,0]); add(lid,tor(.55,.03),brass,0,-.60,.03); add(lid,tor(.20,.025),brass,0,-.60,.035); for(let k=0;k<6;k++) add(lid,box(.30,.035,.02),brass,.38*Math.cos(k*PI/3),-.60+.38*Math.sin(k*PI/3),.032,[0,0,k*PI/3]);
  const well=new THREE.Group(); S2.add(well); { const flat=c=>new THREE.MeshBasicMaterial({color:new THREE.Color(c).convertLinearToSRGB()}); add(well,new THREE.CircleGeometry(.62,40),flat('#0a1517'),0,.92,.045); for(const q of [-.2,.2]) add(well,box(.045,.30,.02),flat('#6d5a3a'),q,1.36,.055); for(let k=0;k<3;k++) add(well,box(.40,.030,.02),flat(['#75613e','#4e432f','#2a2820'][k]),0,1.42-k*.13,.058); }
  const eye=add(lid,new THREE.SphereGeometry(.17,24,12),mat('#6f8fb8',{glow:.4,shine:.8}),0,-.60,.02); eye.scale.z=.45; const eyeC={dim:new THREE.Color('#43566e').convertLinearToSRGB(),warm:new THREE.Color('#e8d9a8').convertLinearToSRGB(),blue:new THREE.Color('#5aa2ff').convertLinearToSRGB()};
  // --- tide works
  const S3=room('works'), TX=[-2.05,0,2.0], TY=2.55, U=.36, shell=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:`varying vec3 n,v; void main(){vec4 q=modelViewMatrix*vec4(position,1.); n=normalize(normalMatrix*normal); v=normalize(-q.xyz); gl_Position=projectionMatrix*q;}`,fragmentShader:`varying vec3 n,v; void main(){float f=1.-abs(dot(normalize(n),normalize(v))); gl_FragColor=vec4(vec3(.55,.80,.78)*(.05+.55*pow(f,2.5)),1.);}`});
  const waterM=new THREE.ShaderMaterial({transparent:true,uniforms:{t:{value:0}},vertexShader:`varying vec3 n,v,p; void main(){p=position; vec4 q=modelViewMatrix*vec4(position,1.); n=normalize(normalMatrix*normal); v=normalize(-q.xyz); gl_Position=projectionMatrix*q;}`,fragmentShader:`varying vec3 n,v,p; uniform float t; void main(){ float f=1.-abs(dot(normalize(n),normalize(v))), top=step(.499,p.y); float w=.5+.5*sin(p.x*16.+t*1.4+sin(p.z*13.-t)); vec3 c=mix(vec3(.03,.30,.34),vec3(.12,.54,.53),p.y+.5)+.08*w*top+.16*pow(f,3.); c=mix(c,vec3(.52,.82,.76),top*.42); gl_FragColor=vec4(c,.86);}`});
  const tanks=TX.map((x,i)=>{ const h=CAP[i]*U+.12, w=add(S3,cyl(.515,.515,1,40),waterM,x,TY,.62,[PI/2,0,0]); w.renderOrder=2; const s=add(S3,cyl(.55,.55,h,40,true),shell,x,TY,.62+h/2,[PI/2,0,0]); s.renderOrder=3;
    const k=new THREE.Group(); k.position.set(x,TY-1.18,.90); k.rotation.x=.42; S3.add(k); add(k,tor(.23,.024),brass); for(let j=0;j<3;j++) add(k,cyl(.013,.013,.46,8),brass,0,0,0,[0,0,j*PI/3]); add(k,new THREE.SphereGeometry(.045,14,10),brass); return {w,k,v:TANK0[i],t:0} });
  const stream=add(S3,cyl(.05,.07,1,12),waterM,0,TY,2,[PI/2,0,0]); stream.visible=false; let flow=0, flowTo=0, open=0;
  return {
    turnWinch:i=>wheels[i].t+=PI*2, turnWheel:(i,to)=>{tanks[i].t+=PI*2.5; tanks[to].t-=PI*1.5; flow=1.5; flowTo=to},
    step(dt,clock,name,f,st){
      if(name==='slip'){ const p=f.pon||PON0, done=f.p1; pon.forEach((g,i)=>{ const z=H[p[i]]+(done?0:.016*Math.sin(clock*1.3+i*1.7)); g.position.z=lerp(g.position.z,z,1-Math.exp(-dt*4.5)); g.rotation.x=done?0:.010*Math.sin(clock*1.1+i) }); wheels.forEach((w,i)=>{ const d=w.t*(1-Math.exp(-dt*4)); w.t-=d; w.g.rotation.x+=d; w.g.visible=i<2||!!f.crankIn });
        const on=st.x>-2.95&&st.x<3.85; blob.visible=on; blob.position.set(st.x,st.y,.012) }
      if(name==='tower'){ const m=f.mir||MIR0, {segs,end}=trace(m), on=!!f.lampOn; mirrors.forEach((o,i)=>{ const P=V(...MIR[i]), src=V(...(i?MIR[i===2?1:i===3?2:0]:LAMP)).sub(P).normalize(), a=AIM[i][m[i]], to=V(...(a.m!=null?MIR[a.m]:a.hatch?HATCH:a.p)).sub(P).normalize(), n=src.add(to); if(n.lengthSq()<1e-3) n.set(i%2?-1:1,-.3,0); const q=new THREE.Quaternion().setFromUnitVectors(up,n.normalize()); o.g.quaternion.slerp(q,o.q?1-Math.exp(-dt*7):1); o.q=1 });
        beams.forEach((b,i)=>{ const s=segs[i]; b.visible=on&&!!s; if(!s) return; const A=V(...s.a), B=V(...s.b), d=B.clone().sub(A), l=d.length(); b.position.copy(A).addScaledVector(d,.5); b.quaternion.setFromUnitVectors(V(0,1,0),d.normalize()); b.scale.y=l; const k=.93+.07*Math.sin(clock*5+i); b.material.uniforms.c.value.set(...(s.blue?[.10,.42,1.6]:[1.15,.86,.48])); b.material.uniforms.k.value=k });
        const L=segs.at(-1); endS.visible=lampS.visible=on; endS.position.set(...L.b); endS.material.color.set(L.blue?0x5a9cff:0xffffff); endS.material.opacity=.8; lampS.material.opacity=.85+.05*Math.sin(clock*6);
        const uc=eye.material.uniforms, hit=on?end:''; uc.uCol.value.lerp(f.p2||hit==='blue'?eyeC.blue:hit==='white'?eyeC.warm:eyeC.dim,1-Math.exp(-dt*5)); uc.uGlow.value=lerp(uc.uGlow.value,f.p2||hit==='blue'?2.4:hit==='white'?1.4:.15,1-Math.exp(-dt*5));
        open=lerp(open,f.p2?1:0,1-Math.exp(-dt*2.4)); lid.position.x=-1.36*open; lid.rotation.z=0; well.visible=open>.02 }
      if(name==='works'){ waterM.uniforms.t.value=clock; const t=f.tank||TANK0; flow=Math.max(0,flow-dt); tanks.forEach((o,i)=>{ o.v=lerp(o.v,t[i],1-Math.exp(-dt*2.6)); const h=Math.max(.001,o.v*U); o.w.visible=o.v>.03; o.w.scale.y=h; o.w.position.z=.62+h/2; const d=o.t*(1-Math.exp(-dt*3)); o.t-=d; o.k.children.forEach((c,j)=>{ if(j&&j<4) c.rotation.z+=d }) });
        stream.visible=flow>.1; if(stream.visible){ const top=.62+CAP[flowTo]*U+.12, lo=.62+tanks[flowTo].v*U; stream.position.set(TX[flowTo],TY,(top+lo)/2); stream.scale.y=Math.max(.02,top-lo) } } }
  };
};
