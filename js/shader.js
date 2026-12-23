/* ---------- shared shader code. Positions are in Blender axes: x right, y into the picture, z up ---------- */
export const COMMON=`
uniform float uMode,uRetro,uTime,uKind,uDusk,uLampK,uMorn; uniform vec3 uTint; uniform vec3 uSun; uniform vec4 uNF,uGrid,uLamp[8]; uniform sampler2D tLit;
float inv(float z){return clamp((1./z-1./uNF.y)/(1./uNF.x-1./uNF.y),0.,1.);}
vec3 depthCol(float z){float t=pow(inv(z),.8);return mix(mix(vec3(.05,.10,.14),vec3(.16,.50,.54),smoothstep(0.,.45,t)),vec3(1.,.95,.84),smoothstep(.3,1.,t));}
// does the sun reach this point? the hall works it out from its windows, other rooms look it up in a baked grid
float sunVis(vec3 p){
  if(uKind>.5){ vec4 t=texture(tLit,clamp((p.xy-uGrid.xy)*uGrid.zw,.002,.998)); return mix(t.r,t.g,clamp((p.z-.35)/.9,0.,1.)); }
  float t=(p.x+8.25)/uSun.x, py=p.y-t*uSun.y, pz=p.z-t*uSun.z, k=abs(mod(py+11.25,3.5)-1.75), top=4.75+sqrt(max(0.,.7744-k*k));
  float v=smoothstep(.90,.82,k)*smoothstep(1.46,1.56,pz)*smoothstep(top+.05,top-.05,pz); vec2 d=normalize(uSun.xy);
  for(int i=0;i<4;i++){ vec2 q=vec2(-4.4,-7.+4.*float(i))-p.xy; float a=-dot(q,d), h=abs(q.x*d.y-q.y*d.x); if(a>0.) v*=smoothstep(.38,.46,h); }
  return v; }
const vec3 DUSK=vec3(.33,.42,.68);
`;
export const FRAG=COMMON+`
float bayer(vec2 c){ivec2 p=ivec2(mod(c,4.));int i=p.x+p.y*4; float m[16]=float[16](0.,8.,2.,10.,12.,4.,14.,6.,3.,11.,1.,9.,15.,7.,13.,5.);return (m[i]+.5)/16.;}
vec3 fin(vec3 c){ c*=uTint; if(uMorn>.0) c=mix(c,pow(max(c,0.),vec3(.66,.69,.76))*vec3(1.12,1.05,.95),uMorn); if(uRetro>.5) c=floor(c*31.+bayer(gl_FragCoord.xy))/31.; return c; }
`;

