export function bindMotion(node) {
  const preference=globalThis.matchMedia?.("(prefers-reduced-motion: reduce)");
  let current=null;
  const stop=()=>{ current?.cancel(); current=null; };
  const reduce=()=>{ if(preference?.matches) stop(); };
  preference?.addEventListener?.("change",reduce);
  function play(mode="change") {
    stop();
    if(preference?.matches || !node.animate) return;
    const [offset,ms]=mode==="press"?[1,120]:mode==="chapter"?[12,360]:[5,200];
    current=node.animate([{opacity:.82,transform:"translateY("+offset+"px)"},{opacity:1,transform:"none"}],
                         {duration:ms,easing:"cubic-bezier(.2,.75,.24,1)"});
  }
  function destroy(){stop(); preference?.removeEventListener?.("change",reduce);}
  return {play,stop,destroy};
}
