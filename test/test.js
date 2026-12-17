const fs=require('fs');const html=fs.readFileSync(process.argv[2],'utf8');
const scripts=[...html.matchAll(/<script(?: id="core")?>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
scripts.forEach((s,i)=>{new Function(s)});console.log('syntax OK:',scripts.length,'inline scripts');
const Core=new Function(scripts[0]+';return Core')();
const assert=require('assert');let n=0;const ok=(c,m)=>{assert(c,m);n++};
ok(Core.iou([0,0,10,10],[0,0,10,10])===1,'iou same');ok(Core.iou([0,0,10,10],[20,20,5,5])===0,'iou disjoint');
const L={x1:0,y1:50,x2:100,y2:50};
ok(Core.cross({x:50,y:40},{x:50,y:60},L)===1,'cross +');ok(Core.cross({x:50,y:60},{x:50,y:40},L)===-1,'cross -');
ok(Core.cross({x:150,y:40},{x:150,y:60},L)===0,'outside segment');ok(Core.cross({x:50,y:40},{x:50,y:45},L)===0,'no cross');
const T=new Core.Tracker();let tr;
for(let f=0;f<6;f++)tr=T.update([{box:[10+f*10,10,40,30],cls:'truck',score:.9},{box:[300,300,40,30],cls:'car',score:.8}],f*0.1,1000);
ok(tr.length===2&&tr.find(k=>k.cls==='truck').id===1,'id stable');
const tk=tr.find(k=>k.cls==='truck');ok(Math.abs(tk.v-100)<1,'speed px/s='+tk.v);
T.update([],0.6,1000);T.update([],0.7,1000);tr=T.update([{box:[90,10,40,30],cls:'truck',score:.9}],0.8,1000);
ok(tr.find(k=>k.cls==='truck').id===1,'re-acquire after miss');
const T2=new Core.Tracker();T2.update([{box:[0,0,10,10],cls:'car',score:1}],0);tr=T2.update([{box:[0,0,10,10],cls:'truck',score:1}],.1);
ok(tr.length===2,'classes not merged');
const T3=new Core.Tracker({maxAge:2});T3.update([{box:[0,0,10,10],cls:'car',score:1}],0);for(let i=1;i<=3;i++)tr=T3.update([],i*.1);ok(tr.length===0,'expire');
// tap mapping with letterbox: 720x1280 image drawn in a 400x400 box -> 225x400 centred (x offset 87.5)
const R={left:0,top:0,width:400,height:400};
let q=Core.toNorm(200,200,R,720,1280);ok(Math.abs(q.x-.5)<1e-9&&Math.abs(q.y-.5)<1e-9,'toNorm centre');
q=Core.toNorm(87.5,0,R,720,1280);ok(Math.abs(q.x)<1e-9&&Math.abs(q.y)<1e-9,'toNorm image corner');
ok(Core.toNorm(40,200,R,720,1280)===null,'toNorm tap on black bar ignored');
// YOLO letterbox + NMS-output decode: 1280x720 frame into 640 input -> s=0.5, pad y=140
const lb=Core.letterbox(1280,720,640);ok(lb.s===0.5&&lb.px===0&&lb.py===140,'letterbox');
const D=Core.decodeNms(new Float32Array([100,190,300,290,0.9,1, 0,0,10,10,0.1,0]),2,lb,0.3,['excavator','dump_truck']);
ok(D.length===1&&D[0].class==='dump_truck'&&D[0].bbox.join()===[200,100,400,200].join(),'decodeNms '+JSON.stringify(D));
console.log('PASS',n,'tests');
