// THE TIDE BOOK: one day in the inner harbour. You write three tides, and four people want different ones.
// The rules are plain functions at the top, so they can be tested. The words come after, the moving things last.

export const SLOTS=['Morning','Noon','Evening'], LEVEL={L:-2.80,M:-1.45,H:-.42}, BOX=0;      // BOX = which ring the tin box really lies under (0 = nearest the steps)
export const WANTS={
  keeper:{name:'The keeper',want:'Low water in the morning',why:'to mend the crack in the wall'},
  fenn:{name:'Fenn',want:'High water, morning or evening',why:'to fetch flour across the bay'},
  odile:{name:'Odile',want:'High water at noon',why:'so her barge can land'},
  wenna:{name:'Wenna',want:'Low water at noon',why:"to find her gran's tin box"}
};
// what really happens. s = {lines:['L','H','H'], lampLit, boxGiven}
export const kept=s=>{ const [m,n,e]=s.lines||[]; return {
  keeper:m==='L',                                   // the mortar needs the whole day to dry
  fenn:m==='H'||(e==='H'&&!!s.lampLit),             // at noon the barge fills the gap, or he is needed in the shop. After dark he needs a light to come home by
  odile:n==='H',
  wenna:n==='L'||!!s.boxGiven } };                  // she looks for it herself at noon, or somebody finds it for her
export const score=s=>Object.values(kept(s)).filter(Boolean).length;
const last=g=>(g.f.lines||[]).at(-1), part=g=>(g.f.lines||[]).length, low=g=>last(g)==='L';
export const level=f=>LEVEL[f.over?'M':(f.lines||[]).at(-1)||'M'];

/* ---------- the panel in the bag, and at the desk ---------- */
export const goal=g=>g.f.over?'The day is over. Talk to the woman in grey.'
  :!g.f.met?'Talk to the woman in grey by the book.'
  :part(g)===0?(asked(g)<4?'Find out what everyone needs, then write the morning at the desk by the lamp. '+asked(g)+' of 4 asked.':'Write the morning at the desk by the lamp.')
  :part(g)===1?'It is morning. Look around, then write noon.'
  :part(g)===2?'It is noon. Look around, then write the evening.':'It is evening. When you are finished, close the book.';
const asked=g=>['pKeeper','pFenn','pOdile','pWenna'].filter(k=>g.f[k]).length, P=k=>'p'+k[0].toUpperCase()+k.slice(1);
export const hints=g=>{ const f=g.f,n=part(g); if(f.over||!f.met) return [];
  const a=['Two people want different water at noon, and two want different water in the morning. Writing alone cannot please all four.','A wish is not always about the tide. Wenna wants a tin box. Fenn wants to get home safely. Those can be done another way.'];
  if(n===0) return [...a,'Write low water for the morning. That keeps the keeper happy, and lets you go down to the sand yourself.'];
  if(f.box&&!f.boxGiven) return ['You are carrying something that belongs to Wenna.'];
  if(low(g)&&!f.box&&!f.wennaGot&&!(f.dug||{})[n]) return ['Wenna dropped the box while she stood under the lamp. Fenn knows how things drift in here.','Things drift one ring towards the steps on the way out.','Dig under the ring nearest the steps.'];
  if(n===1) return [...a,'Write high water for noon. The barge brings something you will want after dark.'];
  if(n===2) return f.lines[1]==='H'&&!f.lampLit&&f.lines[0]==='L'?["Fenn could still go tonight, if he had a light to come home by.","Ask Odile what came on the barge.",'Get matches from Odile, light the harbour lamp, and write high water for the evening.']:['Look at who is still waiting, and what they need.'];
  return f.lines[2]==='H'&&f.matches&&!f.lampLit?['Fenn is looking at the lamp.','Light the harbour lamp with the matches.']:['When you are finished, close the book at the desk.'] };

/* ---------- the people ---------- */
const promise=async(g,k,yes,no,extra)=>{ const o=["I'll write it",...(extra?[extra[0]]:[]),"I can't promise that"]; let i=await g.ask(o); if(extra&&i===1){ await g.say(...extra[1]); i=await g.ask([o[0],o[2]]); i=i?2:0 } const y=i===0; g.f[P(k)]=y?1:-1; await g.say(WANTS[k].name,...(y?yes:no)); g.sound('tap') };
const keeper=async g=>{ const me='The keeper',f=g.f,n=part(g);
  if(!f.pKeeper&&n===0){ await g.say(me,"There's a crack in this wall. I've been stepping over it for forty years.","I've mixed mortar. It wants a dry wall this morning, and then the whole day to set. Noon's no good. Evening's no good.","Can you write me low water, first thing?");
    return promise(g,'keeper',["Good. I'll get my bucket."],["No. Well. That's honest, at least."],['Could it wait a day?',[me,"It has waited fourteen thousand days. It's very good at it. I'm not."]]) }
  if(n===0) return g.say(me,f.pKeeper>0?'Low water, first thing. I have my bucket.':"I'll have the bucket ready, in case you change your mind.");
  if(kept(f).keeper) return g.say(me,...[["Mind the mortar. No, don't touch it. Everyone wants to touch it."],["It's drying. I'm watching it dry. I can recommend it."],["Not a drop through. Listen to that. That's the sound of nothing happening."]][n-1]);
  return g.say(me,...(f.pKeeper>0?["You said low water. I'd told people.",'...It was good mortar.']:["It'll hold another winter, I expect. I expect it every winter."])) };
const fenn=async g=>{ const me='Fenn',f=g.f,n=part(g);
  if(!f.pFenn&&n===0){ await g.say(me,"I'm out of flour. The mill's across the bay, and my boat's sitting on the mud like a cow.","I need high water. This morning would do. This evening would do, if somebody lit that lamp so I could find my way home.","Not noon. At noon Odile's barge has the harbour mouth, and I've been shouted at enough.");
    return promise(g,'fenn',["You're a good one.","If you're ever down there looking for something, by the way, everything drifts one ring towards the steps. I've lost four hats."],["No bread tomorrow, then. I'll put a sign up."],['How long does it take?',[me,'Over and back, half a day. I like to be home before the dough misses me.']]) }
  if(n===0) return g.say(me,f.pFenn>0?'Morning or evening. Just not noon.':"I've started on the sign. Is there an E in bread?");
  if(f.lines[0]==='H') return g.say(me,n===1?'':['Flour! Eleven sacks. I could kiss that boat.','Bread at one. I told you. I tell everyone.'][n-2]);
  if(n===3&&f.lines[2]==='H') return f.lampLit?null:g.say(me,"There's water under her. But look at it out there. I'd get across, and then I'd be somewhere in the dark with eleven sacks of flour.","If that lamp was lit, I'd go now.");
  return g.say(me,...(f.pFenn>0?(n===3?["There won't be any bread tomorrow. I did tell people there would be.",'Because you said.']:["You did say morning or evening. So there's still evening.","I'd want that lamp lit, mind."]):['She\'s still on the mud. I moved the sign into the window.'])) };
const odile=async g=>{ const me='Odile',f=g.f,n=part(g);
  if(!f.pOdile&&n===0){ await g.say(me,"My barge comes at noon. It has come at noon for nineteen years. It needs high water, or it sits outside and sulks.","I'm out of rope, soap, and matches. You can't buy a match in this town for any money. I've tried charging any money.","High water, noon. Yes?");
    return promise(g,'odile',["Excellent. I'll put it in the ledger. In ink."],["I see. I'll put that in the ledger too."],['Could it come in the evening?',[me,'The bargeman has a wife and a cat. He has explained this to me at length.']]) }
  if(n===0) return g.say(me,f.pOdile>0?"It's in the ledger. In ink.":"I've underlined it.");
  if(n===1) return g.say(me,f.pOdile>0?'Noon. High. I have told the bargeman to wear his good hat.':"There's still time to be sensible about noon.");
  if(kept(f).odile){ if(!f.matches){ await g.say(me,'Rope, soap and matches! And a cheese I did not order, which I shall keep.',"Here. One box, no charge. That lamp's been dark since the old man forgot what day it was."); f.matches=1; await g.give('matches'); return }
    return g.say(me,n===3?(f.lampLit?"That's a good light. I'll sell twice as much with that light.":"The lamp is just there. You have the matches. I won't say it a third time."):'Nineteen years and four hours. Put that in your book.') }
  return g.say(me,...(f.pOdile>0?['I had it in ink.','He waited outside for an hour, waving his hat. Then he went home to his cat.']:['No rope, no soap, no matches. We shall be untied, unwashed and in the dark.'])) };
const wenna=async g=>{ const me='Wenna',f=g.f,n=part(g);
  if(f.box&&!f.boxGiven){ await g.say('','You hold out the tin box. For once she has nothing to say.'); f.boxGiven=1; g.take('tin'); g.sound('done'); await g.say(me,'You went down there? You got your knees wet?',"It's crayons. It's her crayons. She used to colour in the tides.","I'm going to colour in yours. You left a lot of white bits."); g.xp(20); return }
  if(!f.pWenna&&n===0){ await g.say(me,"I dropped Gran's tin box off the wall. I was standing right under the lamp, being careful.","I need low water so I can go and look. It has to be noon. I'm not allowed down there before breakfast, and I'm not allowed down there in the dark, and I'm not allowed down there now.");
    return promise(g,'wenna',['Noon noon noon. Thank you.'],["Oh.","That's all right. It's only a box."],["What's in it?",[me,"I don't know. That's the whole point of a box."]]) }
  if(f.boxGiven) return g.say(me,"I've done your morning already. Tell me when you've written the rest.");
  if(f.wennaGot) return g.say(me,"It's crayons! It was one ring over, the sneaky thing. I looked under the lamp for ages first.");
  if(n===0||n===1) return g.say(me,f.pWenna>0?'Noon. Low water. I have my boots on already.':"I'm just looking at where it is. Looking's allowed.");
  return g.say(me,...(f.pWenna>0?["It's high.",'You said it would be low.','I took my boots off again.']:["It's still down there. Boxes are patient."])) };

const grey=async g=>{ const me='Woman in grey',f=g.f;
  if(f.over) return g.epilogue();
  if(!f.met){ f.met=1;
    if(g.again) await g.say(me,'Again? Good. I like this day.',"You know how it goes. Three lines, four people, one book.");
    else await g.say(me,'Good morning, courier. You have the book, so you have the day.','Three lines: morning, noon and evening. Write high water or low, and the sea will do it.',"People will ask you for things. You can say yes, or you can say no. The sea doesn't mind which. They will.");
    await g.say(me,'The desk is by the lamp. Ask around first.'); return }
  return g.say(me,'Ask around, then write. I will be back when it is tomorrow.') };

/* ---------- writing a line, and what it does ---------- */
const events=async g=>{ const f=g.f,n=part(g),v=last(g),me='';
  if(n===1&&v==='L') await g.say(me,'The water slides out past the moles and leaves the harbour floor shining.','The old man is already at the bottom of the wall, with a bucket.');
  if(n===1&&v==='H'){ await g.say(me,"Fenn's boat lifts off the mud, thinks about it, and floats.",'He is over the side before the ink is dry.'); await g.sail(true) }
  if(n===2&&v==='H') await g.say(me,f.lines[0]==='H'?'Fenn slips home with his sacks, a boat length ahead of the noon barge.':'The noon barge comes in on the top of the tide, exactly on time, with a man in a good hat.');
  if(n===2&&v==='L'){ await g.say(me,...(f.lines[0]==='H'?['Fenn is home, just before the harbour empties under him.']:[]),f.boxGiven?'Wenna goes down the steps in her boots anyway, to draw on the wet sand.':'Wenna goes down the steps two at a time.',"Out past the moles a barge waits for an hour, then turns round."); if(!f.boxGiven&&!f.box) f.wennaGot=1 }
  if(n===3) await g.say(me,v==='H'?'The evening comes in with the water, up to the third stone from the top.':'The harbour empties into the dark. You can hear crabs.');
  if(n===3&&f.lampLit) await homeward(g) };
const homeward=async g=>{ if(last(g)!=='H'||part(g)!==3||g.f.lines[0]==='H'||g.f.fennOut) return; await g.say('Fenn',"There. Look at that. You could find your way home from the moon."); g.f.fennOut=1; await g.sail(true); await g.say('','He goes out along the light, singing about flour.') };
const desk=async g=>{ const f=g.f;
  if(!f.met) return g.say('','A reading desk, with your tide table open on it. Somebody has sharpened the pencil.');
  const v=await g.book(true); if(!v) return;
  if(v==='close'){ if(await g.ask(['Close the book on today','Not yet'])) return; return g.night() }
  if(part(g)===0&&asked(g)<4&&await g.ask(['Write it anyway','Ask the others first'])) return;
  f.lines=[...(f.lines||[]),v]; g.sound('write'); await g.say('','You write: '+SLOTS[f.lines.length-1].toLowerCase()+', '+(v==='H'?'high':'low')+' water.'); await g.turn(); await events(g); g.refresh(); g.xp(10) };

const dig=i=>({x:[-3.2,.3,3.8][i],y:1.35,z:-2.6,r:.95,see:[[-3.2,.3,3.8][i],2.2,-2.45],touch:g=>low(g),quiet:1,label:'Dig',async run(g){ const f=g.f,n=part(g),d=f.dug||{};
  if(f.box||f.wennaGot||f.boxGiven) return g.say('','Wet sand, and the print of your own hands.');
  if(d[n]) return g.say('','Water has filled the last hole you dug, and your fingers are numb. One try a tide is all anyone gets.');
  f.dug={...d,[n]:i+1}; g.sound('dig'); await g.wait(900);
  if(i===BOX){ f.box=1; await g.say('','A hand down, the sand turns to something flat and square.'); return g.give('tin') }
  return g.say('',i===1?"Under the lamp, exactly where she dropped it, there is one of Fenn's hats.":'Three buttons, a clay pipe and a very offended crab.') }});

export const install=STORY=>{
  STORY.PLACES.basin='The inner harbour'; STORY.NEAR.basin=[]; STORY.EXITS.basin=[]; STORY.COINS.basin=[];
  STORY.GATES.basin=[{box:[-10.4,1.2,-8.95,3.24],open:g=>low(g)&&g.sea()<-2.5,shut:'The steps go down into the water, and keep going.'}];
  Object.assign(STORY.ITEMS,{matches:{name:'Box of matches',text:g=>g.f.lampLit?'One gone. The lamp was worth it.':'From the noon barge. The harbour lamp is dark.'},tin:{name:"Gran's tin box",text:()=>'It rattles. It is not yours to open.'}});
  const on=(f,...n)=>g=>n.includes(part(g))&&f(g), T=()=>true;
  STORY.PEOPLE.basin=[
    {who:'bram',x:9.4,y:4.05,yaw:-.25,r:1.55,label:'Talk',when:g=>!(part(g)===1&&low(g)),talk:keeper},
    {who:'bram',x:9.15,y:2.05,z:-2.64,yaw:2.6,r:1.7,label:'Talk',when:g=>part(g)===1&&low(g),talk:keeper},
    {who:'fenn',x:3.0,y:5.4,yaw:-.2,label:'Talk',when:g=>!g.f.over&&!(part(g)===1&&!low(g))&&!g.f.fennOut,talk:fenn},
    {who:'odile',x:6.1,y:5.3,yaw:.25,label:'Talk',talk:odile},
    {who:'wenna',x:-3.9,y:4.3,yaw:.4,label:'Talk',when:g=>!(part(g)===2&&low(g)),talk:wenna},
    {who:'wenna',x:-3.6,y:1.0,yaw:.8,label:'Talk',when:g=>part(g)===2&&low(g),talk:wenna},
    {who:'keeper',x:-.45,y:5.6,yaw:-.1,r:1.6,label:'Talk',when:g=>part(g)===0||g.f.over,talk:grey}];
  STORY.THINGS.basin=[
    {x:-1.55,y:4.55,r:.95,see:[-1.55,5.2,1.05],touch:true,quiet:1,label:g=>!g.f.met||g.f.over?'Look':part(g)===3?'Close':'Write',run:g=>g.f.over?g.say('','Three lines, all in your handwriting. All used.'):desk(g)},
    {x:.3,y:4.4,r:.9,see:[.3,3.75,2.2],touch:g=>g.f.matches&&!g.f.lampLit,quiet:1,label:g=>g.f.matches&&!g.f.lampLit?'Light':'Look',async run(g){ const f=g.f;
      if(f.lampLit) return g.say('','It throws a long gold road out over the harbour.');
      if(!f.matches) return g.say('','The harbour lamp. Full of oil, clean glass, and nothing to light it with.');
      f.lampLit=1; await g.wait(1100); await g.say('','The wick catches. The whole harbour seems to sit up.'); g.xp(20); g.refresh(); await homeward(g); g.refresh() }},
    dig(0),dig(1),dig(2),
    {x:-1.5,y:-1.7,z:-2.8,r:1.0,see:[-1.2,-2.7,-2.8],label:'Look',run:g=>g.say('','A rock pool with two starfish beside it, a polite distance apart. They look like a couple who have argued about the tide.')},
    {x:1.9,y:-.35,z:-2.7,r:.9,see:[1.9,-1.6,-2.6],label:'Look',run:g=>g.say('','An anchor nobody came back for.')},
    {x:-7.6,y:-1.9,z:-2.8,r:1.1,see:[-9,-3.2,-2.3],label:'Look',run:g=>g.say('','The ribs of a boat. On the last one, small and neat, somebody has carved a date. It is next Thursday.')},
    {x:9.5,y:1.2,z:-2.6,r:1.1,see:[9.95,2.95,-1.5],label:'Look',run:g=>g.say('',kept(g.f).keeper?'New mortar, smooth as butter, with one large thumbprint in it.':'The crack runs from the third stone to the sand. Water is still coming out of it.')},
    {x:-9.6,y:3.75,r:.9,see:[-7.5,2.4,-1.2],label:'Look',run:g=>g.say('',low(g)?'Thirteen steps, green and slippery, all the way down to the sand.':'Thirteen steps. You can count '+(last(g)==='H'?'two':'seven')+' of them. The rest are under water.')}];
};

/* ---------- the next morning ---------- */
const AFTER={
  keeper:{y1:['The keeper','Forty years. Dry as toast. I put my hand on it this morning and thought of nothing at all.'],y0:['The keeper','You wrote it after all. I said nothing, and you wrote it. I noticed.'],n1:['The keeper',"The wall's no worse. It's the other thing. I had begun to take people at their word again."],n0:['The keeper',"It's a crack. You told me straight, and it's still a crack."]},
  fenn:{y1:['Fenn','Bread! Take one. Take two. I have eleven sacks and nobody to be sensible with.'],y0:['Fenn',"Said no, then did it anyway. I've put your name on a loaf. It's a rude loaf, but it's yours."],n1:['Fenn','There was a queue this morning. I had to tell them. I said it was the tide. I didn\'t say it was you.'],n0:['Fenn','No bread. But the sign came out beautifully.']},
  odile:{y1:['Odile','In ink, I said, and in ink it was. You may have credit. Nobody has credit.'],y0:['Odile','You refused me, and then the barge came. I have no column for that in the ledger.'],n1:['Odile','I have crossed out a line in ink. Do you know what that does to a page?'],n0:['Odile','You said no, and no it was. I can do business with no.']},
  wenna:{y1:['Wenna',"I coloured in your whole day. Low water's green. High water's blue. This bit's a dog."],y0:['Wenna',"You said you couldn't. And then you did! You're bad at saying no. Gran was too."],n1:['Wenna',"It's fine. It's only a box.",'...I waited on the steps until it got dark.'],n0:['Wenna',"Maybe tomorrow it'll be low. You could ask it nicely."]}
};
export const verdict=f=>{ const k=kept(f), names=Object.keys(k), yes=names.filter(n=>k[n]), broken=names.filter(n=>f[P(n)]>0&&!k[n]); return {k,yes:yes.length,broken:broken.length} };
export const epilogue=async g=>{ const f=g.f,me='Woman in grey',{k,yes,broken}=verdict(f);
  await g.say(me,'It is tomorrow. You managed that much. Let us see how you managed the rest.');
  for(const n of Object.keys(k)){ const a=AFTER[n][(k[n]?'y':'n')+(f[P(n)]>0?1:0)], p=g.people[WHO[n]]; if(p&&p.x!=null) g.look(p.x,p.y,p.z+1); await g.say(...a) } g.look();
  await g.say(me,...(yes===4?['Four out of four. I have only seen that twice.','You did not do it with the book, though. You did it by getting your knees wet and lighting a lamp.']
    :broken===0?["You didn't please everyone. But you told them so first, and look, they are all still speaking to you."]
    :broken===1?['One promise short. Everyone gets one. It is what you do with the next one.']
    :['You said yes a great deal. It is a lovely word. It weighs more than it looks.']));
  return {yes,broken} };
const WHO={keeper:'bram',fenn:'fenn',odile:'odile',wenna:'wenna'};

/* ---------- boats, the seat, and the sea level ---------- */
export const makeDay=(THREE,{mat,scene,props})=>{
  const G=new THREE.Group(); G.rotation.x=-Math.PI/2; G.visible=false; scene.add(G); props.basin=G; const lerp=(a,b,t)=>a+(b-a)*t;
  const add=(g,ge,m,x=0,y=0,z=0,r)=>{const o=new THREE.Mesh(ge,m); o.position.set(x,y,z); if(r) o.rotation.set(...r); g.add(o); return o}, box=(...a)=>new THREE.BoxGeometry(...a), cyl=(a,b,h,n=14)=>new THREE.CylinderGeometry(a,b,h,n);
  const hull=(L,W,D,blunt,k=1)=>{ const U=30,V=16,p=[],ix=[]; for(let i=0;i<=U;i++) for(let j=0;j<=V;j++){ const t=i/U,u=j/V*2-1,a=u*Math.PI/2; const hb=W*(1-Math.pow(Math.max(0,(t-blunt)/(1-blunt)),2.4))*(.80+.20*Math.min(1,t/.25)), top=D*(1+.55*Math.pow(Math.max(0,t-.45),1.5)+.10*Math.max(0,.3-t)); p.push(L*(t-.5)*(k===1?1:.975),hb*k*Math.sign(u)*Math.pow(Math.abs(Math.sin(a)),.7),top*(1-Math.pow(Math.abs(Math.cos(a)),.85))+(1-k)*D*.5) }
    for(let i=0;i<U;i++) for(let j=0;j<V;j++){ const a=i*(V+1)+j,b=a+V+1; ix.push(a,b,a+1,b,b+1,a+1) } for(let j=1;j<V;j++) ix.push(0,j,j+1); const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(p,3)); g.setIndex(ix); g.computeVertexNormals(); g.userData={at:(i,j)=>new THREE.Vector3(...p.slice((i*(V+1)+j)*3,(i*(V+1)+j)*3+3)),U,V}; return g };
  const rail=(g,h,m,r)=>{ const {at,U,V}=h.userData, path=[]; for(let i=0;i<=U;i++) path.push(at(i,0)); for(let i=U;i>=0;i--) path.push(at(i,V)); add(g,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(path,true),90,r,8,true),m) };
  const wood=mat('#94673f'),wood2=mat('#7b5434'),cream=mat('#efe6d3',{two:1}),coral=mat('#d9583e',{two:1}),teal=mat('#24666c',{two:1}),inner=mat('#8d6a48',{two:1}),inner2=mat('#7f5c3c',{two:1}),dark=mat('#3b3f43'),sack=mat('#d8c7a0'),rope=mat('#c9b184'),yel=mat('#dd9f2e');
  // Fenn's rowing boat
  const boat=new THREE.Group(); G.add(boat); { const o=hull(3.9,.80,.62,.42), i=hull(3.9,.80,.62,.42,.93); add(boat,o,coral); add(boat,i,inner); { const fl=add(boat,cyl(1,1,.04,36),inner,-.28,0,.262,[Math.PI/2,0,0]); fl.scale.set(1.52,1,.60) } rail(boat,o,cream,.035); for(const x of [-.95,.35]) add(boat,box(.26,1.32,.05),wood,x,0,.42); for(const s of [-1,1]) add(boat,cyl(.022,.022,2.3,8),wood,.1,s*.35,.50,[0,0,Math.PI/2-.06*s]) }
  const load=new THREE.Group(); boat.add(load); for(const [x,y,z] of [[-1.35,-.2,.42],[-1.35,.22,.42],[-1.3,0,.66],[1.0,-.15,.42],[1.0,.2,.44]]){ const s=add(load,new THREE.SphereGeometry(.24,14,10),sack,x,y,z); s.scale.set(1.15,.85,.75) }
  // the noon barge
  const barge=new THREE.Group(); G.add(barge); { const o=hull(5.6,1.12,.95,.66), i=hull(5.6,1.12,.95,.66,.95); add(barge,o,teal); add(barge,i,inner2); rail(barge,o,yel,.045); add(barge,box(4.2,1.75,.06),wood2,-.35,0,.45); const cr=(x,y,z,s)=>{ add(barge,box(s,s,s),wood,x,y,z+s/2); for(const q of [-1,1]) add(barge,box(s*1.02,.03,.07),wood2,x,y+q*s/2,z+s*.8) }; cr(-1.2,-.3,.48,.62); cr(-.45,.25,.48,.7); cr(-1.15,.42,.48,.5); cr(-.45,.25,1.18,.42); for(let k=0;k<4;k++) add(barge,new THREE.TorusGeometry(.30-.02*k,.045,8,28),rope,.75,-.2,.52+.08*k); add(barge,box(.9,1.0,.9),cream,-2.0,0,.93); add(barge,box(1.1,1.2,.07),coral,-2.0,0,1.41); add(barge,cyl(.04,.05,2.2,10),wood2,1.6,0,1.4,[Math.PI/2,0,0]) }
  const seat=new THREE.Group(); G.add(seat); add(seat,box(.62,.52,.42),wood,0,0,.21); add(seat,box(.66,.56,.05),wood2,0,0,.43); const pail=new THREE.Group(); G.add(pail); add(pail,cyl(.16,.12,.28,18),dark,0,0,.14,[Math.PI/2,0,0]); add(pail,cyl(.145,.145,.02,18),mat('#b8b2a4'),0,0,.27,[Math.PI/2,0,0]);
  const mort=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[9.9,-.74],[10.0,-.95],[9.85,-1.2],[10.04,-1.5],[9.92,-1.8],[10.1,-2.1],[10.02,-2.45]].map(([x,z])=>new THREE.Vector3(x,2.925,z))),40,.062,8),mat('#b4ab97')); G.add(mort);
  const S={z:LEVEL.M,from:LEVEL.M,to:LEVEL.M,t:1,out:0,outTo:0,bar:0,vel:0}; const HOME=[6.7,-1.1], FLOOR=y=>-2.60-.055*(2.8-y);
  return { S, boats:[[0,0,0,0,0],[0,0,0,0,0]],
    set(f,now){ const to=level(f); if(to!==S.to||now){ S.from=now?to:S.z; S.to=to; S.t=now?1:0; if(now) S.z=to } const n=(f.lines||[]).length; S.outTo=(n===1&&f.lines[0]==='H')||f.fennOut&&!f.over?1:0; if(now){ S.out=S.outTo; S.bar=n===2&&f.lines[1]==='H'?1:0 } },
    moving:()=>S.t<1, sail(){ S.outTo=1 },
    step(dt,clock,f,people,st){ if(S.t<1){ S.t=Math.min(1,S.t+dt/(4.2+Math.abs(S.to-S.from))); const k=S.t*S.t*(3-2*S.t); S.z=S.from+(S.to-S.from)*k } const L=S.z+.018*Math.sin(clock*.9), n=(f.lines||[]).length;
      S.out+=Math.sign(S.outTo-S.out)*Math.min(Math.abs(S.outTo-S.out),dt/7); const o=S.out*S.out*(3-2*S.out), away=o*24, bx=HOME[0]+away*.92, by=HOME[1]-Math.sin(Math.min(1,o*1.6)*Math.PI)*1.2, g0=FLOOR(by)+.04, fl=L-.20, afloat=Math.min(1,Math.max(0,(fl-g0)*4));
      boat.position.set(bx,by,Math.max(g0,fl)+afloat*.03*Math.sin(clock*1.7)); boat.rotation.set((1-afloat)*.30+afloat*.05*Math.sin(clock*1.3),afloat*.02*Math.sin(clock*1.1),lerp(-.22,0,Math.min(1,o*4))); boat.visible=S.out<.98; load.visible=f.lines?.[0]==='H'&&n>1||false;
      const wantBar=n===2&&f.lines[1]==='H'&&S.t>.55?1:0; S.bar+=Math.sign(wantBar-S.bar)*Math.min(Math.abs(wantBar-S.bar),dt/6); const b=1-Math.pow(1-S.bar,2.2); barge.visible=S.bar>.01; barge.position.set(5.6+(1-b)*18,1.55-(1-b)*2.2,L-.36+.02*Math.sin(clock*1.1)); barge.rotation.set(.015*Math.sin(clock*1.2),.01*Math.sin(clock*.8),Math.PI);
      const br=people.bram; seat.visible=pail.visible=!!br?.d; if(br?.d){ const z=br.z||0; seat.position.set(br.x+.0,br.y+.10,z); seat.rotation.z=-br.yaw; pail.position.set(br.x-.75,br.y-.12,z) } mort.visible=f.lines?.[0]==='L';
      const fe=people.fenn; if(fe&&S.out>.01&&S.out<.98){ fe.x=bx-.3; fe.y=by; fe.z=boat.position.z+.10; fe.yaw=Math.PI/2; fe.base=fe.yaw }
      this.boats[0].splice(0,5,boat.position.x,boat.position.y,boat.rotation.z,2.05,boat.visible?boat.position.z:-99); this.boats[1].splice(0,5,barge.position.x,barge.position.y,0,2.95,barge.visible?L:-99); return L } } };
