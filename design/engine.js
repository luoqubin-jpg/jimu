/* 浏览器与 Node 的离线路由。与 scripts/design.py 共用规则、订单语料和输出比对测试。 */
(function(global) {
"use strict";
const hitPattern=(pattern,text)=>new RegExp(pattern,"u").test(text);
const match=(pattern,text)=>text.match(new RegExp(pattern,"u"));
const uniq=a=>Array.from(new Set(a));
const motion=(db,ref)=>db.records[ref].kind==="动效" || ref==="ui-motion@1";

function classify(db,brief,style="auto") {
  const R=db.rules,q0=brief.trim();
  if(!q0 || Array.from(q0).length>3000) throw Error("请输入 1 至 3000 字需求");
  if(style!=="auto" && !Object.hasOwn(db.profiles,style)) throw Error("未知设计方向");
  let q=q0.replace(/\n/g,"，").normalize("NFKC").toLowerCase().replace(/\s+/g,"");
  const clauses=q.split(new RegExp(R.flags.decisionBreak,"u"));
  const pending=clauses.some(s=>hitPattern(R.flags.candidate,s));
  const retained=clauses.filter(s=>!hitPattern(R.flags.declined,s)&&!hitPattern(R.flags.candidate,s));
  if(retained.length!==clauses.length)q=retained.join("，");
  const hit=(k,text=q)=>hitPattern(R.flags[k],text);
  const positive=[];
  let chosen="";
  for(const raw of q.split(new RegExp(R.flags.parts,"u"))){
    const part=raw.replace(new RegExp(R.flags.negPrefix,"u"),"");
    const label=part.replace(new RegExp(R.flags.stylePrefix,"u"),"");
    if(label!==part){
      const key=Object.keys(db.profiles).find(k=>label===k||label===db.profiles[k].name||
        hitPattern("^(?:"+R.styles[k]+")$",label));
      if(key){chosen=key;continue;}
    }
    if(part&&(!hit("neg",part)||hit("keptFeature",part)))positive.push(part);
  }
  const active=positive.join("，");
  const focus=active.split(new RegExp(R.flags.focus,"u")).at(-1)||active;
  const narrow=positive.some(p=>hit("explicitEdit",p))||hit("forceOff");
  let local=(hit("edit",active)||hit("pinned")||narrow)&&!hit("wide")&&!hit("bad");
  if(hit("newPage",active)&&!narrow)local=false;
  const printOnly=(hit("static",active)&&!hit("web",active))||hit("brochure",active);
  const protect=!q.replace(/，/g,"")||hit("onlybiz")||(hit("noBody")&&!printOnly)||(hit("nonui",active)&&!hit("web",active));
  const mode=protect?"none":printOnly&&!(local&&!hit("brochure"))?"print":local?"edit":"page";
  const flat=hit("flat")||mode==="print"||mode==="none";
  const flags=["noimg","offline","touch","preserve","keepcolor","outsideUI","noform","submit","confirmed","keeplayout"].filter(k=>hit(k))
    .concat(["dark","light","clean","rare"].filter(k=>hit(k,active)));
  if(pending)flags.push("candidate");
  if(flat)flags.push("flat");
  const findTask=id=>R.tasks.find(t=>t.id===id);
  let task=findTask("generic"),score=0,why=[];
  for(const t of R.tasks){
    const hits=t.weights.map(([n,pattern])=>[n,match(pattern,active)]).filter(x=>x[1]);
    const points=hits.reduce((sum,v)=>sum+v[0],0);
    if(points>score){score=points;task=t;why=uniq(hits.map(x=>x[1][0]));}
  }
  if(mode==="print")task=findTask("poster");
  if(task.id==="exhibit"&&hit("noform"))task=findTask("gallery");
  for(const [tid,pattern,sub] of R.pairs) if(task.id===tid&&hitPattern(pattern,active))task=findTask(sub);
  let look=chosen||Object.keys(R.styles).find(k=>hitPattern(R.styles[k],active))||task.style;
  if(style!=="auto")look=style;
  let refs=[],base="";
  if(mode==="none") look="";
  else if(mode==="edit"){
    look="";
    let target=hit("confirmed")||!hit("secondary",active)?focus:active;
    if(hit("forceOff")&&!target)target=q;
    if(hit("gameLink",target))flags.push("gameLink");
    for(const item of R.local){
      const m=match(item.re,target);
      if(!m || (item.id==="motion"&&flat&&!hit("forceOff")))continue;
      refs.push(...item.refs);why=[m[0]];
      if(!hit("secondary",target)||["mapMove","navMove","reveal","vert","submit"].includes(item.id)||refs.length>=3)break;
    }
    if(!refs.length&&hit("justStyle"))refs=["ui-layout@1","ui-type@1"];
    if(!refs.length)why=[];
    if(refs.includes("ui-motion@1")&&hit("press",target)&&!flat)refs.push("ui-feedback@1");
    if(flat&&hit("forceOff")){refs=refs.filter(x=>!motion(db,x));flags.push("remove");}
  } else {
    base=task.base;
    if(base){
      refs.push(base);
      for(const ref of db.records[base].members){
        if(["视觉风格","视觉布局","视觉方案"].includes(db.records[ref].kind))continue;
        if(["game-theme@1","event-registration-design-tokens@1"].includes(ref)) continue;
        refs.push(ref);
      }
    }
    refs.push("ui-"+look+"@1");
    if(mode==="page"){
      if(task.id==="exhibit")refs.push(...R.refs.extra);
      for(const item of R.add){
        if(item.except.includes(task.id)||!hitPattern(item.re,active))continue;
        if(hit("noform")&&item.refs.includes("event-registration-form@1"))continue;
        refs.push(...item.refs);
      }
      if(!flat&&(hit("motionAsk",active)||["story","play","poster","atlas"].includes(look)))refs.push("ui-motion@1");
      if(look==="atlas"&&!flat&&/地图|路线|站点/.test(active))refs.push("reception-map-motion@1");
      if(!hit("noimg")&&["object","gallery"].includes(look))refs.push("ui-artwork@1");
    }
    if(mode==="print"||["gallery","poster","story","atlas"].includes(look))refs.push("ui-type@1");
  }
  refs=uniq(refs.filter(x=>!flat||!motion(db,x)));
  if(mode==="edit"||mode==="none"){base="";task=findTask("generic");score=0;}
  if(mode==="none")why=[];
  const motif=look?(R.motifs.find(m=>hitPattern(m.re,active))?.id||""):"";
  return {motif,brief:q0,mode,task:task.id,base,style:look,refs,why,flags,score};
}

function assemble(db,plan){
  const R=db.rules,w=R.words,rows=db.records,p=db.profiles[plan.style];
  const {flags,mode}=plan,has=k=>flags.includes(k),task=R.tasks.find(x=>x.id===plan.task);
  const lines=(...args)=>args.filter(Boolean).join("\n");
  const parts=["# 前端执行单 · "+R.names[mode],plan.brief,w.start,w[mode]],checks=[];
  if(has("candidate"))parts.push(w.candidate);
  if(has("confirmed")&&mode!=="none")parts.push(w.confirmed);
  if(mode==="none"){
    if(has("outsideUI"))parts.push(w.outsideUI);
    checks.push("仅验证目标功能与原页面无变化。");
  } else if(mode==="edit"){
    if(!plan.refs.length&&!has("remove"))parts.push(w.unknown);
    if(has("remove"))parts.push(w.noeffect);
    for(const ref of plan.refs){
      const item=rows[ref];
      parts.push(lines("## "+item.name,item.rule,item.usage));
      if(item.test)checks.push(item.test);
    }
    if(has("gameLink"))parts.push(w.gameLink);
    checks.push(w.localcheck);
  } else {
    if(mode==="page"){
      parts.push("## "+task.name,task.flow);
      if(task.id==="generic")parts.push(w.fallback);
      if(plan.refs.includes("event-registration-form@1")&&!["register","exhibit"].includes(task.id))parts.push(w.extra);
      if(plan.refs.includes("game-result-replay@1")){
        parts.push(w.gameKit);
        checks.push(w.gameCheck);
      }
    }
    const cross=task.style!==plan.style||task.id==="generic";
    const motif=R.motifs.find(m=>m.id===plan.motif)?.line;
    if(has("keeplayout")){
      parts.push(lines("## 保留版式",w.keeplayout,mode==="print"?w.static:w.hierarchy));
      checks.push(mode==="print"?w.posterInfo:w.neutralCheck);
    }else if(mode==="print"){
      parts.push(lines("## "+p.name,w.staticVisual,w.staticLayout,w.static));
      checks.push(w.posterInfo);
    } else {
      parts.push(cross?lines("## "+p.name,w.override,w.universal,p.type,w.blend,w.hierarchy):
        lines("## "+p.name,w.visual,p.focus,p.type,p.grid,p.mobile,w.hierarchy));
      checks.push(cross?w.neutralCheck:p.check);
    }
    if(motif&&!has("keeplayout"))parts.push(motif);
    parts.push(has("noimg")?(mode==="print"?w.staticNoimg:w.noimg):has("keeplayout")?w.inform:mode==="print"||cross?w.staticArt:p.art);
    if(!has("keeplayout"))parts.push(mode==="print"?w.staticAvoid:cross?w.inform:p.avoid);
    if(has("keepcolor")||has("preserve"))parts.push(w.keep);
    else {
      const palette=has("dark")?R.dark:has("light")?R.light:p.colors;
      parts.push("建议色值按底、正文、强调色、强调色上文字、浅层和辅助字排列，可按主题替换。\n"+palette.join("  /  "));
    }
    parts.push(mode==="print"?w.staticInk:w.ink);
    if(mode==="page"&&!has("flat"))parts.push(lines("## 反馈与过渡",cross?w.normalMotion:p.motion,w.motion));
    if(mode==="page")checks.push(w.verify);
  }
  if(mode!=="none"){
    for(const flag of ["touch","offline","dark","light","clean","rare"])
      if(has(flag)&&!(mode==="print"&&["touch","offline"].includes(flag)))parts.push(w[flag==="touch"?"mobile":flag]);
    if(mode==="edit"&&has("noimg")&&plan.refs.includes("ui-artwork@1"))parts.push(w.noimg);
    if(has("flat")&&mode!=="print"){parts.push(w.off);checks.push(w.offcheck);}
  }
  if(plan.refs.length)parts.push("## 加载范围\n"+w.taskchecked+"\n"+plan.refs.map(ref=>"- "+ref+"　"+rows[ref].name+"　"+rows[ref].path+"/").join("\n"));
  if(mode!=="none")parts.push(w.limits);
  parts.push("## 确认交付\n"+checks.concat(w.failure,w.finish).map(s=>"- "+s).join("\n"));
  return parts.join("\n\n")+"\n";
}

function filesFor(db,plan){
  const out={"AGENTS.md":assemble(db,plan),"selection.json":JSON.stringify(plan,null,2)+"\n"};
  const tests=["# 实测单\n\n订单和 AGENTS.md 中的限制优先。仅验证实际实现的分支，未测项标明原因。"];
  for(const ref of plan.refs){
    const folder=db.records[ref].path+"/";
    for(const [key,text] of Object.entries(db.files)){
      if(!key.startsWith(folder))continue;
      if(key.endsWith("demo.html")&&(plan.mode!=="page"||plan.flags.includes("flat")||plan.flags.includes("keeplayout")))continue;
      if(key.endsWith("TOKENS.css")&&["preserve","keepcolor","dark","light"].some(t=>plan.flags.includes(t)))continue;
      if(key.endsWith("CHECKS.md"))tests.push("## "+ref+"\n\n"+text.trim());
      out[key]=text;
    }
  }
  if(plan.mode==="page"){
    out["design/check-ui.mjs"]=db.files["design/check-ui.mjs"];
    if(plan.refs.includes("game-result-replay@1")){
      for(const name of ["engine.js","tests/engine.test.cjs"]){
        const path="cases/old-street-hunt/v1/play/"+name;
        out[path]=db.files[path];
      }
    }
    tests.push(db.rules.words.audit);
  }
  out["CHECKS.md"]=tests.join("\n\n")+"\n";
  return out;
}
const api={classify,assemble,filesFor};
if(typeof module!=="undefined"&&module.exports)module.exports=api;
else global.JimuDesign=api;
})(globalThis);
