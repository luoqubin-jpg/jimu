"use strict";
const $=id=>document.getElementById(id);
const db=JSON.parse($("data").textContent), R=db.rules;
const all=sel=>Array.from(document.querySelectorAll(sel));
const add=(parent,tag,content="",className="")=>{
  const el=document.createElement(tag);
  el.textContent=content;
  if(className)el.className=className;
  parent.appendChild(el);
  return el;
};
const pressed=(el,state)=>el.setAttribute("aria-pressed",String(state));
let plan,style="auto",timer,chosenTab="preview";
const message=s=>{clearTimeout(timer);$("note").textContent=s;timer=setTimeout(()=>$("note").textContent="",3400);};
const icons={
  product:'<rect width="48" height="46" fill="#191a24"/><g fill="none" stroke="#cbc0ff" stroke-width="1.1">'+Array.from({length:9},(_,i)=>'<path d="M0 22Q11 '+(i*4-10)+' 24 22T48 22"/>').join("")+'</g><path stroke="#ebfa75" stroke-width="2" d="M16 4V42"/>',
  chat:'<rect width="48" height="46" fill="#e9e6ce"/><circle cx="32" cy="12" r="8" fill="#eda46a"/><path d="M5 19L24 7L43 19ZM5 36H43V39H5Z" fill="#255642"/><path d="M11 21V34M20 21V34M28 21V34M37 21V34" stroke="#255642" stroke-width="5"/>',
  gallery:'<path fill="#8bb4bc" d="M0 0h48v46H0Z"/><circle cx="33" cy="13" r="8" fill="#f25b29"/><path d="M0 32L15 14L32 30L48 23V42H0Z" fill="#346070"/><path fill="#183d57" d="M0 31Q16 28 49 34V46H0Z"/><path fill="#f5f0dc" d="M17 33L21 23V33Z"/>',
  poster:'<rect width="48" height="46" fill="#fc562e"/><circle cx="25" cy="22" r="17" fill="#fcdf99"/><g fill="none" transform="rotate(27 24 23)" stroke="#1c1719" stroke-width="2.6">'+Array.from({length:6},(_,i)=>'<ellipse cx="'+(12+5*i)+'" cy="22" rx="6" ry="16"/>').join("")+'</g>',
  atlas:'<rect width="48" height="46" fill="#ebdfbc"/><path d="M36-10Q8 15 45 55" fill="none" stroke="#4d8b87" stroke-width="12"/><path d="M7 32L25 24L12 10" fill="none" stroke="#94492e" stroke-dasharray="2 3" stroke-width="2"/><circle cx="14" cy="12" r="5" fill="#94391f"/><path fill="#23413c" d="M2 40v-8l8-6 8 6v8Z"/>',
  object:'<path fill="#d7d1bc" d="M0 0H48V46H0Z"/><path fill="#958462" d="M23 16V39H26V16Z"/><ellipse cx="25" cy="38" rx="11" ry="2.7" fill="#3b5747"/><path fill="#647459" d="M5 21A19 15 0 0 1 43 21Z"/><ellipse cx="24" cy="21" rx="19" ry="2.5" fill="#334636"/>',
  console:'<path fill="#e3eeeb" d="M0 0H48V46H0Z"/><path d="M6 30H42M6 15H42" stroke="#b6d1cc"/><path stroke="#58948a" stroke-width="6" d="M9 36V22M28 36V16M38 36V26"/><path stroke="#05564f" stroke-width="6" d="M18 36V9"/>',
  story:'<rect width="48" height="46" fill="#122b42"/><circle cx="25" cy="16" r="10" fill="#d8d5b8"/><circle cx="20" cy="13" r="9" fill="#122b42"/><g fill="none" stroke="#77e1ce" stroke-width="1.7"><path d="M0 28q12 -5 24 0t24 0M0 33q12 -5 24 0t24 0M0 38q12 -5 24 0t24 0"/></g>',
  play:'<rect width="48" height="46" fill="#3c4280"/><path d="M24 4L30 16L44 17L33 27L36 41L24 34L11 41L14 27L4 17L18 16Z" fill="#ffd660"/><path d="M20 21v4m8-4v4" stroke="#222b39" stroke-width="2.5"/>',
  service:'<path fill="#3947a4" d="M0 0H48V46H0Z"/><path fill="#fff3db" d="M9 6H39V40H9Z"/><path stroke="#fb7042" stroke-width="4" d="M14 14h20"/><path stroke="#3947a4" stroke-width="2" d="M14 22h20M14 29h11"/>'
};
function thumbnail(key,parent) {
  // key comes solely from the bundled catalog, never from the order.
  const holder=document.createElement("span");
  holder.setAttribute("aria-hidden","true");
  holder.innerHTML='<svg class="thumb" viewBox="0 0 48 46" preserveAspectRatio="xMidYMid slice">'+icons[key]+'</svg>';
  parent.appendChild(holder.firstChild);
}
function tabs(name){
  chosenTab=name;
  all("[data-tab]").forEach(b=>{const active=b.dataset.tab===name;pressed(b,active);$(b.dataset.tab).hidden=!active;});
  $("desk").hidden=$("phone").hidden=name!=="preview"||$("art").hidden;
}
function view(phone){
  $("preview").classList.toggle("mobile",phone);
  pressed($("phone"),phone);pressed($("desk"),!phone);
}
function briefPanel(){
  const el=$("single");el.replaceChildren();
  add(el,"span",R.names[plan.mode],"kicker");
  if(plan.mode==="none"){
    add(el,"h2","界面保持原样");
    add(el,"p",plan.flags.includes("candidate")?R.words.candidate:R.words.none);
    if(plan.flags.includes("outsideUI"))add(el,"p",R.words.outsideUI);
    return;
  }
  if(plan.mode==="print"){
    add(el,"h2",db.profiles[plan.style].name+" · 平面稿");
    add(el,"p",R.motifs.find(m=>m.id===plan.motif)?.line||R.words.staticArt,"lead");
    add(el,"h3","主次与比例");add(el,"p",plan.flags.includes("keeplayout")?R.words.keeplayout:R.words.staticLayout);
    add(el,"h3","出稿检查");add(el,"p",R.words.static);
    return;
  }
  if(plan.flags.includes("gameLink"))add(el,"p",R.words.gameLink,"lead");
  if(!plan.refs.length){
    add(el,"h2",plan.flags.includes("remove")?"取消过渡":"保留原页");
    add(el,"p",plan.flags.includes("remove")?R.words.noeffect:R.words.unknown);
  }
  for(const ref of plan.refs){
    const row=db.records[ref];
    add(el,"h2",row.name);add(el,"p",row.rule,"lead");
    if(row.usage)add(el,"p",row.usage);
    if(row.code)add(el,"pre",db.files[row.path+"/"+row.code],"source");
    else add(el,"p",db.files[row.path+"/CHECKS.md"].replace(/^#.*\n/,"").trim());
  }
}
function reference(el,id){
  const ref=db.sources[id];
  const box=add(el,"div","","record");
  const link=add(box,"a",ref.name+" ↗");link.href=ref.url;link.target="_blank";link.rel="noopener noreferrer";
  add(box,"p",ref.observation);add(box,"p",ref.apply);add(box,"p",ref.avoid,"quiet");
}
function details(p,task){
  const el=$("details");el.replaceChildren();
  add(el,"span",R.names[plan.mode]+(plan.why.length?"　·　命中 "+plan.why.join("、"):""),"kicker");
  add(el,"h2",plan.base?task.name:"保留原工程");
  add(el,"p",plan.mode==="page"?task.flow:R.words[plan.mode]);
  if(plan.flags.includes("flat")&&plan.mode==="page")add(el,"p",R.words.off);
  if(plan.mode==="page"&&plan.refs.includes("game-result-replay@1"))add(el,"p",R.words.gameKit.split("\n").at(-1));
  if(plan.flags.includes("candidate"))add(el,"p",R.words.candidate);
  if(plan.mode!=="none"&&plan.flags.includes("confirmed"))add(el,"p",R.words.confirmed);
  if(plan.flags.includes("keeplayout")&&p)add(el,"p",R.words.keeplayout);
  else if(plan.mode==="page"&&p)add(el,"p","视觉方向为"+p.name+"。"+p.focus);
  add(el,"h3","本次选用 "+plan.refs.length+" 个版本");
  for(const ref of plan.refs){
    const r=db.records[ref],box=add(el,"details","","record"),s=add(box,"summary");
    add(s,"strong",r.name+"　");add(s,"code",ref);
    add(box,"p",r.rule);add(box,"code",r.path+"/LOAD.md");
    add(box,"pre",db.files[r.path+"/CHECKS.md"].trim(),"source");
  }
  if(p){
    const refs=add(el,"div");refs.id="refPanel";add(refs,"h3","本方向的参考");
    if(p&&plan.mode==="page"&&!plan.flags.includes("flat")){
      const btn=add(refs,"button","单独保存交互示例 ↓","guide");
      btn.onclick=()=>save("示例-"+p.name+".html",db.files[db.records["ui-"+p.key+"@1"].path+"/demo.html"],"text/html;charset=utf-8");
    }
    p.sources.forEach(k=>reference(refs,k));
  }
}
function render(reset=true){
  if(!$("brief").value.trim()){
    message("先写下需求，或从示例中选一条。");$("brief").focus();return false;
  }
  plan=JimuDesign.classify(db,$("brief").value,style);
  const p=db.profiles[plan.style],task=R.tasks.find(t=>t.id===plan.task),editing=plan.mode==="edit"||plan.mode==="none";
  const flat=plan.flags.includes("flat"),demo=plan.mode==="page";
  if(editing)style="auto";
  $("styleTitle").textContent=p?p.name:R.names[plan.mode];
  $("purpose").textContent=demo?task.name:plan.mode==="print"?"静态稿":plan.refs.length+" 个版本";
  $("try").textContent=demo?(flat?"静态反馈示意 · 方案包不附带动画样例":"示例可操作 · "+p.tryIt):plan.mode==="print"?"按实际尺寸核对成品，不套网页控件。":"只取点名的组件，不引入整页主题。";
  $("hint").textContent=editing?"当前保留原有视觉。换成整页需求后，可重新选方向。":demo?"切换方向仅调整视觉。示例可操作，执行单保留实际需求。":"当前为平面设计。只生成版式建议与出稿检查。";
  if(demo&&plan.flags.includes("keeplayout")){
    $("hint").textContent="保留已定版式。右侧仅作交互参考，方案包不附整页示例。";
    $("try").textContent="参考操作 · "+p.tryIt;
  }else if(demo&&plan.flags.includes("keepcolor")){
    $("hint").textContent="沿用指定配色。示例颜色仅供预览，方案包不附示例色板。";
  }
  $("see").textContent=demo?"页面示例":plan.mode==="print"?"排版建议":"改动范围";
  $("total").textContent=plan.refs.length;
  $("text").textContent=JimuDesign.assemble(db,plan);
  $("art").hidden=!demo;$("single").hidden=demo;
  if(demo){
    const file=db.records["ui-"+p.key+"@1"].path+"/demo.html";
    let html=db.files[file];
    if(flat)html=html.replace("</head>","<style>*{animation:none!important;transition:none!important;scroll-behavior:auto!important}</style></head>");
    if($("art").srcdoc!==html)$("art").srcdoc=html;
    $("art").title=p.name+" · "+p.tryIt;
  }else{ $("art").removeAttribute("srcdoc");briefPanel(); }
  all(".choice").forEach(b=>{b.disabled=editing;pressed(b,b.dataset.style===plan.style);});
  pressed($("auto"),style==="auto");$("auto").disabled=editing;
  $("copy").disabled=$("zip").disabled=false;
  details(p,task);["details","prompt","single"].forEach(id=>$(id).scrollTop=0);
  tabs(reset?"preview":chosenTab);
  return true;
}

function dialog(title){
  $("dialogTitle").textContent=title;
  $("dialogBody").replaceChildren();$("dialog").showModal();$("dialog").scrollTop=0;
  return $("dialogBody");
}
function save(file,body,type){
  const anchor=document.createElement("a");
  const url=URL.createObjectURL(body instanceof Blob?body:new Blob([body],{type}));
  anchor.href=url;anchor.download=file;document.body.appendChild(anchor);anchor.click();anchor.remove();
  setTimeout(()=>URL.revokeObjectURL(url),30000);
}
// ZIP STORE，UTF-8 文件名。浏览器中不加载压缩库或远程资源。
function zipOf(files){
  const encode=new TextEncoder(),out=[],dir=[];let offset=0,dirSize=0,n=0;
  const table=Array.from({length:256},(_,x)=>{for(let i=0;i<8;i++)x=x&1?0xedb88320^(x>>>1):x>>>1;return x>>>0;});
  function header(len,words){
    const a=new Uint8Array(len),v=new DataView(a.buffer);
    for(const [at,size,value] of words)v["setUint"+size](at,value,true);
    return a;
  }
  for(const [name,value] of Object.entries(files)){
    const file=encode.encode(name),data=encode.encode(value);
    let crc=0xffffffff;
    for(const b of data)crc=table[(crc^b)&255]^(crc>>>8);
    const common=[[4,16,20],[6,16,2048],[12,16,33],[14,32,~crc],[18,32,data.length],[22,32,data.length],[26,16,file.length]];
    out.push(header(30,[[0,32,0x04034b50],...common]),file,data);
    dir.push(header(46,[[0,32,0x02014b50],[4,16,20],...common.map(([pos,b,v])=>[pos+2,b,v]),[42,32,offset]]),file);
    offset+=30+file.length+data.length;dirSize+=46+file.length;n++;
  }
  const end=header(22,[[0,32,0x06054b50],[8,16,n],[10,16,n],[12,32,dirSize],[16,32,offset]]);
  return new Blob([...out,...dir,end],{type:"application/zip"});
}
$("zip").onclick=()=>{
  if(!plan||plan.brief!==$("brief").value.trim())return message("请先按需求匹配。");
  save("积木-"+(db.profiles[plan.style]?.name||R.names[plan.mode])+"-"+Date.now()+".zip",zipOf(JimuDesign.filesFor(db,plan)));
  message("解压后让 AI 先读 AGENTS.md。");
};
$("copy").onclick=async()=>{
  if(!plan||plan.brief!==$("brief").value.trim())return message("请先按需求匹配。");
  const value=$("text").textContent;
  try{await navigator.clipboard.writeText(value);message("执行单已复制，可以交给 AI。");}
  catch(e){
    tabs("prompt");
    const range=document.createRange();range.selectNodeContents($("text"));
    const s=getSelection();s.removeAllRanges();s.addRange(range);
    message("已选中执行单，请按 Ctrl+C 或用系统菜单复制。");
  }
};
$("examples").onclick=()=>{
  const el=dialog("试用一条需求");
  add(el,"p","点击会替换输入并重新匹配。","quiet");
  for(const [key,text,label] of [
    ...Object.values(db.profiles).map(p=>[p.key,p.example,p.name]),
    ["service","只给提交按钮加按压反馈，保留原来的接口与布局。","只改一个组件"],
    ["poster","为河边咖啡店做一张竖版海报，纯文字，保留品牌色。","静态海报"]
  ]){
    const button=add(el,"button","","sample");thumbnail(key,button);
    const col=add(button,"span");add(col,"b",label);add(col,"small",text);
    button.onclick=()=>{$("dialog").close();$("brief").value=text;style="auto";render();};
  }
};
$("references").onclick=()=>{
  const el=dialog("设计参考 · "+Object.keys(db.sources).length+" 份");
  add(el,"p","查阅于 2026 年 12 月 20 日。这里汇总作品、设计团队的制作复盘和使用规范。参考链接需联网，页面示例均为独立制作。","quiet");
  for(const id of Object.keys(db.sources))reference(el,id);
};
$("help").onclick=()=>{
  const el=dialog("把需求交给另一款 AI");
  for(const [title,text] of [
    ["1　先写一句具体的需求","交代使用者、动作、现有素材和限制。比如“给美术馆做摄影展预约页，没有照片，用海报排版，保留原来的提交接口”。输入后点“按需求匹配”，也可以按 Ctrl + Enter。"],
    ["2　选视觉，核对功能","页面示例展示可运行的原创交互，不会自动生成订单成品。点视觉方向只换视觉建议。打开积木清单看选中的业务案例和组件。遇到错误匹配，直接补充需求，重新匹配。"],
    ["3　复制或打包","“复制给 AI”包含原话、实现要求和检查项。需要实际代码时选“下载方案包”，把 ZIP 与目标项目分开存放。让 AI 先读包内 AGENTS.md。不能读 ZIP 就解压并传入指令、选中的示例和对应代码。"],
    ["4　小改动写清楚范围","可写“只换标题字体，别动配色”。局部调整不会附带整页示例。若不需要动画，直接写“不要动效”。写“只改报警时间”会保留现有界面。"],
    ["5　接着已定方案做","写成“已定展览预约，风格选节奏海报，配色已定，放弃小游戏”。请把放弃的选项单独写一行。只改局部时，写清本次只改哪一处。"],
    ["6　保护订单资料","匹配在本页完成。导出包包含你输入的原话。交给外部服务前请去除姓名、未公开资料和密钥。关闭页面后不保存输入。"]
  ]){add(el,"h3",title);add(el,"p",text);}
};
$("close").onclick=()=>$("dialog").close();
for(const key of Object.keys(R.styles)){
  const b=add($("choices"),"button","","choice");
  thumbnail(key,b);add(b,"span",db.profiles[key].name);
  b.title=db.profiles[key].forWhat;b.dataset.style=key;
  b.onclick=()=>{style=key;render();};
}
all("[data-tab]").forEach(b=>b.onclick=()=>tabs(b.dataset.tab));
$("desk").onclick=()=>view(false);$("phone").onclick=()=>view(true);
function expand(){
  const active=document.body.classList.toggle("expanded");
  pressed($("expand"),active);$("expand").setAttribute("aria-label",active?"还原预览":"展开预览");
  document.querySelector(".input").inert=active;document.querySelector(".mast").inert=active;
}
$("expand").onclick=expand;
document.addEventListener("keydown",e=>{
  if(e.key==="Escape"&&document.body.classList.contains("expanded")&&!$("dialog").open){expand();$("expand").focus();}
});
$("brief").addEventListener("input",()=>{
  $("hint").textContent="需求已修改。点击按需求匹配或按 Ctrl + Enter 来更新执行单。";
  $("zip").disabled=$("copy").disabled=true;
  $("auto").disabled=false;all(".choice").forEach(b=>b.disabled=false);
});
$("brief").addEventListener("keydown",e=>{if(!e.isComposing&&e.key==="Enter"&&(e.ctrlKey||e.metaKey)){$("run").click();e.preventDefault();}});
$("run").onclick=()=>{style="auto";if(render())message("已按需求更新执行单。");};
$("auto").onclick=()=>{style="auto";render();};
$("brief").value="为左岸书店做一个岛屿版画展的作品集页面，有杂志感。可以翻看作品，查看展期和参观须知。";
render();
