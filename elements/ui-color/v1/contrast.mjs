// 仅支持不透明 sRGB 十六进制。不对比值四舍五入后再判定。
export function luminance(hex) {
  if (!/^#([a-f\d]{3}|[a-f\d]{6})$/i.test(hex)) throw new TypeError("请输入 #rgb 或 #rrggbb");
  let raw=hex.slice(1);
  if(raw.length===3) raw=Array.from(raw,c=>c+c).join("");
  const [r,g,b]=raw.match(/../g).map(x=>parseInt(x,16)/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4);
  return .2126*r+.7152*g+.0722*b;
}
export function contrast(a,b) {
  const x=luminance(a),y=luminance(b);
  return (Math.max(x,y)+.05)/(Math.min(x,y)+.05);
}
