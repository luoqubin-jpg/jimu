"""把路由、已选积木和独立示例构建成一个可离线查看的文件。"""
import sys
import json
import argparse
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.design import data, text_file, DESIGN_PAGE

def render(root=ROOT):
    page=text_file(root/"design/studio.html")
    blob=json.dumps(data(root,True),ensure_ascii=False,separators=(",",":")).replace("<",r"\u003c")
    for k,v in (("ROUTE_DATA",blob),("RUNTIME_JS",text_file(root/"design/engine.js")),
                ("STUDIO_JS",text_file(root/"design/studio.js"))):
        marker="@@"+k+"@@"
        if page.count(marker)!=1:
            raise ValueError("找不到唯一的 HTML 占位符 "+marker)
        page=page.replace(marker,v)
    return page

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--out",type=Path,default=ROOT/DESIGN_PAGE)
    args=parser.parse_args()
    html=render()
    if args.check:
        if not args.out.is_file() or text_file(args.out)!=html:
            parser.exit(1,"离线前端设计室需要更新。\n")
    else:
        args.out.parent.mkdir(parents=True,exist_ok=True)
        args.out.write_text(html,encoding="utf-8",newline="\n")
    print(f"前端设计室 · {args.out} · {len(html.encode('utf8')):,} 字节")
