/**
 * 在交付工程的开发预览里导入并调用 inspectLayout(document)。
 * 仅读当前文档的可见盒子。无网络、无点击、不记录输入内容。需人工核对告警。
 */
export function inspectLayout(doc = document) {
  const win = doc.defaultView, vw=doc.documentElement.clientWidth;
  const warnings=[], visible=[];
  const selector=(el)=>el.tagName.toLowerCase()+(el.id?"#"+el.id:"");
  const report=(el,problem,detail)=>warnings.push({element:selector(el),problem,detail});
  if(doc.documentElement.scrollWidth>vw+1)
    report(doc.documentElement,"页面横向溢出",doc.documentElement.scrollWidth-vw);
  for(const el of doc.querySelectorAll("body *")){
    if(!(el instanceof win.HTMLElement))continue;
    const s=win.getComputedStyle(el),b=el.getBoundingClientRect();
    if(!b.width||!b.height||s.visibility==="hidden"||s.display==="none"||el.closest("[hidden],[inert]"))continue;
    visible.push(el);
    if(el.matches("img") && !el.hasAttribute("alt"))report(el,"缺少图片替代文本","装饰图也应显式声明空 alt");
    if(el.matches("img")&&el.complete&&!el.naturalWidth)report(el,"主图或资源未就绪","核对引用、离线与缺图回退");
    if(el.matches("button,a[href],input:not([type=hidden]),select,textarea,[role=button],[role=tab]")&&!el.matches(":disabled")){
      if(Math.min(b.width,b.height)<24 && !el.labels?.length)
        report(el,"核对点击范围",Math.floor(b.width)+"×"+Math.floor(b.height)+"，另查间距、标签和等价入口");
      const named=el.getAttribute("aria-label")?.trim()||el.getAttribute("aria-labelledby")||
        el.labels?.length||el.innerText?.trim()||el.title||el.querySelector("img[alt]:not([alt='']),svg title")||
        el.matches("input[type=submit],input[type=reset],input[type=button][value]");
      if(!named)report(el,"核对控件名称","缺少常用的文字或关联标签");
    }
    if(el.matches("h1,h2,h3,button,label,summary,th,[role=tab]")){
      const clipped=(s.overflowX==="hidden"||s.overflowX==="clip")&&el.scrollWidth>el.clientWidth+2;
      const short=(s.overflowY==="hidden"||s.overflowY==="clip")&&el.scrollHeight>el.clientHeight+2;
      if(clipped||short)report(el,"核对关键文字截断","用真实长文本和两倍字号复测");
    }
  }
  const count=visible.filter(el=>el.matches("h1")).length;
  if(count!==1)report(doc.body,"核对标题层级","可见一级标题数量 "+count);
  const focused=doc.activeElement;
  if(focused&&focused!==doc.body){
    const b=focused.getBoundingClientRect(),x=b.left+b.width/2,y=b.top+b.height/2;
    const hit=doc.elementFromPoint(x,y);
    if(!hit||!(focused===hit||focused.contains(hit)||hit.contains(focused)))
      report(focused,"核对焦点遮挡","焦点中心不在视口或被覆盖");
  }
  const reducedMotion=win.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if(reducedMotion&&doc.getAnimations?.().some(a=>a.playState==="running"))
    report(doc.body,"核对减少动态偏好","仍有运动，确认是否必须");
  return {viewport:[vw,win.innerHeight],reducedMotion,warnings,
    manual:["按订单核对主任务和结果","对照桌面与窄屏截图","实际键盘与触摸操作","检查对比、图像焦点及来源","错误、空数据与重试"]};
}
