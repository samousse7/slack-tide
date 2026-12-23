// The engine: draws a pre-rendered picture with its depth map, puts live 3D people inside it,
// and runs doors, items, dialogue and saving. The story itself is in story.js.
import * as STORY from './story.js';
import {makeHero,loadHero} from './hero.js';
import {COMMON,FRAG} from './shader.js';
import {makePuzzles} from './puzzles.js';
import * as DAY from './day.js';
import {makeSound} from './sound.js';
import * as GUIDE from './guide.js';
DAY.install(STORY);
const $=s=>document.querySelector(s), stage=$('#stage'), lerp=(a,b,t)=>a+(b-a)*t, clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
let SAVE='slacktide.v1';
const ICON={table:'<path d="M10 12h20a6 6 0 0 1 4 2 6 6 0 0 1 4-2h16v38H38a5 5 0 0 0-4 2 5 5 0 0 0-4-2H10z" fill="#1f6270"/><path d="M14 9h16a5 5 0 0 1 4 2 5 5 0 0 1 4-2h12v36H38a5 5 0 0 0-4 2 5 5 0 0 0-4-2H14z" fill="#f1e9d8"/><path d="M34 12v34" stroke="#b9ad93" stroke-width="2"/>',
  key:'<circle cx="20" cy="32" r="10" fill="none" stroke="#c3c9c7" stroke-width="6"/><path d="M30 32h24M46 32v9M53 32v7" stroke="#c3c9c7" stroke-width="6" stroke-linecap="round"/>',
  page:'<path d="M16 8h26l8 8v32l-6-3-5 5-6-4-6 5-6-4-5 3z" fill="#f1e9d8"/><path d="M22 20h18M22 27h22M22 34h9" stroke="#6d6a62" stroke-width="2.5"/>',
  gear:'<path d="M28 7h8l1.500 6 5 2 5.500-3 5.500 5.500-3 5.500 2 5 6 1.500v8l-6 1.500-2 5 3 5.500-5.500 5.500-5.500-3-5 2-1.500 6h-8l-1.500-6-5-2-5.500 3-5.500-5.500 3-5.500-2-5-6-1.500v-8l6-1.500 2-5-3-5.500 5.500-5.500 5.500 3 5-2z" transform="translate(3.200 -1.500) scale(.9)" fill="#e0ad4c"/><circle cx="32" cy="28" r="8" fill="#134650"/>',
  oil:'<path d="M20 22h20l4 8v20a4 4 0 0 1-4 4H20a4 4 0 0 1-4-4V30z" fill="#c9724a"/><path d="M26 22v-8h8v8M44 30l10-8" stroke="#c9724a" stroke-width="5" fill="none"/><path d="M22 36h16v10H22z" fill="#f1e9d8"/>',
  loaf:'<path d="M8 36c0-12 12-18 24-18s24 6 24 18c0 6-4 10-10 10H18c-6 0-10-4-10-10z" fill="#c98a45"/><path d="M22 22l6 12M34 20l5 13M46 24l4 10" stroke="#f0cf95" stroke-width="3" stroke-linecap="round"/>',
  boots:'<path d="M14 8h16v28l8 6v8H14zM36 12h14v24l8 6v8H40v-9l-6-6V12z" fill="#39434a"/><path d="M14 8h16v6H14zM36 12h14v6H36z" fill="#c9483a"/>',
  lantern:'<path d="M22 20h20l4 28H18z" fill="#ffd08a"/><path d="M20 14h24l3 7H17zM16 47h32v6H16z" fill="#c98a3c"/><path d="M24 14c0-12 16-12 16 0" fill="none" stroke="#c98a3c" stroke-width="3"/><path d="M32 28c5 6 4 14 0 14s-5-8 0-14z" fill="#ff8a3c"/>',
  crank:'<path d="M14 44h20V20h20" fill="none" stroke="#8d979b" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><path d="M46 14h14v12H46z" fill="#94673f"/><circle cx="13" cy="44" r="8" fill="#8d979b"/><path d="M10 41h6v6h-6z" fill="#134650"/>',
  matches:'<path d="M12 20h40v26H12z" fill="#c9483a"/><path d="M12 20h40v7H12zM18 33h28v7H18z" fill="#f1e9d8"/><path d="M40 20L54 6" stroke="#c98a45" stroke-width="3.500"/><circle cx="54" cy="6" r="4" fill="#ff6a4d"/>',
  tin:'<path d="M10 24h44v24a3 3 0 0 1-3 3H13a3 3 0 0 1-3-3z" fill="#7f9a8c"/><path d="M8 16h48v10H8z" fill="#a9bfae"/><path d="M28 24h8v8h-8z" fill="#e0ad4c"/><path d="M14 38l6-4M44 46l6-5" stroke="#8a5a34" stroke-width="3"/>',
  glass:'<path d="M6 34l22-12 6 11-22 12z" fill="#7f4f2e"/><path d="M28 21l16-9 8 14-16 9z" fill="#e0ad4c"/><path d="M44 11l5-3 9 16-5 3z" fill="#f1e9d8"/>'};
const icon=k=>`<svg viewBox="0 0 64 60" aria-hidden="true">${ICON[k]}</svg>`;

export const boot=async THREE=>{
  const bar=$('#bar i'); let got=0; const progress=b=>{got+=b; bar.style.width=Math.min(100,got/2.1e6*100)+'%'};
  const read=async f=>{const r=await fetch(f); if(!r.ok) throw Error(f); const rd=r.body.getReader(), parts=[]; for(;;){const {done,value}=await rd.read(); if(done)break; parts.push(value); progress(value.length)} return new Blob(parts).text()};
  const heroData=await loadHero(THREE,Uint8Array.from(atob(JSON.parse(await read('hero.json')).mesh),c=>c.charCodeAt(0)).buffer);
  const V3=(...a)=>new THREE.Vector3(...a), V4=(...a)=>new THREE.Vector4(...a), T=(x,y,z)=>V3(x,z,-y), PI=Math.PI, NC=21;
  const renderer=new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance'}); renderer.outputColorSpace=THREE.LinearSRGBColorSpace; stage.prepend(renderer.domElement);
  renderer.domElement.setAttribute('role','img'); renderer.domElement.setAttribute('aria-label','Game picture');
  const scene=new THREE.Scene(), cam=new THREE.PerspectiveCamera(30,1.5,1,80), white=new THREE.DataTexture(new Uint8Array([255,255,255,255]),1,1); white.needsUpdate=true;
  const sh={uMode:{value:0},uRetro:{value:0},uTime:{value:0},uKind:{value:0},uDusk:{value:0},uLampK:{value:0},uMorn:{value:0},uTint:{value:V3(1,1,1)},uSun:{value:V3()},uNF:{value:V4()},uGrid:{value:V4()},uLamp:{value:Array.from({length:8},()=>V4())},tLit:{value:white},uC:{value:V3()},uF:{value:V3()},uUp:{value:V3()},uDn:{value:V3()},uFill:{value:V3()},uSunC:{value:V3()}};

  /* ---------- the background draws the picture AND fills the depth buffer from the depth map ---------- */
  const capA=Array.from({length:NC},()=>V4()), capB=Array.from({length:NC},()=>V4()), feet=Array.from({length:7},()=>V4());
  const bg=new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,depthFunc:THREE.AlwaysDepth,
    uniforms:{...sh,tPic:{value:null},tDep:{value:null},tSun:{value:null},tAlb:{value:white},tNor:{value:white},uNight:{value:0},uWin:{value:V4(0,0,1,1)},uOcc:{value:1},uR:{value:V3()},uU:{value:V3()},uA:{value:capA},uB:{value:capB},uSize:{value:new THREE.Vector2()},uFeet:{value:feet},uWet:{value:V4()},uSea:{value:V4()},uBoat:{value:[V4(),V4()]},uBoat2:{value:[V4(),V4()]}},
    vertexShader:`out vec2 vUv; void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}`,
    fragmentShader:FRAG+`
    in vec2 vUv; out vec4 o; uniform sampler2D tPic,tDep,tSun,tAlb,tNor; uniform float uNight; uniform vec4 uWin,uA[${NC}],uB[${NC}],uFeet[7],uWet,uSea,uBoat[2],uBoat2[2]; uniform float uOcc; uniform vec3 uC,uF,uR,uU; uniform vec2 uSize;
    float zAt(vec2 uv){vec4 d=texelFetch(tDep,ivec2(clamp(uv,0.,.99999)*uSize),0); float q=(floor(d.r*255.+.5)*256.+floor(d.g*255.+.5))/65535.; return 1./(q*(1./uNF.x-1./uNF.y)+1./uNF.y);}
    vec3 posAt(vec2 uv,float z){return uC+(uF+uR*(2.*uv.x-1.)+uU*(1.-2.*uv.y))*z;}
    bool wet(vec3 p){return abs(p.z-uWet.x)<.05&&p.y>uWet.y&&p.y<uWet.z;}
    // soft shadow and contact shading of a capsule (after Inigo Quilez)
    float capShadow(vec3 ro,vec3 rd,vec3 a,vec3 b,float r,float k){vec3 ba=b-a,oa=ro-a; float oad=dot(oa,rd),dba=dot(rd,ba),baba=dot(ba,ba),oaba=dot(oa,ba); vec2 th=vec2(-oad*baba+dba*oaba,oaba-oad*dba)/(baba-dba*dba); th.x=max(th.x,.0001); th.y=clamp(th.y,0.,1.); vec3 p=a+ba*th.y,q=ro+rd*th.x; float d=length(p-q)-r, s=clamp(k*d/th.x+.5,0.,1.); return s*s*(3.-2.*s);}
    float capOcc(vec3 p,vec3 a,vec3 b,float r){vec3 ba=b-a,pa=p-a; float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.); vec3 d=pa-h*ba; float l=max(length(d),r); return clamp((r*r)/(l*l)*.9*clamp(-d.z/l*.75+.35,0.,1.),0.,1.);}
    // the live sea: a flat sheet of water at height uSea.x, poured into the picture
    vec2 swell(vec2 q,float t){ return vec2(.9,1.6)*cos(dot(q,vec2(.9,1.6))+t*.9)*.020+vec2(-1.9,2.3)*cos(dot(q,vec2(-1.9,2.3))-t*1.3+sin(q.x*.7))*.012+vec2(4.1,3.2)*cos(dot(q,vec2(4.1,3.2))+t*2.1+sin(q.y*1.3))*.006+vec2(-3.3,6.7)*cos(dot(q,vec2(-3.3,6.7))-t*2.4)*.004; }
    vec2 toUv(vec3 q,out float zz){ vec3 v=q-uC; zz=dot(v,uF); return vec2(.5+.5*dot(v,uR)/dot(uR,uR)/zz,.5-.5*dot(v,uU)/dot(uU,uU)/zz); }
    float boatAt(vec2 q,int i,float grow){ vec2 d=q-uBoat[i].xy; float c=cos(uBoat[i].z),s=sin(uBoat[i].z); d=vec2(c*d.x+s*d.y,-s*d.x+c*d.y)/vec2(uBoat2[i].x,uBoat2[i].x*.42); return length(d)/grow; }
    bool sea(vec2 uv,inout vec3 c,inout vec3 p,inout float z){ vec3 dry=c*.86;
      vec3 d=uF+uR*(2.*uv.x-1.)+uU*(1.-2.*uv.y); if(d.z>=0.) return false; float t=(uSea.x-uC.z)/d.z; if(t>=z) return false;
      vec3 w=uC+d*t, dn=normalize(d); if(w.y>3.3&&w.y<60.) return false; float calm=1.-smoothstep(34.,70.,t), vd=uSea.x-p.z, len=length(d); vec2 g=swell(w.xy,uTime)*calm*(.35+.65*smoothstep(0.,.8,vd));
      vec2 q=uv+vec2(g.x,-g.y)*.17*min(vd,1.); float zq=zAt(q); vec3 pq=posAt(q,zq); if(pq.z>uSea.x-.01||zq<t){ q=uv; zq=z; pq=p; }
      vec3 cu=texture(tPic,q).rgb; cu*=cu; float dv=max(uSea.x-pq.z,0.), l=max(zq-t,0.)*len;
      float k1=sin(pq.x*3.1+uTime*1.1+2.*sin(pq.y*1.7-uTime*.6)), k2=sin(pq.y*4.3-uTime*1.4+2.*sin(pq.x*2.1+uTime*.5)); float ca=pow(1.-abs(k1+k2)*.5,5.); cu*=1.+ca*.75*exp(-dv*.55)*smoothstep(0.,.25,dv)*(1.-uDusk);
      vec3 tr=exp(-min(l,30.)*vec3(.46,.150,.135)); cu=cu*tr+vec3(.018,.150,.165)*(1.-tr);
      vec3 n=normalize(vec3(-g*.85,1.)), r=reflect(dn,n), sky=mix(vec3(.74,.72,.60),vec3(.30,.50,.60),smoothstep(0.,.55,r.z)), rc=sky; float zz; r.z=abs(r.z);
      float a=0.,b=0.; for(int i=0;i<13;i++){ b=.22*pow(1.50,float(i)); vec2 u=toUv(w+r*b,zz); if(u.x<0.||u.x>1.||u.y<0.) break; float zs=zAt(u); if(zs<zz&&zs>zz-2.6){ for(int j=0;j<4;j++){ float m=(a+b)*.5; u=toUv(w+r*m,zz); if(zAt(u)<zz) b=m; else a=m; } u=toUv(w+r*b,zz); rc=texture(tPic,u).rgb; rc*=rc; break; } a=b; }
      float fr=.03+.97*pow(1.-max(dot(n,-dn),0.),4.2); fr=min(fr*1.25,.85);
      for(int i=0;i<2;i++) if(uBoat[i].w>-50.){ float e=boatAt(w.xy+g*1.5+vec2(0.,.25),i,1.); cu*=1.-.55*smoothstep(1.18,.72,e); rc=mix(rc,vec3(.10,.09,.08),smoothstep(1.35,.95,e)*.6); }
      c=sqrt(mix(cu,rc,fr)); float ns=.5+.5*sin(w.x*5.+uTime*.8+3.*sin(w.y*3.+uTime*.5)), lap=.016+.012*sin(uTime*.6+w.x*.30)+.006*ns, wall=smoothstep(2.60,2.88,w.y), f=mix(smoothstep(.016,.0,abs(vd-lap))*(.45+.55*ns),smoothstep(.05,.0,vd)*.5,wall); c=mix(c,vec3(.93,.95,.90),f*.60*calm); c=mix(dry,c,max(smoothstep(.0,.034,vd),wall));
      float gl=sin(w.x*7.+uTime*1.1+g.x*60.)*sin(w.y*17.-uTime*1.7+g.y*50.); c+=vec3(.55,.55,.42)*smoothstep(.975,1.,gl)*.30*calm*smoothstep(.3,1.,vd)*(1.-uDusk);
      p=w; z=t; return true; }
    void main(){
      vec2 uv=uWin.xy+vec2(vUv.x,1.-vUv.y)*uWin.zw; float z=zAt(uv); vec3 p=posAt(uv,z), c=texture(tPic,uv).rgb;
      float amp=uWet.w<0.?uDusk*smoothstep(80.,28.,z):uWet.w; vec3 day=mix(vec3(1.),DUSK,uDusk);
      if(amp>.01&&wet(p)&&uMode<.5){ float a=sin(p.x*5.+uTime*1.3+sin(p.y*7.-uTime))+sin(p.y*11.-uTime*1.9+p.x*3.); vec2 q=uv+vec2(a*.0016,a*.0009)*amp*(uWet.w<0.?.55:1.);
        if(wet(posAt(q,zAt(q)))) c=texture(tPic,q).rgb;
        float g=sin(p.x*9.+a+uTime*.8)*sin(p.y*13.-uTime*1.2+a*1.4); c+=vec3(.50,.68,.58)*smoothstep(.62,1.15,g)*.55*amp; }
      bool under=false; if(uSea.y>.5&&uMode<.5){ under=sea(uv,c,p,z); if(!under){ c*=1.-.20*smoothstep(.22,.03,p.z-uSea.x)*step(p.y,3.4); for(int i=0;i<2;i++) if(uBoat[i].w>-50.&&uBoat[i].w<uSea.w&&p.z<uBoat[i].w+.6) c*=1.-.55*smoothstep(1.25,.55,boatAt(p.xy-vec2(.22,.16),i,1.)); } }
      float s1=1.,ao=1.,near=99.;
      for(int i=0;i<${NC};i++){ if(uA[i].w<=0.)continue; vec3 a=uA[i].xyz,b=uB[i].xyz; float d=distance(p,a); if(d>6.5)continue;
        s1=min(s1,mix(capShadow(p,-uSun,a,b,uA[i].w,14.),1.,smoothstep(3.,6.3,d))); ao*=1.-capOcc(p,a,b,uA[i].w)*.75; }
      for(int i=0;i<7;i++){ float w=uFeet[i].w; if(w==0.)continue; vec3 h=p-uFeet[i].xyz; ao*=1.-(w<0.?-.58*w:.62*w)*exp(-dot(h.xy,h.xy)/(w<0.?.0135:.075))*smoothstep(w<0.?.16:.45,.0,abs(h.z)); }
      float lit=texture(tSun,uv).r*(under?.35:1.), gone=max(1.-s1,uDusk); vec3 raw=c; c*=mix(vec3(1.),vec3(.86,.95,1.),lit*gone)*(1.-lit*gone*.97); c*=ao*day;
      if(uLampK>.01){ vec3 nn=normalize(texture(tNor,uv).rgb*2.-1.); vec3 alb=texture(tAlb,uv).rgb, add=vec3(0.);
        for(int i=0;i<8;i++) if(uLamp[i].w<0.){ vec3 d=uLamp[i].xyz-p; float q=dot(d,d); if(uNight>.5) add+=alb*alb*vec3(1.,.58,.24)*(-uLamp[i].w)*(.25+.75*max(dot(nn,d)/sqrt(q+1e-4),0.))*.085/(.30+q*.26); else c+=raw*vec3(1.,.60,.26)*(-uLamp[i].w)*.11/(.45+q*.42)*uLampK*ao; }
        if(uNight>.5){ c=sqrt(c*c+add*ao); c=c/(1.+max(c-.85,0.)*.5); } }
      if(uMode>.5&&uMode<1.5) c=depthCol(z); if(uMode>1.5) c=mix(c,vec3(.05,.19,.22),.55);
      o=vec4(fin(c),1.); float n=uNF.z,f=uNF.w; gl_FragDepth=uOcc>.5?clamp(.5*((f+n)/(f-n)-2.*f*n/((f-n)*z))+.5,0.,1.):1.; }`});
  const quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2),bg); quad.frustumCulled=false; quad.renderOrder=-10; scene.add(quad);

  /* ---------- one material for everything live, lit to match the picture ---------- */
  const VERT=`out vec3 vN,vP; void main(){vec4 w=modelMatrix*vec4(position,1.); vP=vec3(w.x,-w.z,w.y); vec3 n=mat3(modelMatrix)*normal; vN=vec3(n.x,-n.z,n.y); gl_Position=projectionMatrix*viewMatrix*w;}`;
  const mat=(col,opt={})=>new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,side:opt.two?THREE.DoubleSide:THREE.FrontSide,uniforms:{...sh,uCol:{value:new THREE.Color(col).convertLinearToSRGB()},uShine:{value:opt.shine||0},uMetal:{value:opt.metal?1:0},uGlow:{value:opt.glow||0}},vertexShader:VERT,
    fragmentShader:FRAG+`in vec3 vN,vP; out vec4 o; uniform vec3 uCol,uC,uF,uUp,uDn,uFill,uSunC; uniform float uShine,uMetal,uGlow;
    void main(){ vec3 n=normalize(vN); if(!gl_FrontFacing)n=-n; vec3 v=normalize(uC-vP); float z=dot(vP-uC,uF), vis=sunVis(vP)*(1.-uDusk), nl=max(dot(n,-uSun),0.); vec3 base=uCol*uCol, day=mix(vec3(1.),DUSK*DUSK*1.9,uDusk), c;
      if(uMetal>.5){ vec3 r=reflect(-v,n); vec3 env=mix(vec3(.09,.07,.05),vec3(.42,.40,.35),r.z*.5+.5)+vec3(1.3,1.35,1.25)*smoothstep(.45,.9,dot(r,vec3(0.,.98,.1)))+vec3(2.2,1.6,.9)*pow(max(dot(r,-uSun),0.),7.)*(1.-uDusk)+vec3(.5,.42,.30)*pow(max(dot(r,normalize(vec3(.5,-.8,.5))),0.),4.); c=base*env*1.9*day+uCol*uDusk*vec3(1.,.6,.25)*.5; }
      else { vec3 l=mix(uDn,uUp,n.z*.5+.5)+uDn*max(-n.z,0.)*.5+uUp*max(-n.x,0.)*.45+uFill*max(dot(n,normalize(vec3(.1,-1.,.45))),0.); l*=day; l+=uSunC*nl*vis;
        for(int i=0;i<6;i++){ float w=uLamp[i].w; if(w==0.)continue; vec3 d=uLamp[i].xyz-vP; float k=w<0.?-w*uDusk*.30:w; l+=vec3(1.,.60,.26)*k*(.25+max(dot(n,normalize(d)),0.))/(.4+dot(d,d)*.5); }
        float rim=pow(1.-max(dot(n,v),0.),3.); c=base*l+rim*(vec3(.05,.07,.08)*day+vec3(.55,.42,.22)*vis*max(dot(n,-uSun)+.4,0.)); c+=uShine*pow(max(dot(reflect(uSun,n),v),0.),18.)*vis; }
      if(uKind<.5&&uMetal<.5){ float b=0.; vec3 d=(vP-uC)/z; for(int i=0;i<8;i++) b+=sunVis(uC+d*mix(8.,z,(float(i)+.5)/8.)); c+=vec3(1.,.80,.52)*b/8.*(z-8.)*.0085*(1.-uDusk); }
      c+=base*uGlow; c=sqrt(c/(1.+c*.32)); if(uMode>.5&&uMode<1.5)c=depthCol(z); o=vec4(fin(c),1.); }`});
  const people={}, hero=makeHero(THREE,sh,scene,heroData);

  /* ---------- live things that belong to one room ---------- */
  const props={hall:new THREE.Group(),harbour:new THREE.Group(),loft:new THREE.Group()}; for(const p of Object.values(props)) scene.add(p);
  const B=new THREE.Group(); B.rotation.x=-PI/2; props.hall.add(B); const spin=new THREE.Group(); spin.position.set(0,8.75,2.95); B.add(spin);     // Blender axes inside B
  const brass=mat('#c9963a',{metal:1}), ringDefs=[[1.42,.045,[PI/2,0,0],0],[1.32,.028,[1,.5,0],.10],[1.12,.024,[.35,-.35,0],-.13],[.9,.02,[-.25,.45,0],.17],[.62,.018,[.1,-.2,0],0]];
  const rings=ringDefs.map(([R,r,e,w])=>{const o=new THREE.Group(), i=new THREE.Group(); o.add(i); i.rotation.set(...e); i.add(new THREE.Mesh(new THREE.TorusGeometry(R,r,10,90),brass)); spin.add(o); return {o,i,R,w,b:[]}});
  for(let k=0;k<48;k++){const a=k*PI/24,l=k%4?.05:.10,m=new THREE.Mesh(new THREE.BoxGeometry(l,.014,.03),brass); m.position.set(Math.cos(a)*(1.42+l/2),Math.sin(a)*(1.42+l/2),0); m.rotation.z=a; rings[0].i.add(m)}
  const planet=(k,r,col,a,w,opt)=>{const m=new THREE.Mesh(new THREE.SphereGeometry(r,24,16),mat(col,opt)); rings[k].i.add(m); rings[k].b.push({m,a,w})};
  planet(1,.15,'#cf5f45',2.7,.16); planet(2,.19,'#3f8f95',-.5,-.12); planet(3,.10,'#e6dcc4',2.2,.22); planet(1,.08,'#e6dcc4',-.7,.16); planet(4,.095,'#dfe6ea',.6,.9,{shine:.4});
  spin.add(new THREE.Mesh(new THREE.SphereGeometry(.21,28,20),mat('#ffd9a0',{glow:1.3}))); const knob=new THREE.Mesh(new THREE.SphereGeometry(.07,16,10),brass); knob.position.z=1.5; spin.add(knob);
  const orr={t:0,rate:1,goal:1,moon:0};
  const gulls=[[-9,9,5.3,.4],[-1.6,12,6.4,-.5],[7.2,8,5.0,.2],[8.7,10.5,6.2,.9],[-13,14,7.2,-.2]].map(([x,y,z,yaw],i)=>{const g=new THREE.Group(), w=mat('#f4f3ee',{two:1}), t=mat('#6f7c84',{two:1}), s=i===2?1.35:1; const b=new THREE.Mesh(new THREE.SphereGeometry(.11,14,10),w); b.scale.set(.75,.72,2.1); g.add(b); const h=new THREE.Mesh(new THREE.SphereGeometry(.075,12,8),w); h.position.set(0,.05,.23); g.add(h); const k=new THREE.Mesh(new THREE.ConeGeometry(.025,.11,8),mat('#f0a63a')); k.position.set(0,.04,.34); k.rotation.x=PI/2; g.add(k);
    const wing=q=>{const a=new THREE.Group(), e=new THREE.Group(), tri=(p,m)=>{const ge=new THREE.BufferGeometry(); ge.setAttribute('position',new THREE.Float32BufferAttribute(p,3)); ge.setIndex([0,1,2,0,2,3]); ge.computeVertexNormals(); return new THREE.Mesh(ge,m)}; a.add(tri([0,0,.14, q*.42,0,.17, q*.42,0,-.05, 0,0,-.12],w)); e.position.x=q*.42; e.add(tri([0,0,.17, q*.30,0,.06, q*.30,0,-.04, 0,0,-.05],w),tri([q*.30,0,.06, q*.56,0,-.14, q*.53,0,-.16, q*.30,0,-.04],t)); a.add(e); g.add(a); return {a,e,q}};
    const ws=[wing(1),wing(-1)]; g.scale.setScalar(s); props.harbour.add(g); return {g,ws,x,y,z,yaw,ph:i*1.7,t:0}});
  const pend=new THREE.Group(); pend.position.copy(T(.38,4.40,1.36)); {const r=new THREE.Mesh(new THREE.CylinderGeometry(.007,.007,.62,8),mat('#e0ad4c',{shine:.6})); r.position.y=-.31; const b=new THREE.Mesh(new THREE.CylinderGeometry(.075,.075,.02,28),mat('#e0ad4c',{shine:.8,glow:.25})); b.position.y=-.62; b.rotation.x=PI/2; pend.add(r,b)} props.loft.add(pend); let swing=1;
  const glowTex=(()=>{const c=document.createElement('canvas'); c.width=c.height=64; const x=c.getContext('2d'), g=x.createRadialGradient(32,32,0,32,32,32); g.addColorStop(0,'rgba(255,214,140,1)'); g.addColorStop(.25,'rgba(255,170,80,.5)'); g.addColorStop(1,'rgba(255,140,40,0)'); x.fillStyle=g; x.fillRect(0,0,64,64); return new THREE.CanvasTexture(c)})();
  const glows=Array.from({length:8},()=>{const s=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,blending:THREE.AdditiveBlending,transparent:true,depthWrite:false,opacity:0})); s.scale.setScalar(1.8); s.renderOrder=6; scene.add(s); return s});
  const puz=makePuzzles(THREE,{mat,scene,glowTex,props}), snd=makeSound(), day=DAY.makeDay(THREE,{mat,scene,props}); for(const [k,fx] of [['turnWinch','winch'],['turnWheel','pour']]){ const f=puz[k]; puz[k]=(...a)=>{snd.fx(fx); return f(...a)} }
  const DN=150, dg=new THREE.BufferGeometry(); dg.setAttribute('position',new THREE.BufferAttribute(new Float32Array(DN*3),3)); const dustBox={hall:[-7,-5,.2,9.5,12,4.4],loft:[-2.9,-.5,.1,4,4.6,2.4]}, lvl=Array(8).fill(0);
  const dust=new THREE.Points(dg,new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{...sh,uPx:{value:1}},vertexShader:COMMON+`uniform float uPx; out float vA; void main(){vec3 p=position; p+=vec3(sin(uTime*.21+p.y*3.),sin(uTime*.17+p.x*2.),sin(uTime*.13+p.x*5.))*.3; float s=fract(p.x*7.31); vA=sunVis(p)*(1.-uDusk)*(.35+.65*s)*(.6+.4*sin(uTime*.9+s*40.)); vec4 q=viewMatrix*vec4(p.x,p.z,-p.y,1.); gl_Position=projectionMatrix*q; gl_PointSize=max(1.,uPx*(1.6+2.2*s)*14./-q.z);}`,fragmentShader:`in float vA; out vec4 o; void main(){float d=length(gl_PointCoord-.5)*2.; o=vec4(vec3(1.,.88,.62)*vA*smoothstep(1.,.1,d)*.7,1.);}`})); dust.frustumCulled=false; dust.renderOrder=5; scene.add(dust);
  const arrowMat=new THREE.MeshBasicMaterial({color:new THREE.Color(0xff6a4d).convertLinearToSRGB(),transparent:true,side:THREE.DoubleSide,depthWrite:false}), arrows=new THREE.Group(); scene.add(arrows);

  /* ---------- townspeople: loaded with the first room that needs them ---------- */
  const meetAll=ws=>Promise.all([...new Set(ws)].map(w=>people[w]||(people['_'+w]??=(async()=>{ const d=JSON.parse(await (await grab('people/'+w+'.json')).text()), o=STORY.CAST[w], p=makeHero(THREE,sh,scene,await loadHero(THREE,Uint8Array.from(atob(d.mesh),c=>c.charCodeAt(0)).buffer),{cloth:false,...o});
    if(o.arms==='pole'){ const k=new THREE.Group(), wood=mat('#8a5a34'), br=mat('#e0ad4c',{shine:.6}), add=(ge,m,x,y)=>{const q=new THREE.Mesh(ge,m); q.position.set(x,y,0); k.add(q)}; add(new THREE.CylinderGeometry(.013,.013,1.95,8),wood,0,.97); add(new THREE.TorusGeometry(.04,.008,6,14),br,.036,1.96); add(new THREE.ConeGeometry(.024,.08,8),br,0,2.0); scene.add(k); p.prop=k }
    p.show(false); delete people['_'+w]; people[w]=p })()).catch(e=>{delete people['_'+w]; throw e})));
  /* the hand lantern, and coins on the ground */
  const handL=new THREE.Group(); { const br=mat('#c98a3c',{shine:.6}), gl=mat('#ffd08a',{glow:3.2}), add=(ge,m,y)=>{const q=new THREE.Mesh(ge,m); q.position.y=y; handL.add(q)}; add(new THREE.CylinderGeometry(.045,.05,.03,12),br,-.24); add(new THREE.CylinderGeometry(.034,.040,.10,12),gl,-.175); add(new THREE.ConeGeometry(.05,.05,12),br,-.10); add(new THREE.TorusGeometry(.036,.005,6,18),br,-.055); handL.visible=false; scene.add(handL) }
  const coinG=new THREE.CylinderGeometry(.075,.075,.016,20), coinM=mat('#f0bf55',{shine:.9,glow:.55}), coins=new THREE.Group(); scene.add(coins);
  /* ---------- rooms ---------- */
  const cache={}, SIZES={}; let onBytes=()=>{};
  const grab=async f=>{const r=await fetch(f); if(!r.ok) throw Error(f); const rd=r.body.getReader(), parts=[]; for(;;){const {done,value}=await rd.read(); if(done)break; parts.push(value); onBytes(value.length)} return new Blob(parts)};
  const tex=async(f,near)=>{const b=await grab(f), im=new Image(); im.src=URL.createObjectURL(b); await im.decode(); const t=new THREE.Texture(im); t.flipY=false; t.generateMipmaps=false; t.colorSpace=THREE.NoColorSpace; t.minFilter=t.magFilter=near?THREE.NearestFilter:THREE.LinearFilter; t.needsUpdate=true; return t};
  const load=n=>cache[n]??=(async()=>{const d='rooms/'+n+'/'; const J=JSON.parse(await (await grab(d+'room.json')).text()); const live=J.night&&J.lamps.some(l=>l[3]<0), [pic,dep,sun,lit,alb,nor]=await Promise.all([tex(d+'pic.jpg'),tex(d+'depth.png',true),tex(d+'sun.png'),J.kind?tex(d+'light.png'):white,live?tex(d+'albedo.jpg'):white,live?tex(d+'normal.jpg'):white,meetAll(STORY.PEOPLE[n].map(p=>p.who))]); J.alb=alb; J.nor=nor;
    J.pic=pic;J.dep=dep;J.sunT=sun;J.lit=lit; J.T3=J.tris.map(t=>t.map(i=>J.verts[i])); J.segs=J.edge.flatMap(r=>r.slice(1).map((b,i)=>[r[i],b]));
    const wv=new Float32Array(J.T3.length*9); J.T3.forEach((t,i)=>t.forEach((p,j)=>wv.set([p[0],p[2]+.02,-p[1]],i*9+j*3))); const wg=new THREE.BufferGeometry(); wg.setAttribute('position',new THREE.BufferAttribute(wv,3)); const eg=new THREE.WireframeGeometry(wg), wm=new THREE.Group(), L=(o,t)=>new THREE.LineSegments(eg,new THREE.LineBasicMaterial({color:0xfff3e6,transparent:true,opacity:o,depthTest:t,depthWrite:false}));
    wm.add(new THREE.Mesh(wg,new THREE.MeshBasicMaterial({color:0xffb59f,transparent:true,opacity:.30,depthWrite:false,side:THREE.DoubleSide})),L(.9,true),L(.22,false)); wm.children.forEach(o=>o.renderOrder=3); wm.children[2].renderOrder=20; wm.visible=false; scene.add(wm); J.wm=wm; return J})().catch(e=>{delete cache[n]; throw e});
  hero.ground=(x,y)=>{ if(!R) return null; const h=heightAt(x,y); const q=R.stairs; return h!=null&&(R.layers||q&&x>q[0]&&x<q[2]&&y>q[1]&&y<q[3]&&h>-2.55)?Math.ceil(h/.2-.02)*.2:h }; let R=null, room='', IW=1, IH=1, tx=1, ty=1, F=V3(), fh=new THREE.Vector2(0,1), npcs=[];
  const heightAt=(x,y,zr=st.z)=>{ let hit=null, far=.8; for(const [a,b,c] of R.T3){const d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]), u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/d, v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/d, w=1-u-v; if(u>-1e-3&&v>-1e-3&&w>-1e-3){ const h=u*a[2]+v*b[2]+w*c[2]; if(!R.layers) return h; const q=Math.abs(h-zr); if(q<far){far=q; hit=h} }} return hit};   // in a tower, floors sit above one another: take the one he is on
  const nearest=(x,y)=>{let best=1e9,q=null; for(const [a,b] of R.segs){const dx=b[0]-a[0],dy=b[1]-a[1],t=clamp(((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy||1),0,1),px=a[0]+dx*t,py=a[1]+dy*t; if(R.layers&&Math.abs(a[2]+(b[2]-a[2])*t-st.z)>.6) continue; const d=(px-x)**2+(py-y)**2; if(d<best){best=d;q=[px,py]}} return q};
  const setRoom=(n,J)=>{ if(R) R.wm.visible=false; R=J; room=n; [IW,IH]=J.size; const near=J.near*.5, far=J.far*1.1; cam.fov=J.vfov; cam.aspect=IW/IH; cam.near=near; cam.far=far; cam.clearViewOffset(); cam.position.copy(T(...J.cam)); cam.lookAt(T(...J.target)); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const C=V3(...J.cam); F=V3(...J.target).sub(C).normalize(); const Rt=F.clone().cross(V3(0,0,1)).normalize(), U=Rt.clone().cross(F); ty=Math.tan(J.vfov*PI/360); tx=ty*IW/IH; fh.set(F.x,F.y).normalize();
    sh.uC.value.copy(C); sh.uF.value.copy(F); sh.uSun.value.set(...J.sun); sh.uNF.value.set(J.near,J.far,near,far); sh.uKind.value=J.kind; sh.tLit.value=J.lit; const g=J.grid||[0,0,1,1]; sh.uGrid.value.set(g[0],g[1],1/(g[2]-g[0]),1/(g[3]-g[1]));
    sh.uUp.value.set(...J.light.up); sh.uDn.value.set(...J.light.dn); sh.uFill.value.set(...J.light.fill); sh.uSunC.value.set(...J.light.sun); sh.uLamp.value.forEach((v,i)=>{const l=J.lamps[i]; v.set(l?l[0]:0,l?l[1]:0,l?l[2]:-50,0); lvl[i]=l&&(!l[4]||S.f[l[4]])?1:0; glows[i].visible=!!l&&l[3]<0; if(l) glows[i].position.copy(T(l[0],l[1],l[2]))}); makeCoins();
    const u=bg.uniforms; u.tPic.value=J.pic; u.tDep.value=J.dep; u.tSun.value=J.sunT; u.tAlb.value=J.alb; u.tNor.value=J.nor; u.uNight.value=J.night?1:0; u.uR.value.copy(Rt).multiplyScalar(tx); u.uU.value.copy(U).multiplyScalar(ty); u.uSize.value.set(IW,IH); n==='hall'?u.uWet.value.set(-.17,2,4.3,1):n==='harbour'?u.uWet.value.set(-1,-9,300,-1):n==='market'?u.uWet.value.set(-.2,-9,60,.35):n==='slip'?u.uWet.value.set(-.35,-9,400,.30):u.uWet.value.set(-9,0,0,0); u.uSea.value.y=n==='basin'?1:0; snd.room(n);
    for(const k in props) props[k].visible=k===n; cam.userData.zoomed=J.size[0]/J.size[1]>2.2&&n!=='slip'; const d=dustBox[n]; dust.userData.on=!!d; if(d){const a=dg.attributes.position; for(let i=0;i<DN;i++) a.setXYZ(i,d[0]+Math.random()*d[3],d[1]+Math.random()*d[4],d[2]+Math.random()*d[5]); a.needsUpdate=true}
    arrows.clear(); for(const e of STORY.EXITS[n]){const g=new THREE.Group(), z=heightAt(e.x,e.y,e.z??0)??.01; g.position.copy(T(e.x,e.y,z+.05)); g.rotation.y=e.dir; for(let i=0;i<3;i++){const s=new THREE.Shape([[0,.24],[.26,0],[0,-.24],[.11,0]].map(a=>new THREE.Vector2(...a))), m=new THREE.Mesh(new THREE.ShapeGeometry(s),arrowMat.clone()); m.rotation.x=-PI/2; m.position.x=-.36+i*.28; m.renderOrder=2; m.userData.i=i; g.add(m)} arrows.add(g)}
    refresh(); view() };

  /* ---------- state, saving, and what the story can do ---------- */
  const st=hero; Object.assign(st,{pan:null}); const blank=()=>({f:{},items:[],coins:0,xp:0,gear:{}}); let S=blank(), busy=0, timers=[], spots=[], near=null, talking=null, looking=null, started=false, clock=0;
  const save=()=>{ if(!started) return; try{localStorage.setItem(SAVE,JSON.stringify({room,x:+st.x.toFixed(2),y:+st.y.toFixed(2),yaw:+st.yaw.toFixed(2),z:+st.z.toFixed(2),f:S.f,items:S.items,coins:S.coins,xp:S.xp,gear:S.gear}))}catch(e){} };
  const saved=()=>{try{const d=JSON.parse(localStorage.getItem(SAVE)); return d&&d.f&&STORY.PLACES[d.room]?d:null}catch(e){return null}};
  const wait=ms=>new Promise(r=>timers.push({t:ms/1000,r}));
  const box=$('#say'), who=$('#who'), line=$('#line'), more=$('#more'), opts=$('#opts2'); let typing=null, advance=null;
  const place=()=>{ if(st.eye) return box.classList.remove('up'); const v=V3(st.x,st.z+.5,-st.y).project(cam); box.classList.toggle('up',v.y<-.1)};
  const say=async(name,...lines)=>{ busy++; place(); box.hidden=false; opts.replaceChildren(); who.textContent=name; who.hidden=!name; for(const t of lines){ line.textContent=''; more.hidden=true; typing={t,n:0}; await new Promise(r=>advance=r); advance=null } box.hidden=true; busy-- };
  const ask=async list=>{ busy++; place(); box.hidden=false; who.hidden=true; line.textContent=''; more.hidden=true; typing=null; const i=await new Promise(r=>{opts.replaceChildren(...list.map((t,i)=>{const b=document.createElement('button'); b.textContent=t; b.onclick=e=>{e.stopPropagation(); r(i)}; return b})); opts.firstChild.focus({preventScroll:true})}); opts.replaceChildren(); box.hidden=true; busy--; g.pick=i; return i };
  const give=async k=>{ snd.fx('item'); if(!S.items.includes(k)) S.items.push(k); badge(true); $('#got').innerHTML=icon(k); $('#got').hidden=false; await say('','You found: '+STORY.ITEMS[k].name.toLowerCase()+'.'); $('#got').hidden=true; save() };
  const LV=STORY.LEVELS, level=()=>{let l=1; while(LV[l]&&S.xp>=LV[l].at) l++; return l};
  const pops=$('#pops'), pop=(t,big)=>{const d=document.createElement('div'); d.textContent=t; if(big) d.className='big_'; pops.append(d); while(pops.childElementCount>4) pops.firstChild.remove(); wait(big?3800:2300).then(()=>d.remove())};
  const xp=n=>{ if(S.f.day) return; const a=level(); S.xp+=n; pop('+'+n+' insight'); const b=level(); if(b>a) snd.fx('level'); for(let l=a+1;l<=b;l++) pop('Level '+l+': '+LV[l-1].name,true) };
  const cash=(n,quiet)=>{ snd.fx('coin'); S.coins+=n; if(!quiet) pop((n>0?'+':'')+n+' coins') };
  const makeCoins=()=>{ coins.clear(); (STORY.COINS[room]||[]).forEach((c,i)=>{ if(S.f['c:'+room+i]) return; const m=new THREE.Mesh(coinG,coinM), z=heightAt(c.x,c.y,c.z??0)??0; m.position.copy(T(c.x,c.y,z+.13)); m.rotation.x=PI/2; m.userData={c,i,z}; coins.add(m) }) };
  const sees=c=>!c.hidden||S.gear.glass||level()>=3;
  const price=k=>Math.round(STORY.GEAR[k].price*(level()>=4?.8:1));
  const fade=$('#fade'), toast=$('#toast'); let toastT=0;
  const go=async(n,x,y,yaw,z=0)=>{ busy++; if(R) snd.fx('door'); fade.classList.add('on'); let J; try{ J=await Promise.all([load(n),wait(320)]).then(a=>a[0]) }catch(e){ fade.classList.remove('on'); busy--; if(!R) throw e; [st.x,st.y]=R.start; st.z=heightAt(st.x,st.y)??0; st.reset(); return say('','The next screen didn\'t load. Check your connection and try again.') } setRoom(n,J); Object.assign(st,{x,y,yaw,v:0,eye:null,z:heightAt(x,y,z)??0,pan:null}); st.reset(); step(.016); fade.classList.remove('on'); toast.textContent=STORY.PLACES[n]; toast.classList.add('on'); toastT=2.4; busy--; save(); for(const e of STORY.NEAR[n]) if((e!=='market'&&e!=='wenna'||S.f.done)&&(e!=='slip'||S.f.c3)) load(e).catch(()=>{}) };
  const refresh=()=>{ if(!room) return; Object.entries(people).forEach(([k,p])=>k[0]!=='_'&&p.show(false)); npcs=[]; for(const d of STORY.PEOPLE[room]){ if(d.when&&!d.when(g)) continue; const p=people[d.who]; Object.assign(p,{x:d.x,y:d.y,z:d.z??heightAt(d.x,d.y,0)??(room==='hall'?.81:0),yaw:d.yaw,base:d.yaw,d}); p.reset(); p.show(true); npcs.push(p) }
    spots=[...npcs.map(p=>({...p.d,p,r:p.d.r||1.45,run:p.d.talk})),...STORY.THINGS[room]]; for(let i=6;i<NC;i++) capA[i].w=0; for(const i of [1,2,4,5,6]) feet[i].w=0 };
  const LIT=['l1','l2','l3','l4','lampOn','lampLit','done','p1','p2','p3'], was={}, up=[false,false]; let born=0, dayDusk=.3;
  let shopDone=null, duskAnim=null; const dusk=(to,ms)=>new Promise(r=>duskAnim={from:sh.uDusk.value,to,t:0,d:ms/1000,r});
  let bookDone=null, tint=[1,1,1]; const D3={dawn:[[1.05,.93,.90],.30],morning:[[1.06,.98,.88],0],noon:[[1,1,1],0],evening:[[1,.96,.98],.88],night:[[.7,.75,.9],1]}, mood=()=>D3[S.f.over?'dawn':['dawn','morning','noon','evening'][(S.f.lines||[]).length]];
  const until=async f=>{ for(let i=0;i<400&&f();i++) await wait(100) };
  const dayG={ sound:k=>snd.fx(k), sea:()=>day.S.z, people, get again(){return S.f.again},
    book:w=>new Promise(r=>{ bookDone=r; sheet('book',w) }),
    turn:async()=>{ snd.fx('bell'); g.look(Math.max(-4,Math.min(4,st.x+1.5)),.2,-1.0); day.set(S.f); snd.fx('tide'); await wait(900); await until(day.moving); toast.textContent=DAY.SLOTS[S.f.lines.length-1]+', '+(S.f.lines.at(-1)==='H'?'high':'low')+' water'; toast.classList.add('on'); toastT=2.6; g.look(); refresh() },
    sail:async()=>{ if(!npcs.includes(people.fenn)){ people.fenn.show(true); npcs.push(people.fenn) } day.sail(); g.look(7,.5,-.6); await wait(3600); g.look(); await wait(3600); refresh() },
    night:async()=>{ fade.classList.add('on'); await wait(700); S.f.over=1; day.set(S.f,1); refresh(); Object.assign(st,{x:-1.3,y:4.6,yaw:2.6,v:0,pan:null}); st.reset(); await wait(900); fade.classList.remove('on'); snd.fx('bell'); await wait(900); await g.epilogue() },
    epilogue:async()=>{ const v=await DAY.epilogue(g); snd.fx('done'); let best=0; try{best=+localStorage.getItem('slacktide.day.best')||0; if(v.yes>best) localStorage.setItem('slacktide.day.best',best=v.yes)}catch(e){} save(); $('#replay').textContent='Back to the title'; await g.finale(v.yes+' of 4 happy',(v.broken?v.broken+(v.broken===1?' promise':' promises')+' broken. ':'No promises broken. ')+(v.yes===4?'That is the best day there is.':'Your best day so far: '+best+' of 4. All four can be done.'),'Write the day again'); await newDay(1) } };
  const g={get f(){return S.f},has:k=>S.items.includes(k),take:k=>{S.items=S.items.filter(i=>i!==k); badge()},give,say,ask,go,wait,dusk,refresh,orrery:v=>{orr.goal=v; orr.moon=1}, xp, cash, level, puz, get here(){return room}, look:(x,y,z)=>{ st.eye=x==null?null:{x,y,z}; place() }, get coins(){return S.coins}, get gear(){return S.gear}, shop:()=>new Promise(r=>{ shopDone=r; sheet('shop') }), sound:k=>snd.fx(k),
    finale:(t,p,b)=>new Promise(r=>{save(); $('#endT').textContent=t; $('#endP').textContent=p; $('#keep').textContent=b; busy++; $('#end').hidden=false; $('#keep').focus(); $('#keep').onclick=()=>{$('#end').hidden=true; busy--; r()}})};
  Object.defineProperties(g,Object.getOwnPropertyDescriptors(dayG));
  // the opening cards: a picture and a few plain sentences each
  const cards=list=>new Promise(r=>{ busy++; const o=$('#open'); let i=0; const show=()=>{ const c=list[i], b=$('#openN'); $('#openI').style.background='url(rooms/'+c.pic+'/pic.jpg) '+c.at+'/cover'; $('#openH').textContent=c.h; $('#openP').replaceChildren(...c.p.map(t=>{ const e=document.createElement('p'); e.textContent=t; return e })); $('#openD').replaceChildren(...list.map((_,k)=>{ const e=document.createElement('i'); if(k===i) e.className='on'; return e })); b.textContent=i<list.length-1?'Next':'Play'; $('#openS').hidden=i===list.length-1; b.focus({preventScroll:true}) }, end=()=>{ o.hidden=true; busy--; r() }; $('#openN').onclick=()=>{ snd.fx('tap'); ++i<list.length?show():end() }; $('#openS').onclick=end; o.hidden=false; show() });
  const bagB=$('#bagB'), badge=n=>bagB.classList.toggle('new',!!n);
  const act=$('#act'), hint=$('#hint');
  const use=()=>{ if(typing){line.textContent=typing.t; typing=null; more.hidden=false; return} if(advance){ snd.fx('tap'); return advance() } if(busy||!near) return; const s=near; talking=s.p||null; looking=s.p?null:s; busy++; if(s.touch&&(typeof s.touch!=='function'||s.touch(g))){ st.reach={x:s.see[0],y:s.see[1],z:s.see[2]}; wait(1500).then(()=>st.reach=null) } const to=s.p?[s.p.x,s.p.y]:s.see||[s.x,s.y], d=Math.atan2(to[0]-st.x,-(to[1]-st.y)); st.face=d; const tag='s:'+room+(s.p?s.who:s.x+','+s.y), first=!S.f[tag]; Promise.resolve(s.run(g)).then(()=>{ if(first){ S.f[tag]=1; if(!s.quiet) xp(s.p?10:5) } }).catch(e=>console.error(e)).finally(()=>{busy--; talking=looking=null; st.face=null; save()}) };

  /* ---------- one tick ---------- */
  const caps=(a,b)=>Array.from({length:b-a},(_,i)=>[capA[a+i],capB[a+i]]), heroCaps=caps(0,6), npcCaps=[caps(6,9),caps(9,12),caps(12,15),caps(15,18),caps(18,21)];
  const keys=new Set(), stick={x:0,y:0}, calm=matchMedia('(prefers-reduced-motion:reduce)'), turn=(o,to,k)=>{const d=((to-o.yaw+PI*3)%(PI*2)+PI*2)%(PI*2)-PI; o.yaw+=d*k; return d};
  const fh0=(i,k)=>{const y=st.feet[i].yaw; return (k?Math.cos(y):Math.sin(y))*.035};
  const step=dt=>{
    clock+=dt; sh.uTime.value=calm.matches?0:clock; for(const t of [...timers]) if((t.t-=dt)<=0){timers.splice(timers.indexOf(t),1); t.r()}
    if(!R) return;
    if(typing){typing.n+=dt*48; const n=Math.min(typing.t.length,Math.floor(calm.matches?1e3:typing.n)); if(line.textContent.length!==n) line.textContent=typing.t.slice(0,n); if(n===typing.t.length){typing=null; more.hidden=false}}
    if(toastT>0&&(toastT-=dt)<=0) toast.classList.remove('on');
    if(duskAnim){const a=duskAnim; a.t+=dt; const k=clamp(a.t/a.d,0,1); sh.uDusk.value=lerp(a.from,a.to,k*k*(3-2*k)); if(k===1){duskAnim=null; a.r()}} else sh.uDusk.value=S.f.done&&!S.f.done3&&!R.night?1:0; if(room==='basin'){ const [t,d]=mood(), k=1-Math.exp(-dt*.75); tint=tint.map((v,i)=>lerp(v,t[i],k)); dayDusk=lerp(dayDusk,d,k); sh.uDusk.value=dayDusk; const L=day.step(dt,clock,S.f,people,st), u=bg.uniforms; u.uSea.value.set(L,1,0,L); day.boats.forEach((b,i)=>{ u.uBoat.value[i].set(b[0],b[1],b[2],b[4]); u.uBoat2.value[i].set(b[3],0,0,0) }) } sh.uTint.value.set(...(room==='basin'?tint:[1,1,1]));
    snd.tick(dt); for(const k of LIT) if(S.f[k]&&!was[k]){ was[k]=1; if(started&&clock-born>1) snd.fx(k[0]==='p'||k==='done'?'done':'lamp') } if(S.f.mir!==was.mir){ if(was.mir&&S.f.mir) snd.fx('turn'); was.mir=S.f.mir }
    [0,3].forEach((k,i)=>{ const h=st.feet[i].h; if(h<.012&&up[i]&&st.v>.3) snd.step(room==='loft'||room==='wenna'||room==='tower'&&st.z>.3?'wood':room==='basin'&&st.z<-2.4?'sand':'stone',st.v>2); up[i]=h>.035||(up[i]&&h>=.012) });
    sh.uMorn.value=S.f.done3&&(room==='market'||room==='slip')?1:0; sh.uLampK.value=R.night?1:sh.uDusk.value;
    R.lamps.forEach((l,i)=>{ lvl[i]=lerp(lvl[i],!l[4]||S.f[l[4]]?1:0,1-Math.exp(-dt*2.2)); sh.uLamp.value[i].w=l[3]*lvl[i]*(l[3]<0?1+.03*Math.sin(clock*7+i*2):1) });
    let ix=stick.x,iy=stick.y; const has=(...k)=>k.some(c=>keys.has(c))?1:0, kx=has('ArrowRight','KeyD')-has('ArrowLeft','KeyA'), ky=has('ArrowUp','KeyW')-has('ArrowDown','KeyS'); if(kx||ky){const l=Math.hypot(kx,ky),m=has('ShiftLeft','ShiftRight')?.5:1; ix=kx/l*m; iy=ky/l*m}
    const mag=Math.min(1,Math.hypot(ix,iy)); let want=busy||mag<.12?0:mag<.72?1.5:3.6*(1+.04*(level()-1));
    if(want){ const d=turn(st,Math.atan2(fh.y*ix+fh.x*iy,-(-fh.x*ix+fh.y*iy)),1-Math.exp(-dt*lerp(12,7.5,Math.min(1,st.v/3.6)))); if(Math.abs(d)>1.7) want=Math.min(want,.9); const ha=heightAt(st.x+Math.sin(st.yaw)*.3,st.y-Math.cos(st.yaw)*.3); if(ha!=null&&Math.abs(ha-st.z)>.10) want=Math.min(want,2.1) } else if(st.face!=null) turn(st,st.face,1-Math.exp(-dt*7));
    st.v=lerp(st.v,want,1-Math.exp(-dt*(want>st.v?5.5:9))); if(!want&&st.v<.05) st.v=0;
    if(st.v){ const m=st.v*dt; let nx=st.x+Math.sin(st.yaw)*m, ny=st.y-Math.cos(st.yaw)*m;
      for(const p of npcs){const dx=nx-p.x,dy=ny-p.y,d=Math.hypot(dx,dy); if(d<.5&&d>1e-4){nx=p.x+dx/d*.5; ny=p.y+dy/d*.5}}
      let h=heightAt(nx,ny); if(h==null){const q=nearest(nx,ny),ex=q[0]-nx,ey=q[1]-ny,l=Math.hypot(ex,ey)||1; nx=q[0]+ex/l*.004; ny=q[1]+ey/l*.004; h=heightAt(nx,ny)}
      for(const q of STORY.GATES[room]||[]){ const [a,b,c,d]=q.box, in_=nx>a&&nx<c&&ny>b&&ny<d; if(in_&&!q.open(g)){ h=null; if(!q.told){ q.told=true; say('',q.shut) } } else if(!in_&&(nx<a-1||nx>c+1||ny<b-1||ny>d+1)) q.told=false }
      if(h!=null){const moved=Math.hypot(nx-st.x,ny-st.y); if(moved<m*1.7){st.x=nx; st.y=ny; st.z=lerp(st.z,h,1-Math.exp(-dt*22)); if(moved<m*.35) st.v=Math.min(st.v,.6)}} }
    const tp=talking||near?.p; st.focus=tp?{x:tp.x,y:tp.y,z:tp.z+(tp.o.sit?1.18:1.56*tp.size)}:(looking||near)?.see?{x:(looking||near).see[0],y:(looking||near).see[1],z:(looking||near).see[2]}:null; st.talk=!!talking;
    st.pose(dt,heroCaps); [0,3].forEach((k,i)=>{const f=st.feet[i]; feet[k].set(f.cur.x+fh0(i,0),-(f.cur.z+fh0(i,1)),f.cur.y-.085,-clamp(1-f.h*4,.15,1))});
    npcs.forEach((p,i)=>{ if(i>4) return; const dx=st.x-p.x,dy=st.y-p.y,d=Math.hypot(dx,dy),to=Math.atan2(dx,-dy); if(!p.o.sit) turn(p,talking===p?to:p.base,1-Math.exp(-dt*4)); p.talk=talking===p; p.focus=d<3.6?{x:st.x,y:st.y,z:st.z+1.60}:null; p.v=0; p.pose(dt,npcCaps[i]); feet[[1,2,4,5,6][i]].set(p.x,p.y,p.z,p.o.sit?.3:p.d.z!=null?0:p.size)});
    const lan=S.gear.lantern&&S.f.done&&!S.f.done3&&room!=='wenna'&&room!=='tower'&&room!=='works'; handL.visible=!!lan; { const L=sh.uLamp.value[7]; if(lan){ const b=st.bones[8]; handL.position.set(b.x,b.y-.02,b.z); handL.rotation.z=.12*Math.sin(clock*2.6)*(st.v>.3?1:.3); L.set(b.x,-b.z,b.y-.18,-5.2) } else L.set(0,0,-50,0) }
    for(const m of [...coins.children]){ const {c,i,z}=m.userData; m.visible=sees(c); m.rotation.set(PI/2,0,clock*2.4+i); m.position.y=z+.15+.03*Math.sin(clock*2+i); if(m.visible&&Math.hypot(c.x-st.x,c.y-st.y)<.55&&Math.abs(z-st.z)<1.2){ S.f['c:'+room+i]=1; coins.remove(m); cash(c.n); save() } }
    puz.step(dt,clock,room,S.f,st);
    // props
    if(room==='hall'){ orr.rate=lerp(orr.rate,orr.goal,1-Math.exp(-dt*.9)); if(S.f.done) orr.moon=1; orr.t+=dt*orr.rate; rings.forEach((r,i)=>{r.o.rotation.z=orr.t*r.w; r.b.forEach(b=>{ if(i===4) b.a+=dt*b.w*orr.rate*.6*orr.moon; else b.a+=dt*b.w*orr.rate; b.m.position.set(Math.cos(b.a)*r.R,Math.sin(b.a)*r.R,0)})}) }
    if(room==='harbour') for(const q of gulls){ const fly=S.f.done?1:0; q.g.visible=!(fly&&q===gulls[2]); q.t+=dt*fly; const r=2.2, a=q.t*.42; q.g.position.copy(T(q.x+Math.sin(a)*r*3,q.y+(1-Math.cos(a))*r,q.z+Math.sin(q.t*.7)*.3)); q.g.rotation.y=q.yaw+a*(fly?1:0)+PI/2; q.g.rotation.z=fly*.25; const f=Math.sin(q.ph+q.t*7)*.45*(.55+.45*Math.sin(q.t*.8+q.ph)); q.ws.forEach(w=>{w.a.rotation.z=w.q*(.28+f); w.e.rotation.z=w.q*(-.38+f*.6)}) }
    if(room==='loft'){ swing=lerp(swing,g.has('gear')&&!S.f.done?0:1,1-Math.exp(-dt*1.2)); pend.rotation.z=Math.sin(clock*3.1)*.115*swing }
    glows.forEach((s,i)=>s.material.opacity=lvl[i]*sh.uLampK.value*(sh.uMode.value===1?0:.95)); arrows.children.forEach(a=>a.children.forEach(m=>m.material.opacity=.35+.6*Math.max(0,Math.sin(clock*4-m.userData.i*.9)))); arrows.visible=sh.uMode.value!==1&&!busy; dust.visible=dust.userData.on&&sh.uMode.value===0;
    // what is close by
    near=null; let best=1; if(!busy){ for(const s of spots){ if(R.layers&&Math.abs((s.z||0)-st.z)>1.2) continue; const x=s.p?s.p.x:s.x,y=s.p?s.p.y:s.y,d=Math.hypot(x-st.x,y-st.y)/(s.r||1.2)*(s.p?.75:1); if(d<best){best=d; near=s}}
      for(const e of STORY.EXITS[room]){ if(R.layers&&st.z>1) break; const d=Math.hypot(e.x-st.x,e.y-st.y); if(d<e.r){ if(e.open&&!e.open(g)){ if(!e.told){e.told=true; say('',e.shut)} } else go(...e.to); break } else if(d>e.r+.5) e.told=false} }
  };

  /* ---------- drawing ---------- */
  const win=bg.uniforms.uWin.value; let SW=1,SH=1,cap=1.9e6;
  const size=()=>{const r=stage.getBoundingClientRect(); SW=Math.max(1,r.width); SH=Math.max(1,r.height); const old=sh.uRetro.value>.5; let pr=old?240/SH:Math.min(devicePixelRatio||1,2,Math.sqrt(cap/(SW*SH))); renderer.setPixelRatio(1); renderer.setSize(Math.round(SW*pr),Math.round(SH*pr),false); dust.material.uniforms.uPx.value=Math.max(.7,pr); st.pan=null; if(R&&started) draw() /* resizing wipes the picture, so paint it again at once */ };
  const frame=()=>{ // the picture is wider than the screen, so the view scrolls along with the traveller
    const a=SW/SH, zoom=cam.userData.zoomed&&a<1.1?1.28:1, w=Math.min(IW,IH*a)/zoom, h=Math.min(IH,IW/a)/zoom, E=st.eye||{x:st.x,y:st.y,z:st.z+.9}, v=V3(E.x,E.z,-E.y).applyMatrix4(cam.matrixWorldInverse), u=(v.x/-v.z/tx+1)/2*IW, y=(1-v.y/-v.z/ty)/2*IH;
    const X=clamp(u-w/2,0,IW-w), Y=clamp(y-h*(zoom>1?.70:.55),0,IH-h); if(!st.pan) st.pan=[X,Y]; st.pan[0]=lerp(st.pan[0],X,.1); st.pan[1]=lerp(st.pan[1],Y,.1); let [px,py]=st.pan; if(sh.uRetro.value>.5){const s=h/240; px=Math.round(px/s)*s; py=Math.round(py/s)*s}
    cam.setViewOffset(IW,IH,px,py,w,h); win.set(px/IW,py/IH,w/IW,h/IH) };
  const draw=()=>{ if(!R) return; frame(); guide(); const on=!!near&&!busy; const label=on?(typeof near.label==='function'?near.label(g):near.label):busy&&(typing||advance)?'Next':'Look'; act.disabled=!(on||(busy&&(typing||advance))); if(act.textContent!==label) act.textContent=label; hint.classList.toggle('on',on);
    if(on){const p=near.p||st, v=V3(p.x,p.z+(near.p?(p.o.sit?1.52:1.98*p.size+(p.o.pole?.12:0)):1.98),-p.y).project(cam); hint.textContent=label; hint.style.transform=`translate(${((v.x+1)/2*SW).toFixed(1)}px,${((1-v.y)/2*SH).toFixed(1)}px) translate(-50%,-100%)`} renderer.render(scene,cam) };
  const aim=$('#aim'), aimT=$('#aimT'), marks=Array.from({length:4},()=>{ const m=document.createElement('i'); m.className='mk'; m.hidden=true; stage.append(m); return m }); let aimed='';
  const guide=()=>{ if(!started) return; const t=GUIDE.goal(g)[0]; if(t!==aimed&&!busy){ if(aimed){ aim.classList.remove('fresh'); void aim.offsetWidth; aim.classList.add('fresh') } aimed=t; aimT.textContent=t; aim.hidden=false }
    const list=busy||sh.uMode.value===1?[]:GUIDE.targets(g,room), used={}; marks.forEach((m,i)=>{ let q=list[i]; if(q&&!Array.isArray(q)){ const p=npcs.find(n=>n.d.who===q); q=p?[p.x,p.y,p.z,(p.o.sit?1.62:2.02*p.size)+.25]:null } else if(q) q=[q[0],q[1],q[2]??heightAt(q[0],q[1],0)??0,1.35];
      if(!q||(near&&near.p&&near.p.d.who===list[i])||(Math.hypot(q[0]-st.x,q[1]-st.y)<1.25&&Math.abs(q[2]-st.z)<1.2)){ m.hidden=true; return } const v=V3(q[0],q[2]+q[3],-q[1]).project(cam), x=(v.x+1)/2*SW, y=(1-v.y)/2*SH, off=x<14||x>SW-14||y<20||y>SH-6;
      if(off){ const cx=clamp(x,30,SW-30), cy=clamp(y,74,SH-34), side=x<14?'l':x>SW-14?'r':y<20?'u':'d'; if(used[side]){ m.hidden=true; return } used[side]=1; m.className='mk off'; m.style.transform=`translate(${cx.toFixed(1)}px,${cy.toFixed(1)}px) rotate(${Math.atan2(y-cy,x-cx).toFixed(2)}rad)` } else { m.className='mk'; m.style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px)` } m.hidden=false }) };
  const view=()=>{ if(R) R.wm.visible=sh.uMode.value===2 };

  /* ---------- controls and panels ---------- */
  act.onclick=use; box.onclick=use; stage.addEventListener('click',e=>{if((typing||advance)&&!box.contains(e.target)) use()});
  addEventListener('keydown',e=>{ if(e.metaKey||e.ctrlKey||e.altKey) return; if(/^Arrow|^Key[WASD]$|^Shift/.test(e.code)){ if(opts.childElementCount&&/Arrow(Up|Down)/.test(e.code)){const b=[...opts.children],i=b.indexOf(document.activeElement); b[(i+(e.code==='ArrowDown'?1:b.length-1))%b.length].focus(); e.preventDefault(); return} keys.add(e.code); if(e.code.startsWith('Arrow'))e.preventDefault() } else if(!e.repeat&&(e.code==='KeyE'||(['Enter','Space'].includes(e.code)&&(e.target===document.body||e.target===box||e.target===act)))){ if(!started||!$('#sheet').hidden||!$('#end').hidden||!$('#open').hidden) return; e.preventDefault(); use() } else if(e.code==='Escape') sheet(null); else if(/^Digit[1-4]$/.test(e.code)&&opts.children[+e.code[5]-1]) opts.children[+e.code[5]-1].click() });
  addEventListener('keyup',e=>keys.delete(e.code)); addEventListener('blur',()=>keys.clear());
  const P=$('#stick'), nub=P.firstElementChild; let pid=null; const mv=e=>{const r=P.getBoundingClientRect(), m=r.width/2-14; let x=e.clientX-r.left-r.width/2,y=e.clientY-r.top-r.height/2; const l=Math.hypot(x,y); if(l>m){x*=m/l;y*=m/l} nub.style.transform=`translate(${x}px,${y}px)`; stick.x=x/m; stick.y=-y/m};
  P.addEventListener('pointerdown',e=>{pid=e.pointerId; P.setPointerCapture(pid); mv(e); e.preventDefault()}); P.addEventListener('pointermove',e=>{if(e.pointerId===pid)mv(e)}); for(const n of ['pointerup','pointercancel','lostpointercapture']) P.addEventListener(n,e=>{if(e.pointerId!==pid)return; pid=null; stick.x=stick.y=0; nub.style.transform=''}); P.addEventListener('contextmenu',e=>e.preventDefault());
  const row=(ic,name,text,btn)=>{const d=document.createElement('li'); d.innerHTML=icon(ic)+'<div><b></b><span></span></div>'; d.querySelector('b').textContent=name; d.querySelector('span').textContent=text; if(btn) d.append(btn); return d};
  const stats=()=>{ const l=level(), a=LV[l-1].at, b=LV[l]?.at; $('#lv').textContent='Level '+l; $('#lvn').textContent=b?S.xp+' of '+b+' insight':S.xp+' insight, top level'; $('#lvb').style.width=(b?(S.xp-a)/(b-a)*100:100)+'%'; $('#purse').textContent=S.coins+' coins'; $('#perks').textContent=LV.slice(1,l).map(p=>p.name+': '+p.text).join(' ')||'Look at things and talk to people to earn insight.'; $('#gear').replaceChildren(...Object.keys(STORY.GEAR).filter(k=>S.gear[k]).map(k=>row(k,STORY.GEAR[k].name,STORY.GEAR[k].text))); $('#gearH').hidden=!Object.keys(S.gear).length };
  const stock=()=>{ $('#shopP').textContent='You have '+S.coins+' coins.'+(level()>=4?' Odile has knocked a fifth off for you.':''); $('#stock').replaceChildren(...Object.entries(STORY.GEAR).map(([k,q])=>{ const b=document.createElement('button'), own=S.gear[k], p=price(k); b.className='buy'; b.textContent=own?'Yours':p+' coins'; b.disabled=own||S.coins<p; b.onclick=()=>{ if(S.gear[k]||S.coins<p) return; cash(-p,true); S.gear[k]=1; save(); stock() }; return row(k,q.name,q.text,b) })) };
  const SH_=$('#sheet'), sheet=(k,w)=>{ const was=!SH_.hidden; SH_.hidden=!k; if(k&&!was) busy++; if(!k&&was){ busy--; if(shopDone){ const f=shopDone; shopDone=null; f() } if(bookDone){ const f=bookDone; bookDone=null; f(null) } } if(!k) return; $('#bag').hidden=k!=='bag'; $('#menu').hidden=k!=='menu'; $('#shop').hidden=k!=='shop'; $('#book').hidden=k!=='book'; if(k==='book') bookPage(w); if(k==='shop') stock(); if(k==='bag') stats(); if(k==='bag'){ badge(false); $('#goal').textContent=GUIDE.goal(g)[0]; tips=STORY.hints(g); $('#goalB').hidden=false; $('#hintT').replaceChildren(); $('#hintB').hidden=!tips.length; $('#hintB').textContent='Give me a hint'; $('#items').replaceChildren(...S.items.map(i=>{const d=document.createElement('li'); d.innerHTML=icon(i)+'<div><b></b><span></span></div>'; d.querySelector('b').textContent=STORY.ITEMS[i].name; d.querySelector('span').textContent=STORY.ITEMS[i].text(g); return d})) } $('#shut').focus({preventScroll:true}) };
  const el=(t,c,x)=>{const e=document.createElement(t); if(c) e.className=c; if(x!=null) e.textContent=x; return e};
  const bookPage=w=>{ const f=S.f, L=f.lines||[], n=L.length, k=DAY.kept(f), done=v=>{ const r=bookDone; bookDone=null; sheet(null); r&&r(v) };
    $('#lines').replaceChildren(...DAY.SLOTS.map((s,i)=>{ const d=el('div','ln'); d.append(el('span','',s)); if(L[i]) d.append(el('b','',L[i]==='H'?'high water':'low water')); else if(w&&i===n){ const q=el('div','pick'); for(const [v,t] of [['H','High water'],['L','Low water']]){ const b=el('button','',t); b.onclick=()=>done(v); q.append(b) } d.append(q) } else d.append(el('i','','')); return d }));
    const asked=Object.keys(DAY.WANTS).filter(q=>f['p'+q[0].toUpperCase()+q.slice(1)]); $('#wants').replaceChildren(...asked.map(q=>{ const o=DAY.WANTS[q], y=f['p'+q[0].toUpperCase()+q.slice(1)]>0, li=el('li'); li.append(el('b','',o.name),el('span','',o.want+', '+o.why+'.'),el('em',k[q]&&n?'ok':y?'yes':'','')); li.lastChild.textContent=k[q]&&n?'Done':y?'You said yes':'You said no'; return li })); $('#wantH').hidden=!asked.length;
    $('#bookP').textContent=w?(n>2?'The page is full.':'Choose the water for '+DAY.SLOTS[n].toLowerCase()+'. You cannot rub it out.'):f.met?'You write in it at the desk by the lamp.':'Every line is empty.';
    const c=$('#closeB'); c.hidden=!(w&&n>2); c.onclick=()=>done('close'); $('#goal2').textContent=GUIDE.goal(g)[0]; $('#hintB2').hidden=true; const h=DAY.hints(g); let i=0; $('#hintT2').replaceChildren(); $('#hintB2').hidden=!h.length||!!w; $('#hintB2').textContent='Give me a hint'; $('#hintB2').onclick=()=>{ $('#hintT2').append(el('p','',h[i++])); $('#hintB2').hidden=i>=h.length; $('#hintB2').textContent='Another hint' };
    $('#bookI').replaceChildren(...S.items.filter(q=>q!=='table').map(q=>row(q,STORY.ITEMS[q].name,STORY.ITEMS[q].text(g)))) };
  let tips=[]; $('#hintB').onclick=()=>{ const l=$('#hintT'), p=document.createElement('p'); p.textContent=tips[l.childElementCount]; l.append(p); const n=l.childElementCount; $('#hintB').hidden=n>=tips.length; $('#hintB').textContent=n===tips.length-1?'Just tell me the next move':'Another hint' };
  bagB.onclick=()=>{if(!busy)sheet(S.f.day?'book':'bag')}; $('#menuB').onclick=()=>{if(!busy)sheet('menu')}; $('#shut').onclick=()=>sheet(null);
  $('#views').onclick=e=>{const b=e.target.closest('button'); if(!b)return; sh.uMode.value=+b.dataset.v; view(); for(const x of $('#views').children) x.setAttribute('aria-pressed',x===b)};
  const tog=(id,f)=>{const b=$(id); b.onclick=()=>{const on=b.getAttribute('aria-checked')!=='true'; b.setAttribute('aria-checked',on); f(on)}}; tog('#snd',on=>snd.toggle(on)); $('#snd').setAttribute('aria-checked',snd.on); tog('#occ',on=>bg.uniforms.uOcc.value=on?1:0); tog('#retro',on=>{sh.uRetro.value=on?1:0; stage.classList.toggle('retro',on); size()});
  const again=$('#again'); let sure=0; again.onclick=()=>{ if(!sure){sure=1; again.textContent='Tap again to erase your progress'; setTimeout(()=>{sure=0; mode()},3500); return} sure=0; sheet(null); fresh(); mode() };
  $('#replay').onclick=()=>{ if(S.f.day) return location.reload(); $('#end').hidden=true; busy=0; fresh()}; aim.onclick=()=>bagB.click(); $('#about').onclick=()=>{ sheet(null); cards(GUIDE.recap(S.f)) }; $('#home').onclick=()=>{ save(); location.reload() };
  const newDay=async again=>{ SAVE='slacktide.day'; S={...blank(),f:{day:1,lines:[],...(again?{again:1}:{})}}; timers=[]; started=true; born=clock; for(const k in was) delete was[k]; mode(); dayDusk=.3; day.set(S.f,1); $('#end').hidden=true; const open=again?null:cards(GUIDE.DAY_OPENING); await go('basin',-.9,4.4,2.6); await open; save() };
  const oldDay=async d=>{ SAVE='slacktide.day'; S={...blank(),f:d.f,items:d.items||[],coins:0,xp:d.xp||0}; started=true; born=clock; for(const k in was) delete was[k]; for(const k of LIT) if(S.f[k]) was[k]=1; mode(); [tint,dayDusk]=mood(); day.set(S.f,1); await go('basin',d.x,d.z<-.05?3.6:d.y,d.yaw); if(S.f.over) await g.epilogue() };
  const mode=()=>{ const d=!!S.f.day; bagB.textContent=d?'Book':'Bag'; $('#again').textContent=d?'Start the day over':'Start the game over'; badge(false) };
  const fresh=async()=>{ if(S.f.day) return newDay(1); S={...blank(),items:['table']}; orr.goal=orr.rate=1; orr.moon=0; sh.uDusk.value=0; swing=1; timers=[]; rings[4].b[0].a=.6; started=true; const open=cards(GUIDE.OPENING); await go('hall',0,-2.6,PI); await open; S.f.seen=1; save() };
  const resume=async d=>{ born=clock; for(const k of LIT) if(d.f[k]) was[k]=1; S={...blank(),f:d.f,items:d.items||[],coins:d.coins||0,xp:d.xp??(d.f.done?60:d.f.met?20:0),gear:d.gear||{}}; started=true; orr.goal=S.f.done?2:1; const open=S.f.seen?null:cards(GUIDE.recap(S.f)); await go(d.room,d.x,d.y,d.yaw,d.z||0); await open; S.f.seen=1; save() };
  addEventListener('pagehide',save); document.addEventListener('visibilitychange',()=>{ document.hidden?(save(),snd.pause()):snd.wake() });

  let last=0, live=true, ema=.016, n=0; const loop=t=>{ if(!live)return; const dt=Math.min(.05,(t-last)/1000||.016); last=t; ema=lerp(ema,dt,.05); if(++n>60&&ema>.027&&cap>4e5){cap*=.65; n=0; const p=st.pan; size(); st.pan=p} /* slow phone: draw fewer pixels */ if(R){step(dt); draw()} else for(const t of [...timers]) if((t.t-=dt)<=0){timers.splice(timers.indexOf(t),1); t.r()} requestAnimationFrame(loop) };
  new ResizeObserver(size).observe(stage); size(); npcs=[]; requestAnimationFrame(loop);

  /* ---------- title screen ---------- */
  onBytes=progress; const d=saved(); await load(d?d.room:'hall'); onBytes=()=>{};
  $('#bar').hidden=true; const a=$('#start'), b=$('#cont'); a.hidden=false; a.textContent=d?'Start again':'Start'; b.hidden=!d; if(d) a.classList.add('ghost'); const off=()=>{ $('#title').classList.add('off'); snd.start() }; const dayB=$('#dayB'); dayB.hidden=false; dayB.onclick=()=>{ off(); let q=null; try{q=JSON.parse(localStorage.getItem('slacktide.day'))}catch(e){} q&&q.f&&q.f.day&&(q.f.lines||[]).length&&!q.f.over?oldDay(q):newDay(q&&q.f&&q.f.over?1:0) };
  let ok=!d; a.onclick=()=>{ if(!ok){ok=true; a.textContent='Tap again to erase your progress'; return} off(); fresh()}; b.onclick=()=>{off(); resume(d)};
  window.game={cam,st,step,draw,stick,keys,use,g,get S(){return S},get room(){return room},get busy(){return busy},get near(){return near},stop:()=>live=false,go:()=>{live=true;requestAnimationFrame(loop)},heightAt,sh,people,orr,day,snd,GUIDE,STORY};
};
