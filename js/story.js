// SLACK TIDE: the whole story lives in this file.
// g.say(name, line, line...)   shows lines one tap at a time ('' = narration)
// await g.ask([a, b])          shows choices and gives back 0, 1...
// g.f.something = 1            remembers something (saved automatically)
// g.give('gear') / g.has('gear') / g.take('gear')      the bag
// g.xp(20) insight, g.cash(10) coins, g.gear.boots = owned gear, g.shop() opens the shop
import * as P from './puzzles.js';
export const TITLE='Slack Tide';

// how people look and stand. arms: clasp, net, apron, hips, pole or nothing
export const CAST={
  keeper:{robe:1,arms:'clasp',size:1.03,eye:['#4a6f96','#b9d6ec'],brow:'#8f9aa8'},
  bram:{sit:1,arms:'net',eye:['#3d5f73','#8fb3c4'],brow:'#a9aca9'},
  wenna:{size:.77,head:1.2,eye:['#5a371f','#b07a45'],brow:'#38211b'},
  odile:{robe:1,arms:'apron',size:.97,eye:['#4c3a1c','#9a7a3e'],brow:'#2c1f1e'},
  fenn:{arms:'hips',size:1.02,eye:['#4a6a3a','#9dbb72'],brow:'#9a5527'}
};

// insight comes from looking, talking and lighting lamps. at = insight needed for that level
export const LEVELS=[{at:0,name:'Courier',text:''},{at:50,name:'Quick step',text:'you walk and run a little faster.'},{at:120,name:'Sharp eye',text:'you notice coins other people miss.'},{at:200,name:'Good name',text:'Odile gives you a fifth off.'},{at:300,name:'Tide reader',text:'you are quicker still.'}];

export const GEAR={
  boots:{name:'Sea boots',price:30,text:'Tall and tarred. You can wade into deep water.'},
  lantern:{name:'Hand lantern',price:25,text:'A light of your own, for dark places.'},
  glass:{name:'Spyglass',price:20,text:'Shows you coins that others walk past.'}
};

// coins on the ground. hidden ones need the spyglass or level 3
export const COINS={
  hall:[{x:-3.2,y:-1.2,n:5},{x:3.4,y:5.1,n:5}],
  harbour:[{x:-14.2,y:3.4,n:5},{x:-4.9,y:2.2,n:5},{x:2.6,y:2.0,n:5},{x:10.6,y:2.2,n:5},{x:-9.6,y:1.6,n:10,hidden:1}],
  market:[{x:-14.3,y:3.0,n:5},{x:-7.6,y:2.2,n:5},{x:-.2,y:3.2,n:5},{x:4.9,y:3.4,n:5},{x:8.4,y:2.8,n:5},{x:.5,y:8.6,n:10},{x:1.1,y:.6,n:10,hidden:1},{x:14.0,y:.6,n:10,hidden:1}],
  wenna:[{x:1.4,y:.35,n:5}],
  slip:[{x:-11.4,y:1.6,n:5},{x:10.4,y:1.2,n:10}],
  tower:[{x:.2,y:2.1,n:5},{x:3.4,y:2.9,z:3.4,n:5},{x:-3.4,y:2.9,z:6.8,n:10,hidden:1}],
  works:[{x:3.6,y:.4,n:10}]
};

const LAMPS=['l1','l2','l3','l4'], lit=g=>LAMPS.filter(k=>g.f[k]).length;

export const ITEMS={
  table:{name:"Next year's tide table",text:g=>g.f.done3?'Low water, noon. It was.':g.f.done2?'Low water, noon. In your handwriting. In everyone\'s.':g.f.c2?'Your name. Under it: lights the street before the water comes.':g.f.done?'The first page has filled in. Your name is on it.':'You carried it here from the printer. Every page is blank.'},
  key:{name:'Cottage key',text:()=>'Cold iron. It was hidden under the blue boat.'},
  page:{name:'Torn page',text:()=>'“High water at dawn.” The line for low water is empty.'},
  gear:{name:'Small brass gear',text:()=>'Warm to the touch, as if it has only just stopped turning.'},
  oil:{name:'Lamp oil and matches',text:g=>'From Wenna. Enough for four street lamps. '+lit(g)+' lit so far.'},
  crank:{name:'Iron handle',text:g=>g.f.crankIn?'It fitted the third winch. The square end looks as if it would fit other things too.':'Square at one end. It was behind the crates on the slipway.'},
  loaf:{name:"Fenn's loaf",text:()=>'Three days old, and ten minutes out of the oven.'}
};

export const goal=g=>g.f.done3?'Chapter three is finished. The tide is going out, and it is just after noon.'
  :g.f.p3?'Talk to the woman in grey in the tide works.'
  :g.f.worksSeen?'Leave four in the big tank and four in the middle one.'
  :g.f.p2?'The hatch in the lighthouse floor is open. Climb down.'
  :g.f.lampOn?'Bring the light down the tower to the hatch in the floor. It has to arrive blue.'
  :g.f.towerSeen?'Climb the lighthouse and light the great lamp.'
  :g.f.p1?'The pontoons are level. Cross to the lighthouse.'
  :g.f.slipSeen?'Bring all four pontoons level with the stage, then cross to the lighthouse.'
  :g.f.c3?"Take Wenna's boat from the low end of the market street."
  :g.f.done2?'You promised low water at noon. Show the keeper on the harbour wall what you wrote.'
  :lit(g)===4?'Someone is standing on the water at the low end of the market street.'
  :g.f.oil?'Light the four street lamps. '+lit(g)+' of 4 lit.'+(!g.gear.lantern||!g.gear.boots?' Odile sells what you need for the hard ones.':'')
  :g.f.c2?"Find Wenna's house: the coral door on the market street, past the cottage."
  :g.f.done?'Find the real keeper on the harbour wall.'
  :g.has('gear')?'Decide what to do with the gear. It belongs in the orrery.'
  :g.f.journal?'Find the only thing in the room that moves.'
  :g.has('key')?'Try the key in the cottage door, at the far end of the wall.'
  :g.f.wenna?'Look under the blue boat.'
  :g.f.bram?'The fisherman says he saw nothing. Ask someone else.'
  :g.f.met?'Ask about the missing gear on the harbour wall.'
  :'Talk to the woman by the orrery.';

export const PLACES={hall:'The orrery hall',harbour:'The harbour wall',loft:'The cottage attic',market:'Market street',wenna:"Wenna's house",slip:'The slipway',tower:'The lighthouse',works:'The tide works'};

// rooms to get ready while you are in one
export const NEAR={hall:['harbour'],harbour:['hall','loft','market'],loft:['harbour'],market:['harbour','wenna','slip'],wenna:['market'],slip:['market','tower'],tower:['slip','works'],works:['tower']};

// hints for whichever puzzle you are on: a nudge, then the idea, then the exact next move
const times=n=>n===1?'once':n===2?'twice':n+' times', MNAME=['the mirror on the top landing','the mirror on the first landing','the left mirror on the ground floor','the right mirror on the ground floor'];
export const hints=g=>{ const f=g.f; if(!f.c3||f.done3) return [];
  if(f.worksSeen&&!f.p3){ const way=P.nextPour(f.tank||P.TANK0), [a,b]=way[0]; return ['The small tank is a measuring cup. It holds three, so it can take exactly three out of a fuller tank.','You need one of the tanks to end up with a single part left in it. Fill the middle tank, then use the small one to take three out, twice.','Pour the '+P.TNAME[a]+' tank into the '+P.TNAME[b]+' tank. After that, '+(way.length-1||'no')+' more to go.'] }
  if(f.p2) return [];
  if(f.towerSeen){ if(!f.lampOn) return ['The hatch wants light. The biggest light in town is at the top of the stairs.',"Wenna's tin is not quite empty."];
    const m=f.mir||P.MIR0, want=[2,3,2,2], k=m.findIndex((v,i)=>v!==want[i]), n=((want[k]-m[k])%4+4)%4; return ['Follow the beam from the lamp and see where it stops. That is the mirror to turn next.','White light only warms the hatch. The light has to go through the blue glass first, and that means using both mirrors on the ground floor.','Turn '+MNAME[k]+' '+times(n)+'.'+(k===2&&!f.crank2?' It needs the iron handle.':'')] }
  if(f.slipSeen&&!f.p1){ const n=P.turnsLeft(f.pon||P.PON0), w=['first','second','third'].map((q,i)=>n[i]?'the '+q+' winch '+times(n[i]):'').filter(Boolean); return [...(g.has('crank')||f.crankIn?[]:['The third winch has no handle. Somebody tidy would have put it somewhere dry, behind something.']),'Only the first winch moves the coral pontoon, and only the third moves the cream one. Get the ends right and let the middle go wrong for a while.','From where it stands now: turn '+w.join(', then ')+'.'] }
  return [] };

export const intro=async g=>{
  await g.say('','You set out three days ago to deliver a book.','It was twenty to four when you left.','It is twenty to four now.');
};

const ending=async g=>{
  g.take('gear');
  await g.say('','The gear drops into place with a small, exact click.');
  g.orrery(7); await g.wait(900);
  await g.say('','The little moon shudders, then swings round.');
  await g.dusk(1,5200);
  await g.say('','The patch of sunlight thins, slides off the rug and goes out.','Far below, a bell rings for high water.');
  g.f.done=1; g.refresh(); g.orrery(2);
  await g.say('','When you look round, the woman in grey has gone.','Something moves in your bag. The first page of the tide table is filling with ink.','It isn\'t a tide. It\'s your name.');
  g.xp(40); await g.finale('End of chapter one','The tide is moving. Someone on the harbour wall will want to talk.','On to chapter two');
};

const lamp=(id,text,also)=>({quiet:1,label:g=>g.f[id]?'Look':g.has('oil')?'Light':'Look',async run(g){
  if(g.f[id]) return g.say('','It burns steadily. The moths have found it already.');
  if(!g.has('oil')) return g.say('','An iron street lamp. The glass is clean, but there is no oil in it.');
  g.f[id]=1; await g.wait(900); await g.say('',text); g.xp(20);
  if(lit(g)===4){ await g.wait(500); await g.say('','That is all four. Doors open along the street, and people come out carrying blankets, cats and clocks.','They walk up towards the hall, from one light to the next.','Down at the low end, someone is standing on the water.'); g.refresh() }
},...also});

const ending2=async g=>{
  const me='Woman in grey';
  await g.say('','You rest the tide table on your knee and find the empty line.','You write: low water, noon.');
  await g.say(me,"That isn't a forecast. That's a promise.");
  await g.say('','The water reaches the second lamp post, and stops.');
  await g.say(me,"Then I'll see you at noon.");
  g.f.done2=1; g.refresh();
  await g.say('','She walks out along the lamplight, and her hem stays dry.','You look at the line you wrote, and at the one above it, the one that wrote itself.',"It's the same handwriting.",'It is the same handwriting in every table on the shelves of the hall.');
  g.xp(60); await g.finale('End of chapter two','The water has stopped, for now. Noon is a long way off.','Keep exploring');
};

// who stands where. when() decides if they are there at all.
export const PEOPLE={
  hall:[{who:'keeper',x:-.95,y:7.3,yaw:.1,when:g=>!g.f.done,label:'Talk',async talk(g){
    const me=g.f.portrait?'Woman in grey':'The keeper';
    if(!g.f.met){
      await g.say(me,"You must be the courier. You made good time. Everyone does, lately.","You've brought next year's tide table. Go on, open it.");
      await g.say('','You open it. Every page is blank.');
      await g.say(me,"The printer didn't make a mistake. There is no next year. There isn't a tomorrow, either.","Look at the sun on the floor. That patch hasn't moved in three days.","This orrery keeps time for the whole coast. Someone took the gear that drives its little moon, and the day stopped where it stood.");
      if(await g.ask(['Who took it?','What do you need me to do?'])===0) await g.say(me,'Someone who knew exactly which gear to pull.');
      await g.say(me,"I can't leave the machine. Ask on the harbour wall. Follow the rug down and out.");
      g.f.met=1; return;
    }
    if(!g.has('gear')){
      if(!g.f.portrait) return g.say(me,'The harbour wall is back down the rug. Someone there saw something.');
      if(await g.ask(['Who are you?','Never mind'])===0) await g.say(me,"The one who's been waiting. Bring me the gear and I'll tell you properly.");
      return;
    }
    await g.say(me,'You found it. I can hear it from here.');
    for(;;){
      const o=[['Put the gear back','put'],...(g.f.portrait?[["You're not the keeper",'who']]:[]),...(g.has('page')?[['What comes after high water?','sea']]:[]),['Not yet','no']];
      const pick=o[await g.ask(o.map(a=>a[0]))][1];
      if(pick==='who') await g.say(me,"No. He's sitting on a crate, mending a net that isn't torn.","I'm what he stopped. I was due tomorrow.");
      if(pick==='sea') await g.say(me,'He read one page and took fright. He never turned it over.',"Yes, the sea comes in. It always has. But nobody on this coast will be a day older until that moon moves.");
      if(pick==='no') return g.say(me,"Take your time. There's plenty of it.");
      if(pick==='put') return ending(g);
    }
  }}],
  harbour:[
    {who:'bram',x:.05,y:3.56,yaw:.25,r:1.55,label:'Talk',async talk(g){
      const me=g.f.portrait?'The real keeper':'Fisherman';
      if(g.f.done3) return g.say('The keeper','Look at it go. Forty years I read about that, and never once stood here to watch.',"I came to this town with a book under my arm, you know. I'd forgotten that. You could still make out my name?");
      if(g.f.c3) return g.say('The keeper',"The lighthouse. Wenna's boat is at the low end of the market street. She rows. Don't argue about it.");
      if(g.f.done2){ const k='The keeper';
        await g.say(k,'She came by. The woman in grey. She said good evening, like a neighbour.');
        await g.say('','You show him the line you wrote. Low water, noon.');
        await g.say(k,"Well. That's the easy half.","A line in the book is only ink until somebody opens the sluice. The tide works are under the lighthouse. I was told to go down there every year, and every year I found a reason not to.");
        if(await g.ask(['How do I get across?','Why is it all in the same handwriting?'])===1) await g.say(k,"You noticed that. I noticed it too, once. The answer's on the wall down there. I'd rather you read it than heard it from me.");
        await g.say(k,"Wenna has her gran's boat, tied up at the low end of the market street. You've got until noon. So has everyone.");
        g.f.c3=1; g.refresh(); return g.xp(20);
      }
      if(lit(g)===4) return g.say('The keeper',"I can see the street from here. I haven't seen it lit end to end since I was a boy.");
      if(g.f.c2) return g.say('The keeper','Market street. Past the cottage and round the light. Mind the low end.');
      if(g.f.done){ const k='The keeper';
        await g.say(k,"There. Hear that? The water's moving.","First step's gone under already. For forty years I've known what the next day would do. Tonight I don't.");
        await g.say('','Your bag shifts. In the tide table, a second line has inked itself in under your name.','It says: lights the street before the water comes.');
        await g.say(k,"That book used to tell the sea what to do. Now it's telling you.");
        if(await g.ask(['Which street?','Why me?'])===1) await g.say(k,"You put the gear back. And it's your name.");
        await g.say(k,"The market street, past the cottage. It's low ground. If the lamps are lit, people can find their way up to the hall.","Wenna has the oil. She's gone home. Coral door.");
        g.f.c2=1; g.refresh(); return g.xp(20);
      }
      if(g.f.portrait){
        if(g.f.told) await g.say(me,'Go on. Ask.');
        else await g.say(me,"So you've seen what's on my wall.","I lied. I'm the keeper. Forty years. The tables were never a forecast. The sea does what the orrery says.","Tomorrow's page had a high water, and no low water after it. So I took the gear out.");
        g.f.told=1;
        const c=await g.ask(['Who is the woman in the hall?','Should I put it back?']);
        if(c===0) await g.say(me,"I don't know. I locked that door behind me. She was standing there the next morning.");
        else await g.say(me,"If you do, the tide comes in. If you don't, that girl never lights a lamp.","I've had one long afternoon to think about it, and I still can't tell you.");
        return;
      }
      if(g.has('key')){ await g.say(me,"That's not your key."); return g.say('','He says it to the net, not to you.') }
      if(g.f.bram&&g.f.wenna){
        if(await g.ask(['The lamplighter saw you on the steps','What have you caught today?'])===0) await g.say(me,"She's a child. She sees all sorts.");
        else await g.say(me,"Nothing. The water isn't moving.");
        return g.say('',"He doesn't look at the blue boat. He works quite hard at it.");
      }
      if(g.f.bram) return g.say(me,"I told you. I've never been up there.");
      await g.say(me,'Afternoon. Still.');
      if(await g.ask(["I'm looking for a missing gear",'What are you mending?'])===1) await g.say(me,'This net. Same knot since the light stuck.');
      await g.say(me,"Gears? I fish. I've never set foot in that place up the steps.","And no, I didn't see anyone come out of it.");
      g.f.bram=1;
    }},
    {who:'wenna',x:9.0,y:3.35,yaw:-.25,label:'Talk',when:g=>!g.f.c2,async talk(g){
      const me='Wenna';
      if(g.f.done) return g.say(me,"Look! All four lit. And Pascal's gone home.");
      if(g.has('gear')) return g.say(me,"Is it going to get dark now? Good. I've got four lamps and a full tin of matches.");
      if(g.has('key')) return g.say(me,"That's the cottage key! He never lets anyone in there.");
      if(g.f.wenna) return g.say(me,'The blue one, upside down. Just past the net.');
      await g.say(me,"I'm meant to light the lamps at dusk. There hasn't been a dusk.","Even the gulls are stuck. I've named them. The big one is Pascal.");
      if(await g.ask(['Did you see who took the gear?',"You've been out here three days?"])===1) await g.say(me,"It's only been one afternoon. It's just been a long one.");
      await g.say(me,'I was up the ladder when the light stopped. A man came down the observatory steps with something wrapped in his cap.','He went into the cottage. Then he came out, pushed something under the blue boat and sat down to mend a net.');
      g.f.wenna=1;
    }}],
  loft:[],
  market:[
    {who:'fenn',x:-12.7,y:3.85,yaw:.2,label:'Talk',when:g=>lit(g)<4,async talk(g){
      const me='Fenn the baker';
      if(!g.f.fenn){
        await g.say(me,"We're shut. No. We're open. I don't know what we are.",'Three days I baked the same loaf. Every time I took it out, it was twenty to four.');
        if(await g.ask(['The water is coming. You need to go up','Is the loaf any good?'])===1){ await g.say(me,"It's the best I ever made. I've had practice. Go on, have it."); await g.give('loaf') }
        await g.say(me,"I'd go up to the hall, but I can't see my own step out there. Light the street and I'll go.","Here. The day's takings. I was never going to get them to the bank.");
        g.f.fenn=1; return g.cash(10);
      }
      return g.say(me,lit(g)>1?'Look at that. I can nearly read my own sign.':"I'll go when I can see where I'm putting my feet.");
    }},
    {who:'odile',x:-3.0,y:3.45,yaw:.1,r:1.5,label:'Talk',async talk(g){
      const me='Odile';
      if(!g.f.odile){ await g.say(me,"Odile's. Rope, oil, boots, and no credit."); g.f.odile=1 }
      for(;;){
        const c=await g.ask(['Show me what you sell','Does it flood here often?',lit(g)===4?'Are you going up to the hall?':'Goodbye']);
        if(c===0) await g.shop();
        else if(c===1) await g.say(me,'Never. Not once.','And my mother sold sea boots off this counter, and so did hers. You think about that.');
        else return g.f.done3?g.say(me,'Low water and no warning. Now everyone will want buckets.'):lit(g)===4?g.say(me,'Stock goes up, counter stays. It floats. Ask my grandmother.'):undefined;
      }
    }},
    {who:'keeper',x:13.5,y:2.1,z:-.19,yaw:-.7,r:1.7,label:'Talk',when:g=>lit(g)===4&&!g.f.done2,async talk(g){
      const me='Woman in grey'; let asked=g.f.askedSea;
      await g.say(me,...(g.f.grey2?['Still here. Good.']:['Good evening, courier.','You lit it so that they could leave. I wanted it lit so I could see who would stay.'])); g.f.grey2=1;
      for(;;){
        const o=[...(asked?[['Write in the low water line','write']]:[]),['Who are you?','who'],['Will the water go out again?','sea'],...(g.f.mark?[["There's a mark on Wenna's wall for next June",'june']]:[]),['Not yet','no']];
        const k=o[await g.ask(o.map(a=>a[0]))][1];
        if(k==='who') await g.say(me,"You've met me every morning of your life. You've just never had to wait for me before.");
        if(k==='sea'){ await g.say(me,'The line for low water is empty. The old man thought that meant never.','It only means nobody has written it yet.'); asked=g.f.askedSea=1 }
        if(k==='june') await g.say(me,"Then somebody believes in June. That's usually how it gets here.");
        if(k==='no') return g.say(me,"I can wait. It's you who can't.");
        if(k==='write') return ending2(g);
      }
    }}],
  slip:[{who:'wenna',x:-8.25,y:.25,yaw:.35,label:'Talk',when:g=>!g.f.done3,async talk(g){
      const me='Wenna';
      if(!g.f.slipW){ g.f.slipW=1;
        await g.say(me,"That's the lighthouse. Nobody's lived in it since before Gran.","The bridge is those four floats. They go up and down on the winches. When I was six I got them all level by accident, and I've never managed it again.");
        if(await g.ask(['How do the winches work?','Are you coming across?'])===1) await g.say(me,"Somebody has to mind the boat. It's a very easily upset boat.");
        await g.say(me,"Look at the boards. Two colours each. That's the two floats it pulls. Up a step, up a step, and then plop."); return;
      }
      if(g.f.p3) return g.say(me,"Something's humming under the water. The boat likes it.");
      if(g.f.p1) return g.say(me,"They're all level! Don't touch anything. Don't even look at the winches.");
      if(!g.has('crank')&&!g.f.crankIn) return g.say(me,"The handle's off the third one. Gran used to hide it so I wouldn't play with it. Behind something, she said, which isn't much help.");
      const p=g.f.pon||P.PON0; return p[0]===1&&p[3]===1?g.say(me,"The two on the ends are right! Now it's only the middle ones."):g.say(me,"I always start with the middle ones because they look nearly right. Then the ends go wrong. Every time.");
    }}],
  tower:[],
  works:[{who:'keeper',x:-3.0,y:-.1,yaw:.55,r:1.6,label:'Talk',when:g=>g.f.p3&&!g.f.done3,talk:g=>works(g)}],
  wenna:[{who:'wenna',x:-1.75,y:1.55,yaw:.35,label:'Talk',when:g=>!g.f.c3||g.f.done3,async talk(g){
      const me='Wenna';
      if(g.f.done3) return g.say(me,"I was asleep. In my boots. Did I miss it? Is it June?");
      if(g.f.done2) return g.say(me,"It stopped! I watched from the window. It got to the second lamp and just stopped.","I'm still going to sleep in my boots.");
      if(lit(g)===4) return g.say(me,"All four! I counted from the window. I'll put my coat on. I already have my coat on.");
      if(g.f.oil){
        if(g.f.mark&&!g.f.markW){ g.f.markW=1; await g.say(me,"The top mark? Gran drew it. She said that's how tall I'll be next June.","I measured this morning. I'm four marks off, but she's never been wrong about a height."); return g.xp(15) }
        return g.say(me,"One's in the passage, and you'll want a light of your own. One's at the low end, and you'll want boots.",'Odile sells both. Say I sent you. It won\'t help, but say it.');
      }
      await g.say(me,"You found it! Wipe your feet. Or don't. It's all going to get wet.");
      if(await g.ask(['I need oil for the street lamps','Where is your gran?'])===1) await g.say(me,"Up at the hall already, with the neighbours. I said I'd come when the lamps were done.");
      await g.say(me,'Gran says a lamp is only a promise that somebody is coming back.','There are four on the street. Two are easy.');
      await g.give('oil');
      await g.say(me,"One's in the passage, and you'll want a light of your own. One's at the low end, and you'll want boots. Odile sells both.");
      g.f.oil=1; g.xp(20);
    }}]
};

// things to look at. see = the point he looks at (x, y, height), touch = he reaches a hand out.
const winch=i=>({x:P1X[i],y:3.35,r:.95,see:[P1X[i]-.4,4.2,.95],touch:g=>!g.f.p1&&(i<2||g.has('crank')||g.f.crankIn),quiet:1,label:g=>g.f.p1||i===2&&!g.f.crankIn&&!g.has('crank')?'Look':'Turn',async run(g){
  if(g.f.p1) return g.say('','The pins have dropped. This winch is not going anywhere, and neither are the pontoons.');
  if(i===2&&!g.f.crankIn){ if(!g.has('crank')) return g.say('','This winch has no handle. There is only a square iron peg where it should go.'); await g.say('','The iron handle slides onto the peg as if it had never been away.'); g.f.crankIn=1; await g.wait(500) }
  if(!g.f.winched){ g.f.winched=1; await g.say('',"Two colours are painted on the board: "+P.WINCH[i].map(k=>P.NAMES[k]).join(' and ')+". You put your weight on the handle.") }
  g.look(.4,2.6,.6); g.puz.turnWinch(i); await g.wait(450); g.f.pon=P.pull(g.f.pon||P.PON0,i); await g.wait(1250);
  if(P.level_(g.f.pon)){ g.f.p1=1; await g.say('','Four pontoons, one flat road. Under the water, four pins drop home, one after another.','The way to the lighthouse is open.'); g.xp(40); g.refresh() }
  g.look();
}}), P1X=[-9.4,-7.1,-4.8];
const mirror=(i,x,y,z)=>({x,y,z,r:.85,see:P.MIR[i],touch:g=>!g.f.p2,quiet:1,label:g=>g.f.p2?'Look':'Turn',async run(g){
  if(g.f.p2) return g.say('','It is pointing exactly where it should. You leave it alone.');
  if(i===2&&!g.f.crank2){ if(!g.has('crank')) return g.say('',"This mirror won't move. There is a square iron peg where its handle should be. You have seen a handle that would fit, back at the winches."); await g.say('','No handle, just a square iron peg. The one from the winch fits this too.'); g.f.crank2=1 }
  const was=g.f.mir||P.MIR0; g.f.mir=was.map((v,k)=>k===i?(v+1)%4:v); const T=P.trace(g.f.mir), at=T.segs.at(-1).b;
  if(!g.f.lampOn){ await g.wait(700); if(!g.f.mirDark){ g.f.mirDark=1; await g.say('','The mirror clicks round to a new position. There are four. With no light to throw, it shows you only yourself.') } return }
  const own=P.trace(g.f.mir).segs.some(s=>s.a===P.MIR[i]); await g.wait(350); if(own) g.look(at[0]*.5+0,at[1],Math.max(1.2,(at[2]+P.MIR[i][2])/2)); await g.wait(own?1500:500);
  if(T.end==='blue'){ g.f.p2=1; g.look(0,.9,1.0); await g.say('','The light goes into the glass white and comes out blue.','The eye in the hatch takes a long look at it. Then the lid lifts.'); g.xp(40); g.refresh() }
  else if(T.end==='white'&&!g.f.white){ g.f.white=1; await g.say('','The eye in the hatch glows, warm and white. Then it seems to lose interest.') }
  g.look();
}});
const tank=i=>({x:P3X[i],y:.80,r:.95,see:[P3X[i],1.37,.9],touch:g=>!g.f.p3,quiet:1,label:g=>g.f.p3?'Look':'Pour',async run(g){
  if(g.f.p3) return g.say('','Four and four. The wheel is locked, and slightly warm.');
  const t=g.f.tank||P.TANK0, o=[0,1,2].filter(k=>k!==i&&t[i]&&t[k]<P.CAP[k]).map(k=>['Pour into the '+P.TNAME[k]+' tank ('+t[k]+' of '+P.CAP[k]+')',k]);
  const start=String(t)===String(P.TANK0); if(!o.length) return g.say('',t[i]?'There is nowhere for it to go. The other tanks are full.':'The '+P.TNAME[i]+' tank is empty.');
  if(!g.f.poured){ g.f.poured=1; await g.say('','Water runs from one tank to another until the first is empty or the second is full. There is no stopping halfway.') }
  const k=(o[await g.ask([...o.map(a=>a[0]),...(start?[]:['Put it all back in the big tank']),'Leave it'])]||[])[1]; if(k==null){ if(!start&&g.pick===o.length){ g.look(0,2.2,1.6); g.f.tank=[...P.TANK0]; g.puz.turnWheel(i,0); await g.wait(1300); g.look() } return }
  g.look(0,2.2,1.6); g.puz.turnWheel(i,k); await g.wait(300); g.f.tank=P.pour(t,i,k); await g.wait(1400);
  if(P.even(g.f.tank)){ g.f.p3=1; await g.say('','Four, and four, and nothing in the small one.','The pipes stop knocking. Somewhere behind the great round door, a bolt the size of a tree slides back.','You are not alone down here.'); g.xp(50); g.refresh() }
  g.look();
}}), P3X=[-2.05,0,2.0];
const works=async g=>{ const me='Woman in grey';
  await g.say(me,...(g.f.grey3?['Still a few minutes in hand.']:["You're early. People usually are, for me.",'I have stood behind that door since the old man took his gear out. It is a very dull door.'])); g.f.grey3=1;
  for(;;){
    const o=[...(g.f.names?[['Sign the wall and open the door','open']]:[]),['Whose names are these?','names'],['What happens at noon?','noon'],['Not yet','no']], k=o[await g.ask(o.map(a=>a[0]))][1];
    if(k==='names'){ await g.say(me,'Couriers. One for every year. Somebody always brings the blank book, and somebody always has to write in it.'); await g.say('','You look along the rows. Row after row of names, all different, and all in your handwriting.','Forty from the end, cut a little deeper than the rest, is the name of the old man on the harbour wall.'); await g.say(me,"It isn't yours, you know. It's nobody's. It is only what a hand looks like when it means it.",'His stopped looking like that. He began writing down what he was afraid of instead.'); g.f.names=1 }
    if(k==='noon') await g.say(me,'The water goes out. The day goes on. You get older, all of you, by exactly the right amount.','And I arrive. I have been trying to for days.');
    if(k==='no') return g.say(me,'Then I will wait. But I am told the bakery opens at one.');
    if(k==='open') return ending3(g);
  } };
const ending3=async g=>{ const me='Woman in grey';
  await g.say('','There is one space left at the end of the last row. You cut your name into it.','It is the same handwriting. This time that seems right.');
  g.puz.turnWheel(0,1); g.puz.turnWheel(1,0); await g.say('','You put both hands on the wheel. The round door rolls aside, and the whole sea leans in, thinks about it, and starts to go down.');
  await g.say(me,'There. Noon.','Good morning, courier. I am sorry I am late.');
  g.f.done3=1; await g.go('harbour',-1.6,2.7,.4); g.refresh();
  await g.say('','You come out into sunlight. It has moved. It is still moving.','Below the wall, a step appears that nobody has seen for a week. Then another one.');
  await g.say('The keeper',"Low water. At noon. Would you look at that.");
  await g.say('','You open the tide table to see it written down. Tomorrow is already filled in.','Underneath your name, on the line for next year, somebody has started writing in crayon.');
  g.xp(60); await g.finale('End of chapter three','Low water, noon. It was.','Keep exploring') };

export const THINGS={
  hall:[
    {x:.75,y:7.3,r:1.05,see:[0,8.75,2.6],touch:g=>g.has('gear'),label:g=>g.has('gear')?'Use':'Look',async run(g){
      if(g.f.done) return g.say('','The little moon goes round as if it had never stopped.');
      if(!g.has('gear')) return g.say('','A brass orrery, still turning. Only the smallest moon has stopped.');
      await g.say('','There is an empty axle under the little moon. The gear would fit.');
      if(await g.ask(['Put the gear back','Not yet'])===0) await ending(g);
    }},
    {x:2.75,y:-.9,r:1.5,see:[2.75,-.9,1.15],label:'Look',run:g=>g.say('','A globe. None of these coastlines match any map you know.')},
    {x:0,y:3.15,r:.8,see:[1.6,3.1,-.1],label:'Look',run:g=>g.say('',"Spring water, not the sea. It's the only thing here still going somewhere.")},
    {x:-4.4,y:9.5,r:2.6,see:[-4.4,10.2,2.0],label:'Look',run:g=>g.say('',g.f.done?'The last tide table is thicker than it was.':'Every book is a tide table. The last one ends tomorrow.')},
    {x:4.4,y:9.5,r:2.6,see:[4.4,10.2,2.0],label:'Look',run:g=>g.say('','Star charts. Someone has pencilled in a small moon and drawn a ring round it.')}],
  harbour:[
    {x:6.35,y:2.75,r:1.5,see:[6.35,3.3,.55],touch:g=>g.f.wenna&&!g.has('key'),label:'Look',async run(g){
      if(g.has('key')||g.f.unlocked) return g.say('','Nothing else under there but a crab, holding very still.');
      if(!g.f.wenna) return g.say('','An upturned boat. The blue paint is still wet. It has been drying for three days.');
      await g.say('','You reach under the hull. Your fingers find cold iron.'); await g.give('key');
    }},
    {x:13.05,y:4.35,r:.85,see:[13.35,4.7,1.08],touch:true,label:g=>g.has('key')?'Open':'Look',async run(g){
      if(!g.has('key')) return g.say('','Locked. There is a small brass orrery on the door, the same as the one in the hall.');
      if(!g.f.unlocked){ g.f.unlocked=1; await g.say('','The key turns easily. This lock was used not long ago.') }
      return g.go('loft',-.7,.75,Math.PI*.9);
    }},
    {x:-8.8,y:3.5,r:1.4,see:[-8.8,4.6,1.0],label:'Look',run:g=>g.say('',g.f.done?'The ice is starting to melt.':'Fresh fish on ice. The ice has not melted.')},
    {x:-2.4,y:5.3,r:1.2,see:[-2.4,16,0],label:'Look',run:g=>g.say('',g.f.done?'The tide is coming in, quickly and without any fuss.':'The sea is flat as a plate. No waves, no sound. You can see every boat twice.')}],
  loft:[
    {x:-.5,y:4.15,r:.75,see:[-.5,4.5,1.52],label:'Look',async run(g){
      await g.say('','An oil portrait. Grey beard, sea-blue coat, the orrery behind him.','The plate on the frame says THE KEEPER.',g.f.portrait?'The fisherman, forty years younger in the eyes.':"It's the fisherman."); g.f.portrait=1;
    }},
    {x:.38,y:4.0,r:.72,see:[.38,4.3,1.0],touch:g=>!g.has('gear')&&!g.f.done,label:g=>g.has('gear')||g.f.done?'Look':'Open',async run(g){
      if(g.has('gear')||g.f.done) return g.say('',g.f.done?'It is ticking again. They all are.':'Twelve clocks, all stopped at twenty to four. This one too, now.');
      await g.say('','Twelve clocks, and every one says twenty to four. But the pendulum in this one is swinging.');
      if(await g.ask(['Open the case','Leave it'])===1) return;
      await g.say('','Behind the pendulum, wrapped in a cap, is a small brass gear. As you lift it out, the pendulum stops.'); await g.give('gear');
    }},
    {x:-2.0,y:1.75,r:.95,see:[-2.42,2.4,.84],touch:true,label:'Read',async run(g){
      await g.say('','A journal, open at the last entry.');
      await g.say('Journal','“The sea does not set the orrery. The orrery sets the sea.”','“Tomorrow: high water. And no low water after it. I have checked it nine times.”','“So I have stopped the little moon. Better one long afternoon than no town.”','“The gear is with the only thing in this room that still moves.”');
      g.f.journal=1; if(!g.has('page')) { await g.say('','A loose page is tucked inside.'); await g.give('page') }
    }},
    {x:1.25,y:3.95,r:.6,see:[1.28,4.4,1.2],label:'Look',run:g=>g.say('','A sea-blue coat on a hook. Salt on the cuffs, brass dust in the pockets.')},
    {x:1.75,y:2.4,r:.7,see:[2.4,3.0,.5],label:'Look',run:g=>g.say('',"The bed is made. Nobody has slept in it for three days. Nobody has slept anywhere.")}],
  market:[
    {x:15.4,y:2.7,r:1.0,see:[16,1.5,.1],label:g=>g.f.c3?'Get in':'Look',async run(g){
      if(!g.f.c3) return g.say('',"A rowing boat, tied up short. The knot is a child's knot, and very good.");
      if(!g.f.rowed){ g.f.rowed=1; await g.say('Wenna',"Sit in the middle. No, the other middle."); await g.say('','She rows the way she does everything, as if somebody had told her she was too small.') }
      g.f.slipSeen=1; return g.go('slip',-7.0,.5,Math.PI*.8);
    }},
    {x:-10.95,y:3.9,r:.9,see:[-10.95,4.55,2.9],touch:g=>g.has('oil')&&!g.f.l1,...lamp('l1','The wick catches first time. Behind you, somebody opens a shutter to look.')},
    {x:6.0,y:3.85,r:.95,see:[6.0,4.5,2.9],touch:g=>g.has('oil')&&!g.f.l2,...lamp('l2','The light runs along the wet stones as far as the fountain.')},
    {x:-.2,y:9.9,r:1.2,see:[-.2,10.7,2.9],touch:g=>g.has('oil')&&!g.f.l3,...lamp('l3','The whole yard comes up gold. It was only crates, after all.')},
    {x:14.9,y:3.6,r:1.0,see:[14.9,4.3,2.4],touch:g=>g.has('oil')&&!g.f.l4,...lamp('l4','The light goes out across the water, further than a lamp should reach.')},
    {x:-9.9,y:4.75,r:.8,see:[-9.7,5.4,1.1],touch:true,quiet:1,label:'Enter',run:g=>g.go('wenna',.15,.62,Math.PI*1.05)},
    {x:2.7,y:1.5,r:1.95,see:[2.7,1.5,1.6],label:'Look',run:g=>g.say('','A stone fountain with a little orrery on top. Its smallest moon is missing. It looks as if it always was.')},
    {x:-14.4,y:2.3,r:.9,see:[-14.4,1.3,.8],label:'Look',run:g=>g.say('','Oranges and apples, three days fresh.')},
    {x:9.3,y:4.75,r:.85,see:[9.3,5.4,1.4],label:'Look',run:g=>g.say('','The Low Tide. Closed, says the sign. Then, underneath, in chalk: gone up.')},
    {x:2.5,y:4.8,r:.7,see:[2.5,5.4,1.4],label:'Look',run:g=>g.say('',"No answer. There's a clock ticking inside, a little fast, as if it is trying to catch up.")}],
  wenna:[
    {x:1.75,y:3.0,r:.62,see:[2.85,3.0,1.45],label:'Look',async run(g){
      await g.say('','Pencil marks climb the post, each with a date. Wenna, five. Wenna, six. Wenna, seven.','The highest one has a ribbon. It is taller than she is.','The date beside it is next June.'); if(!g.f.mark){ g.f.mark=1; g.xp(15) } }},
    {x:1.6,y:1.5,r:.62,see:[2.98,1.7,1.7],label:'Look',run:g=>g.say('','Crayon drawings. Gulls. The sun, or possibly a lamp. A woman in grey, standing on the sea.','The paper has gone yellow. These are not new.')},
    {x:-.25,y:3.35,r:.6,see:[-.2,4.25,1.8],label:'Look',run:g=>g.say('','Forty lamps, every one of them mended. Some are lit. None of them smoke.')},
    {x:.62,y:2.45,r:.55,see:[.55,2.95,.15],label:'Look',run:g=>g.say('','A ginger cat, asleep by the fire. It has slept through three days of the same afternoon and sees no reason to stop now.')},
    {x:-1.5,y:3.3,r:.65,see:[-1.7,4.4,1.6],label:'Look',run:g=>g.say('',g.f.done2?'The harbour, dark blue and quite still.':'The harbour, going blue. The water is over the second step.')}]
};

// ways out: walk onto the arrows
Object.assign(THINGS,{
  slip:[winch(0),winch(1),winch(2),
    {x:-11.2,y:3.2,r:1.0,see:[-11.7,4.3,.4],touch:g=>!g.has('crank'),label:'Look',async run(g){ if(g.has('crank')) return g.say('','Two crates and a barrel, all stencilled with the name of a ship nobody has heard of.'); await g.say('','Something is wedged behind the crates, wrapped in a clean cloth.'); await g.give('crank') }},
    {x:-9.35,y:-.6,r:.8,see:[-8.3,-2.1,.1],quiet:1,label:'Row back',run:g=>g.go('market',15.3,2.85,0)},
    {x:8.4,y:2.75,r:.9,see:[8.7,3.2,1.1],touch:true,quiet:1,label:'Enter',async run(g){ if(!g.f.towerSeen){ g.f.towerSeen=1; await g.say('','The door is not locked. It is only stiff, and a little offended.') } return g.go('tower',-1.9,1.0,Math.PI) }},
    {x:10.6,y:1.2,r:.9,see:[12.6,.6,0],label:'Look',run:g=>g.say('',"Black rocks, and green weed combed flat, all pointing out to sea. It is waiting for something to pull it that way.")},
    {x:-3.6,y:2.2,r:.7,see:[-1,2.6,-.2],label:'Look',run:g=>g.say('',g.f.p1?'Four pontoons, level with the stage.':'Four posts in four colours, with a pontoon on each. You could walk across if they were all level. '+(g.f.pon||P.PON0).map((v,i)=>'The '+P.NAMES[i]+' one is '+['under water','level','too high'][v]).join('. ')+'.')}],
  tower:[
    {x:0,y:.92,r:1.35,see:[0,.92,.1],quiet:1,label:g=>g.f.p2?'Climb down':'Look',async run(g){
      if(!g.f.p2) return g.say('','An iron hatch, with no handle and no keyhole. In the middle is a glass eye. It turns to follow the light from the windows, then gives up.');
      const first=!g.f.worksSeen; g.f.worksSeen=1; await g.go('works',2.9,3.2,.4); if(first) await g.say('','It is warm down here, and it hums. Three glass tanks stand in front of a great round door.','Something is cut into the wall by the ladder: low water is even water. Four in the great, four in the middle, none in the least.') }},
    mirror(2,-2.75,1.2,0),mirror(3,2.75,1.2,0),mirror(1,3.0,1.85,3.4),mirror(0,-3.0,1.85,6.8),
    {x:3.0,y:2.4,z:10.2,r:.95,see:[3.35,1.5,11.4],touch:g=>!g.f.lampOn,quiet:1,label:g=>g.f.lampOn?'Look':'Light',async run(g){
      if(g.f.lampOn) return g.say('','It roars very quietly. You can feel it on your face from here.');
      await g.say('',"The great lamp. The wick is as wide as your hand. Wenna's tin has just enough left in it."); g.f.lampOn=1; await g.wait(900); g.look(0,1.3,9.6); await g.wait(1500); await g.say('','The light finds the first mirror and jumps across the tower.','Every mirror on the way down has a handle and four positions.'); g.look(); g.xp(20) }},
    {x:1.8,y:2.3,r:.85,see:[1.8,3.6,1.4],label:'Read',run:g=>g.say('Brass plate','“White light is for ships.”','“Blue light is for the door.”')},
    {x:-.6,y:2.2,r:.7,see:[0,.75,1.55],label:'Look',run:g=>g.say('','A disc of blue glass on a long chain, hanging between the two ground floor mirrors. It sways when you breathe.')}],
  works:[tank(0),tank(1),tank(2),
    {x:3.55,y:3.75,r:.8,see:[3.55,4.5,2.4],quiet:1,label:'Climb up',run:g=>g.go('tower',-.1,-.08,.2)},
    {x:-3.35,y:3.7,r:.95,see:[-3.3,4.7,2.0],label:'Look',run:g=>g.say('',g.f.names?'One name for every year.':'Names, cut into the stone in rows. Different people, one after another.','The handwriting is the same all the way along. It is yours.')},
    {x:-3.5,y:1.4,r:.8,see:[-4.6,1.4,0],label:'Look',run:g=>g.say('',g.f.done3?'The channel is running, fast and clear.':'A channel of still green water, lit from somewhere underneath. It is waiting, like everything else.')}]
});

export const EXITS={
  hall:[{x:-.12,y:-3.75,r:.75,dir:-Math.PI/2,to:['harbour',-16.7,3.5,0],open:g=>g.f.met,shut:'You should talk to the woman by the orrery first.'}],
  harbour:[{x:-16.7,y:5.05,r:.5,dir:Math.PI/2,to:['hall',0,-2.5,Math.PI*1.0]},{x:16.6,y:2.3,r:.65,dir:0,to:['market',-16.3,2.6,Math.PI*.5],open:g=>g.f.c2,get shut(){return "The lane to the market street. It can wait. The day isn't going anywhere."}}],
  market:[{x:-17.3,y:2.6,r:.55,dir:Math.PI,to:['harbour',15.6,2.4,-Math.PI*.5]}],
  wenna:[{x:.2,y:-.28,r:.40,dir:-Math.PI/2,to:['market',-9.9,4.0,0]}],
  loft:[{x:-.75,y:-.12,r:.42,dir:-Math.PI/2,to:['harbour',13.05,3.55,0]}],
  slip:[], works:[], tower:[{x:-1.9,y:.05,r:.42,dir:-Math.PI/2,to:['slip',8.4,2.3,0]}]
};

// places you can't go yet: box is x, y, x, y
export const GATES={
  market:[{box:[-1.4,5.5,1.1,12],open:g=>g.gear.lantern,shut:"The passage is pitch dark. You would need a light of your own."},{box:[10.9,-2,19,7],open:g=>g.gear.boots,shut:'The water is over your ankles already. You would need proper boots.'}],
  slip:[0,1,2,3].map(i=>({box:[i?-2.97+1.7*i:-3.02,1,5,4],open:g=>g.f.p1||[...Array(i+1).keys()].every(k=>(g.f.pon||P.PON0)[k]===1),get shut(){return 'The '+P.NAMES[i]+' pontoon is not level. You would need all four to get across.'}}))
};
