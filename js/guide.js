// WHAT AM I SUPPOSED TO DO? The opening cards, the goal under the picture, and where the coral marker points.

import {COINS} from './story.js';
const HOW={pic:'harbour',at:'22% 60%',h:'How to play',p:['Move with the stick, or the arrow keys. Tap the round coral button to talk, look and use things.','Your goal is always written under the picture. Follow the coral marker to get there.']};
export const OPENING=[
  {pic:'harbour',at:'73% 50%',h:'You are a courier',p:['You are bringing a tide table to a small harbour town. That is a book that says when the sea will rise and fall.','This one is blank.']},
  {pic:'loft',at:'50% 40%',h:'Time has stopped here',p:['It has been twenty to four in the afternoon for three days. The sun is stuck. The sea is stuck. Every clock says the same thing.']},
  {pic:'hall',at:'45% 40%',h:'Get the day moving again',p:['Find out who stopped time, and put it right. You will talk to people, find things and solve puzzles.','There are no fights, and you cannot lose.']},HOW];
export const DAY_OPENING=[
  {pic:'basin',at:'62% 50%',h:'You write the tides',p:['Whatever you write in the tide book, the sea does. You have one day and three lines: morning, noon and evening. Each is high water or low water.']},
  {pic:'market',at:'30% 60%',h:'Four people need you',p:['They all want different tides. Ask each one what they need, and say yes or no.','A broken promise hurts more than an honest no.']},
  {pic:'basin',at:'30% 50%',h:'Keep them happy',p:['Your goal is to please as many of the four as you can. The next morning you will see how you did.','The tide alone can only please two. For the others, look for ways to help them yourself.']},HOW];
// for somebody coming back to a saved game, or asking in the menu
export const recap=f=>f.day?DAY_OPENING:!f.done?OPENING:[!f.done2
  ?{pic:'harbour',at:'73% 50%',h:'The story so far',p:['You are a courier. You found the gear that had stopped time, and put it back. Now the day is moving again, and so is the sea.','The water is rising towards the town. Your job is to light the four street lamps, so people can find their way up to safety.']}
  :!f.done3?{pic:'slip',at:'80% 40%',h:'The story so far',p:['You are a courier with a book that tells the sea what to do. You wrote: low water, noon. The flood has stopped, for now.','Your job is to make those words come true. The machine that moves the tide is under the lighthouse.']}
  :{pic:'harbour',at:'73% 50%',h:'The story so far',p:['You restarted time, lit the street and opened the sea door. It is just after noon, and the water is going out.','That is the end of the story for now. You can keep exploring, or try the tide book from the title screen.']},HOW];

/* ---------- the way from room to room ---------- */
const DOORS={hall:{harbour:[-.12,-3.75]},harbour:{hall:[-16.7,5.05],loft:[13.05,4.35],market:[16.6,2.3]},loft:{harbour:[-.75,-.12]},market:{harbour:[-17.3,2.6],wenna:[-9.9,4.75],slip:[15.4,2.7]},wenna:{market:[.2,-.28]},slip:{market:[-9.35,-.6],tower:[8.4,2.75]},tower:{slip:[-1.9,.05],works:[0,.92]},works:{tower:[3.55,3.75]},basin:{}};
const way=(a,b)=>{ const from={[a]:null}, q=[a]; for(const r of q){ if(r===b){ let s=r; while(from[s]!==a) s=from[s]; return DOORS[a][s] } for(const n in DOORS[r]) if(!(n in from)){ from[n]=r; q.push(n) } } return null };

// coins still lying about that he can see and reach, nearest room first. The baker gives some away too
const money=g=>{ for(const r of ['market','harbour','wenna','hall']){ const at=(COINS[r]||[]).filter((c,i)=>!c.hidden&&!g.f['c:'+r+i]&&!(r==='market'&&((c.x>10.8&&!g.gear.boots)||(c.y>5.4&&!g.gear.lantern)))).map(c=>[c.x,c.y]); if(r==='market'&&!g.f.fenn) at.unshift('fenn'); if(at.length) return [r,at] } return ['market',['odile']] };
/* ---------- the goal: [short plain text, room, places]. A place is a person's name or [x, y, floor height] ---------- */
const LAMP={l1:[-10.95,3.9],l2:[6.0,3.85],l3:[-.2,9.9],l4:[14.9,3.6]};
const story=g=>{ const f=g.f, has=g.has;
  if(!f.done){
    if(!f.met) return ['Talk to the woman in grey, by the big brass machine.','hall',['keeper']];
    if(has('gear')) return ['You have the missing gear. Take it back to the machine in the hall.','hall',['keeper']];
    if(!f.bram) return ['Someone stole a gear from the machine, and time stopped. Ask the fisherman what he saw.','harbour',['bram']];
    if(!f.wenna) return ['The fisherman says he saw nothing. Ask the girl in the yellow coat.','harbour',['wenna']];
    if(!has('key')&&!f.unlocked) return ['The thief hid something under the blue boat. Look there.','harbour',[[6.35,2.4]]];
    if(!f.journal) return [f.unlocked?'Search the cottage attic. Start with the open book.':'Try the key in the cottage door.','loft',[[-2.0,1.75]]];
    return ['The gear is hidden in the attic, inside the only thing that still moves.','loft',[]] }
  const n=['l1','l2','l3','l4'].filter(k=>f[k]).length;
  if(!f.done2){
    if(!f.c2) return ['Time is moving again, but the sea is rising. Ask the old man on the harbour wall what to do.','harbour',['bram']];
    if(!f.oil) return ["Get lamp oil from Wenna. Her house has the coral door on Market street.",'wenna',['wenna']];
    if(n<4){ const can=Object.keys(LAMP).filter(k=>!f[k]&&(k!=='l3'||g.gear.lantern)&&(k!=='l4'||g.gear.boots)); if(can.length) return ['Light the street lamps, so people can walk to safety. '+n+' of 4 lit.','market',can.map(k=>LAMP[k])];
      const off=g.level()>=4?.8:1, need=[!g.gear.lantern&&!f.l3?['a lantern',Math.round(25*off)]:0,!g.gear.boots&&!f.l4?['sea boots',Math.round(30*off)]:0].filter(Boolean), list=need.map(a=>a[0]+' ('+a[1]+' coins)').join(' and ');
      if(g.coins>=Math.min(...need.map(a=>a[1]))) return ['The last lamps are hard to reach. Buy '+list+' from Odile. You have '+g.coins+' coins.','market',['odile']];
      const [room,at]=money(g); return ['Collect coins to buy '+list+' for the last lamps. You have '+g.coins+'.',room,at] }
    return ['All four lamps are lit. Talk to the woman in grey, standing on the water.','market',['keeper']] }
  if(f.done3) return ['The story is finished for now. Explore, or try the tide book from the title screen.','',[]];
  if(!f.c3) return ['You wrote “low water, noon”. Show the old keeper on the harbour wall.','harbour',['bram']];
  if(f.p3) return ['The sea door is unlocked. Talk to the woman in grey.','works',['keeper']];
  if(f.p2) return f.worksSeen?['Pour water between the tanks until the big one and the middle one hold exactly four each.','works',[[-2.05,.8],[0,.8],[2.0,.8]]]:['The hatch is open. Climb down to the tide machine.','works',[[0,.8]]];
  if(f.p1) return f.lampOn?['Turn the mirrors to bring the light down to the hatch. It must shine through the blue glass on the way.','tower',[[-3.0,1.85,6.8],[3.0,1.85,3.4],[-2.75,1.2,0],[2.75,1.2,0]]]:['Climb to the top of the lighthouse and light the great lamp.','tower',[[3.0,2.4,10.2]]];
  if(f.slipSeen) return !has('crank')&&!f.crankIn?['Use the winches to level all four pontoons, so you can cross. One winch is missing its handle: look around.','slip',[[-9.4,3.35],[-7.1,3.35],[-4.8,3.35]]]:['Turn the winches until all four pontoons are level, then cross to the lighthouse.','slip',[[-9.4,3.35],[-7.1,3.35],[-4.8,3.35]]];
  return ["Take Wenna's boat to the lighthouse. It is at the low end of Market street.",'slip',[[-7,1]]] };
const DESK=[-1.55,4.55];
const today=g=>{ const f=g.f, n=(f.lines||[]).length, c=[]; const left=[['pKeeper','bram'],['pFenn','fenn'],['pOdile','odile'],['pWenna','wenna']].filter(([k])=>!f[k]).map(a=>a[1]);
  if(f.over) return ['See how everyone feels about your day.','basin',['keeper']];
  if(!f.met) return ['Talk to the woman in grey, next to the desk.','basin',['keeper']];
  if(n===0) return left.length?['Ask the four people what they need. '+(4-left.length)+' of 4 asked.','basin',left]:['Write the morning tide at the desk: high or low. Your Book shows who wants what.','basin',[DESK]];
  if(f.box&&!f.boxGiven) c.push('wenna'); if(f.matches&&!f.lampLit) c.push([.3,4.4]);
  const low=f.lines[n-1]==='L';
  return [n===3?'It is evening. Help anyone you still can, then close the book at the desk.':(n===1?'It is morning, ':'It is noon, ')+(low?'and you can walk down to the sand.':'and the water is high.')+' Help who you can, then write the '+(n===1?'noon':'evening')+' tide.','basin',[...c,DESK]] };
export const goal=g=>(g.f.day?today:story)(g);
// what to point at from the room you are in: a list of names and [x, y, floor height]
export const targets=(g,room)=>{ const [,r,at]=goal(g); if(!r) return []; if(r===room) return at; const d=way(room,r); return d?[d]:[] };
