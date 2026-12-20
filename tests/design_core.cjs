// 以 Node 离线复核网页和 Python 匹配是否一致，附带积木模块测试。
const { strict:assert } = require("node:assert");
const {createHash}=require("node:crypto");
const {readFileSync}=require("node:fs");
const {classify,assemble,filesFor}=require("../design/engine.js");
const digest=s=>createHash("sha256").update(s).digest("hex");
(async()=>{
  const {db,orders}=JSON.parse(readFileSync(0,"utf8"));
  for(const {q,style,want,brief,files} of orders){
    const actual=classify(db,q,style);
    assert.deepEqual(actual,want,q);
    assert.equal(digest(assemble(db,actual)),brief,q);
    const made=filesFor(db,actual);
    assert.deepEqual(Object.keys(made).sort(),Object.keys(files).sort(),q);
    for(const [path,hash] of Object.entries(files))assert.equal(digest(made[path]),hash,q+" "+path);
  }
  const {contrast}=await import("../elements/ui-color/v1/contrast.mjs");
  assert.equal(contrast("#fff","#000000"),21);
  assert.equal(contrast("#abc","#aabbcc"),1);
  assert.throws(()=>contrast("#00","red"));
  for(const p of Object.values(db.profiles)){
    for(const [a,b] of [[0,1],[0,5],[2,3],[4,1],[0,2]])
      assert(contrast(p.colors[a],p.colors[b])>=4.5,p.name+" "+[a,b]);
  }
  const {writeOnce,latestRead}=await import("../elements/ui-feedback/v1/feedback.mjs");
  let calls=0,log=[],resume;
  const write=writeOnce(state=>log.push(state.phase));
  const pending=write(()=>{calls++;return new Promise(done=>{resume=done})});
  assert.equal((await write(()=>calls++)).phase,"busy");
  resume("stored");await pending;
  assert.equal(calls,1);assert.deepEqual(log,["busy","done"]);
  assert.equal((await write(()=>Promise.reject(Error("模拟错误")))).phase,"error");
  assert.equal((await write(()=>1)).phase,"done");
  log=[];
  const read=latestRead(state=>log.push(state));
  const old=read(()=>new Promise(resolve=>{resume=resolve}));
  await read(()=>9);resume(4);
  assert.equal((await old).phase,"stale");assert.equal(log.at(-1).value,9);
  const {bindMotion}=await import("../elements/ui-motion/v1/motion.mjs");
  let stopped=0,runs=0,callback;
  const pref={matches:false,addEventListener:(n,f)=>callback=f,removeEventListener:()=>callback=null};
  globalThis.matchMedia=()=>pref;
  const fx=bindMotion({animate(){runs++;return {cancel(){stopped++;}}}});
  fx.play();fx.play();assert.equal(stopped,1);pref.matches=true;callback();fx.play();
  assert.equal(stopped,2);assert.equal(runs,2);fx.destroy();assert.equal(callback,null);
  delete globalThis.matchMedia;
  console.log("一致",orders.length);
})().catch(err=>{console.error(err);process.exitCode=1;});
