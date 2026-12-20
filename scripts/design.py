"""根据中文订单生成前端设计与功能指令。只使用标准库，输出范围按版本白名单确定。"""
import argparse
import json
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from catalog import CatalogError, entries, text_file, write_new

DESIGN_PAGE = "docs/前端设计室.html"
GAME_KIT = ("cases/old-street-hunt/v1/play/engine.js",
            "cases/old-street-hunt/v1/play/tests/engine.test.cjs")

def lines(*args):
    return "\n".join(x for x in args if x)

def validate_ref(token):
    if not re.fullmatch(r"[a-z][a-z0-9-]*@[1-9][0-9]*", token):
        raise ValueError("请固定积木版本 " + token)

def data(root=ROOT, snippets=False):
    rules=json.loads(text_file(root/"design/routes.json"))
    sources=json.loads(text_file(root/"design/references.json"))
    lib=entries(root)
    profiles, records, files = {}, {}, {}
    wanted=[t["base"] for t in rules["tasks"] if t["base"]]+rules["refs"]["core"]+rules["refs"]["extra"]
    wanted.extend("ui-"+key+"@1" for key in rules["styles"])
    wanted.extend(ref for item in rules["add"]+rules["local"] for ref in item["refs"])
    for key in dict.fromkeys(wanted):
        validate_ref(key)
        if key not in lib:
            raise ValueError("设计规则引用不存在的条目 "+key)
        for dep in lib[key][2].get("use",[]):
            if dep.get("required",True):
                wanted.append(dep["ref"])
    for key in dict.fromkeys(wanted):
        group,folder,item,digest=lib[key]
        meta=item.get("design",{})
        if meta.get("demo"):
            profiles[meta["key"]]=meta
        row={"path":folder.relative_to(root).as_posix(),"name":item["title"],"kind":item["kind"],
             "rule":meta.get("rule",item["summary"]),"usage":meta.get("usage",""),"test":meta.get("test",""),
             "members":[a["ref"] for a in item.get("use",[]) if a.get("required",True)],
             "code":meta.get("code",""),"demo":meta.get("demo",""),"digest":digest}
        records[key]=row
        for name in ["LOAD.md","CHECKS.md","SOURCE.md",row["code"],row["demo"]]:
            if not name or (name=="SOURCE.md" and not (folder/name).is_file()):
                continue
            path=folder/name
            if (path.resolve().parent != folder.resolve() or not path.is_file()
                or path.name!=name or path.suffix not in (".md",".html",".css",".mjs")):
                raise ValueError(f"{key} 设计文件不存在或不合规 {name}")
            if snippets:
                files[row["path"]+"/"+name]=text_file(path)
    if set(profiles)!=set(rules["styles"]):
        raise ValueError("视觉方向和可运行示例未对齐")
    by_id={s["id"]:s for s in sources}
    for meta in profiles.values():
        if not set(meta["sources"])<=by_id.keys():
            raise ValueError("设计示例的来源不在研究记录中")
    if any(t["style"] not in profiles for t in rules["tasks"]):
        raise ValueError("存在未配置的任务视觉方向")
    if snippets:
        for name in ("design/check-ui.mjs",*GAME_KIT):
            path=root/name
            if not path.resolve().is_relative_to(root.resolve()):
                raise ValueError("附件路径超出库目录 "+name)
            files[name]=text_file(path)
    return dict(rules=rules,profiles=profiles,records=records,sources=by_id,files=files)

def classify(db, brief, style="auto"):
    """有序约束、分组加权匹配、功能与视觉解耦。与 design/engine.js 共用规则和回归集。"""
    R=db["rules"]
    flags=R["flags"]
    query=brief.strip()
    if not query or len(query)>3000:
        raise ValueError("请输入 1 至 3000 字需求")
    if style not in ("auto",*db["profiles"]):
        raise ValueError("未知设计方向 "+style)
    q=re.sub(r"\s+","",unicodedata.normalize("NFKC",query.replace("\n","，")).lower())
    # 保留需求原话。被否决的分句不参与功能、视觉或约束匹配。
    clauses=re.split(flags["decisionBreak"],q)
    pending=any(re.search(flags["candidate"],s) for s in clauses)
    retained=[s for s in clauses if not re.search(flags["declined"],s) and not re.search(flags["candidate"],s)]
    if len(retained)!=len(clauses):
        q="，".join(retained)
    def hit(k,s=q):
        return bool(re.search(flags[k],s))
    parts=[p for p in re.split(flags["parts"],q) if p]
    parts=[re.sub(flags["negPrefix"],"",p) for p in parts]
    # 视觉方向可以跨行业使用。单列的“风格选清晰工作台”不应把预约改成后台。
    chosen=""
    positive=[]
    for part in parts:
        label=re.sub(flags["stylePrefix"],"",part)
        if label!=part:
            key=next((k for k,meta in db["profiles"].items()
                      if label in (k,meta["name"]) or re.fullmatch(R["styles"][k],label)),None)
            if key:
                chosen=key
                continue
        if part and (not hit("neg",part) or hit("keptFeature",part)):
            positive.append(part)
    active="，".join(positive)
    focus=re.split(flags["focus"],active)[-1] or active
    narrow=any(hit("explicitEdit",p) for p in positive) or hit("forceOff")
    local=(hit("edit",active) or hit("pinned") or narrow) and not hit("wide") and not hit("bad")
    if hit("newPage",active) and not narrow:
        local=False
    print_only=(hit("static",active) and not hit("web",active)) or hit("brochure",active)
    protected=(not q.strip("，") or hit("onlybiz") or (hit("noBody") and not print_only) or (hit("nonui",active) and not hit("web",active)))
    mode="none" if protected else "print" if print_only and not (local and not hit("brochure")) else "edit" if local else "page"
    flat=hit("flat") or mode in ("print","none")
    tags=[k for k in ["noimg","offline","touch","preserve","keepcolor","outsideUI","noform","submit","confirmed","keeplayout"] if hit(k)]
    tags.extend(k for k in ["dark","light","clean","rare"] if hit(k,active))
    if pending:
        tags.append("candidate")
    if flat:
        tags.append("flat")
    scores=[]
    for t in R["tasks"]:
        evidence=[(v,re.search(pattern,active)) for v,pattern in t["weights"]]
        matches=[(v,m.group(0)) for v,m in evidence if m]
        if matches:
            scores.append((sum(x[0] for x in matches),t,list(dict.fromkeys(x[1] for x in matches))))
    scores.sort(key=lambda a:-a[0])
    tasks={t["id"]:t for t in R["tasks"]}
    score,task,why=scores[0] if scores else (0,tasks["generic"],[])
    if mode=="print":
        task=tasks["poster"]
    if task["id"]=="exhibit" and hit("noform"):
        task=tasks["gallery"]
    for tid,pattern,substitute in R.get("pairs",[]):
        if task["id"]==tid and re.search(pattern,active):
            task=tasks[substitute]
    look=chosen or next((k for k,pattern in R["styles"].items() if re.search(pattern,active)),task["style"])
    if style!="auto":
        look=style
    refs=[]
    base=""
    if mode=="none":
        look=""
    elif mode=="edit":
        look=""
        target=focus if hit("confirmed") or not hit("secondary",active) else active
        if hit("forceOff") and not target:
            target=q
        if hit("gameLink",target):
            tags.append("gameLink")
        for row in R["local"]:
            m=re.search(row["re"],target)
            if not m:
                continue
            if row["id"]=="motion" and flat and not hit("forceOff"):
                continue
            refs.extend(row["refs"])
            why=[m.group(0)]
            if not hit("secondary",target) or row["id"] in ("mapMove","navMove","reveal","vert","submit"):
                break
            if len(refs)>=3:
                break
        if not refs and hit("justStyle"):
            refs=["ui-layout@1","ui-type@1"]
        if not refs:
            why=[]
        if "ui-motion@1" in refs and hit("press",target) and not flat:
            refs.append("ui-feedback@1")
        if flat and hit("forceOff"):
            refs=[x for x in refs if not is_motion(db,x)]
            tags.append("remove")
    else:
        base=task["base"]
        if base:
            refs.append(base)
            for ref in db["records"][base]["members"]:
                if db["records"][ref]["kind"] in ("视觉风格","视觉布局","视觉方案"):
                    continue
                if ref in ("game-theme@1","event-registration-design-tokens@1"):
                    continue
                refs.append(ref)
        refs.append("ui-"+look+"@1")
        if mode=="page":
            if task["id"]=="exhibit":
                refs.extend(R["refs"]["extra"])
            for item in R["add"]:
                if task["id"] in item["except"] or not re.search(item["re"],active):
                    continue
                if hit("noform") and "event-registration-form@1" in item["refs"]:
                    continue
                refs.extend(item["refs"])
            if not flat and (hit("motionAsk",active) or look in ("story","play","poster","atlas")):
                refs.append("ui-motion@1")
            if look=="atlas" and not flat and re.search(r"地图|路线|站点",active):
                refs.append("reception-map-motion@1")
            if not hit("noimg") and look in ("object","gallery"):
                refs.append("ui-artwork@1")
        if mode=="print" or look in ("gallery","poster","story","atlas"):
            refs.append("ui-type@1")
    refs=list(dict.fromkeys(x for x in refs if not flat or not is_motion(db,x)))
    if mode in ("edit","none"):
        base=""
        task=tasks["generic"]
        score=0
    if mode=="none":
        why=[]
    motif=next((m["id"] for m in R["motifs"] if re.search(m["re"],active)),"") if look else ""
    return dict(motif=motif,brief=query,mode=mode,task=task["id"],base=base,style=look,refs=refs,why=why,
                flags=tags,score=score)

def is_motion(db,ref):
    return db["records"][ref]["kind"]=="动效" or ref=="ui-motion@1"


def assemble(db, plan):
    R, rows=db["rules"],db["records"]
    w=R["words"]
    tags,mode=plan["flags"],plan["mode"]
    task=next(x for x in R["tasks"] if x["id"]==plan["task"])
    p=db["profiles"].get(plan["style"])
    parts=["# 前端执行单 · "+R["names"][mode],plan["brief"],w["start"],w[mode]]
    checks=[]
    if "candidate" in tags:
        parts.append(w["candidate"])
    if "confirmed" in tags and mode!="none":
        parts.append(w["confirmed"])
    if mode=="none":
        if "outsideUI" in tags:
            parts.append(w["outsideUI"])
        checks.append("仅验证目标功能与原页面无变化。")
    elif mode=="edit":
        if not plan["refs"] and "remove" not in tags:
            parts.append(w["unknown"])
        if "remove" in tags:
            parts.append(w["noeffect"])
        for ref in plan["refs"]:
            item=rows[ref]
            parts.append(lines("## "+item["name"],item["rule"],item["usage"]))
            if item["test"]:
                checks.append(item["test"])
        if "gameLink" in tags:
            parts.append(w["gameLink"])
        checks.append(w["localcheck"])
    else:
        if mode=="page":
            parts.extend(["## "+task["name"],task["flow"]])
            if task["id"]=="generic":
                parts.append(w["fallback"])
            if "event-registration-form@1" in plan["refs"] and task["id"] not in ("register","exhibit"):
                parts.append(w["extra"])
            if "game-result-replay@1" in plan["refs"]:
                parts.append(w["gameKit"])
                checks.append(w["gameCheck"])
        cross=task["style"]!=plan["style"] or task["id"]=="generic"
        motif=next((m["line"] for m in R["motifs"] if m["id"]==plan["motif"]),"")
        if "keeplayout" in tags:
            parts.append(lines("## 保留版式",w["keeplayout"],w["static"] if mode=="print" else w["hierarchy"]))
            checks.append(w["posterInfo"] if mode=="print" else w["neutralCheck"])
        elif mode=="print":
            parts.append(lines("## "+p["name"],w["staticVisual"],w["staticLayout"],w["static"]))
            checks.append(w["posterInfo"])
        else:
            if cross:
                parts.append(lines("## "+p["name"],w["override"],w["universal"],p["type"],w["blend"],w["hierarchy"]))
            else:
                parts.append(lines("## "+p["name"],w["visual"],p["focus"],p["type"],p["grid"],p["mobile"],w["hierarchy"]))
            checks.append(w["neutralCheck"] if cross else p["check"])
        if motif and "keeplayout" not in tags:
            parts.append(motif)
        if "noimg" in tags:
            parts.append(w["staticNoimg" if mode=="print" else "noimg"])
        elif "keeplayout" in tags:
            parts.append(w["inform"])
        elif mode=="print" or cross:
            parts.append(w["staticArt"])
        else:
            parts.append(p["art"])
        if "keeplayout" not in tags:
            parts.append(w["staticAvoid"] if mode=="print" else w["inform"] if cross else p["avoid"])
        if "keepcolor" in tags or "preserve" in tags:
            parts.append(w["keep"])
        else:
            palette=R["dark"] if "dark" in tags else R["light"] if "light" in tags else p["colors"]
            parts.append("建议色值按底、正文、强调色、强调色上文字、浅层和辅助字排列，可按主题替换。\n"+"  /  ".join(palette))
        parts.append(w["staticInk" if mode=="print" else "ink"])
        if mode=="page" and "flat" not in tags:
            parts.append(lines("## 反馈与过渡",w["normalMotion"] if cross else p["motion"],w["motion"]))
        if mode=="page":
            checks.append(w["verify"])
    if mode!="none":
        for flag in ("touch","offline","dark","light","clean","rare"):
            if flag in tags and not (mode=="print" and flag in ("touch","offline")):
                parts.append(w["mobile" if flag=="touch" else flag])
        if mode=="edit" and "noimg" in tags and "ui-artwork@1" in plan["refs"]:
            parts.append(w["noimg"])
        if "flat" in tags and mode!="print":
            parts.append(w["off"])
            checks.append(w["offcheck"])
    if plan["refs"]:
        parts.append("## 加载范围\n"+w["taskchecked"]+"\n"+"\n".join("- "+ref+"　"+rows[ref]["name"]+"　"+rows[ref]["path"]+"/" for ref in plan["refs"]))
    if mode!="none":
        parts.append(w["limits"])
    parts.append("## 确认交付\n"+"\n".join("- "+s for s in checks+[w["failure"],w["finish"]]))
    return "\n\n".join(parts)+"\n"

def package(db,plan):
    """只导出命中的指令、示例和检查。超出用户范围的动态样例、无关原始文件不出包。"""
    prompt=assemble(db,plan)
    files={"AGENTS.md":prompt,"selection.json":json.dumps(plan,ensure_ascii=False,indent=2)+"\n"}
    tests=["# 实测单\n\n订单和 AGENTS.md 中的限制优先。仅验证实际实现的分支，未测项标明原因。"]
    for ref in plan["refs"]:
        row=db["records"][ref]
        folder=row["path"]+"/"
        for path,body in db["files"].items():
            if not path.startswith(folder):
                continue
            if path.endswith("demo.html") and (plan["mode"]!="page" or "flat" in plan["flags"] or "keeplayout" in plan["flags"]):
                continue
            if path.endswith("TOKENS.css") and any(s in plan["flags"] for s in ("preserve","keepcolor","dark","light")):
                continue
            if path.endswith("CHECKS.md"):
                tests.append("## "+ref+"\n\n"+body.strip())
            files[path]=body
    if plan["mode"]=="page":
        files["design/check-ui.mjs"]=db["files"]["design/check-ui.mjs"]
        if "game-result-replay@1" in plan["refs"]:
            for name in GAME_KIT:
                files[name]=db["files"][name]
        tests.append(db["rules"]["words"]["audit"])
    files["CHECKS.md"]="\n\n".join(tests)+"\n"
    return files

def pack(db,plan,target):
    files=package(db,plan)
    target.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(target,"x",ZIP_DEFLATED) as z:
        for name,content in files.items():
            z.writestr(name,content)
    return len(files)

def export_guide(root, included):
    """原编号导出仍尊重指定顺序，只给已有前端单加一段设计指导。"""
    db=data(root)
    R=db["rules"]
    w=R["words"]
    tasks=[t for t in R["tasks"] if t["base"] in included and t["id"]!="stock"]
    looks=[m for m in db["profiles"].values() if "ui-"+m["key"]+"@1" in included]
    ui=any(ref.startswith("ui-") or ref.split("@")[0] in {
        "active-tab-indicator","thumbnail-gallery","modal-detail","editorial-photo-layout",
        "bento-service-grid","chapter-title-reveal","game-theme","game-score-feedback",
        "reception-map-motion","reception-atlas-art","reception-paper-theme","reception-type-reveal",
        "reception-nav-micro-motion","reception-vertical-cover"} for ref in included)
    if not (tasks or looks or ui):
        return "", ""
    if not tasks and not looks:
        return "## 局部改动\n\n"+w["edit"],"# 局部回归\n\n"+w["localcheck"]
    p=looks[0] if len(looks)==1 else db["profiles"][tasks[0]["style"]] if tasks and not looks else {}
    text=lines("## 前端设计要求",w["page"],w["confirmed"],w["visual"],
               p.get("focus"),p.get("grid"),p.get("mobile"),w["ink"],w["hierarchy"],w["motion"],
               "仅在订单要求网页或界面时执行。仅静态或指定了禁动效时，直接使用静态终态。")
    return text,lines("# 前端回归",w["verify"],w["finish"])

def interactive(root=ROOT):
    brief=input("说出功能、风格、要保留的部分 > ")
    db=data(root,True)
    selection=classify(db,brief)
    print(assemble(db,selection))
    target=root/"exports"/("前端方案-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f")+".zip")
    pack(db,selection,target)
    print("给其他 AI 的包 ·",target)

def arguments(p):
    p.add_argument("brief",help="业务需求与限制条件")
    p.add_argument("--style",default="auto",help="auto 或视觉方向英文编号，局部调整不换主题")
    p.add_argument("--json",action="store_true",help="输出可读取的选择与理由")
    p.add_argument("--out",type=Path,help="另存为 Markdown 指令")
    p.add_argument("--pack",type=Path,help="另存为 ZIP，包含本单指令、代码、来源与验收单")

def execute(root,args):
    db=data(root,bool(args.pack))
    plan=classify(db,args.brief,args.style)
    prompt=assemble(db,plan)
    out=[p.resolve() for p in (args.out,args.pack) if p]
    if len(out)!=len(set(out)) or any(p.exists() or any(p.is_relative_to(root/x) for x in ("cases","elements","private-projects")) for p in out):
        raise ValueError("请使用不同、尚不存在且位于版本目录外的导出路径。")
    if args.pack:
        pack(db,plan,args.pack)
    if args.out:
        write_new(args.out,prompt)
    if args.json:
        print(json.dumps(plan,ensure_ascii=False,indent=2))
    elif not out:
        print(prompt)
    else:
        for p in out:
            print("已导出 ·",p)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    arguments(parser)
    try:
        execute(ROOT,parser.parse_args())
    except (OSError,CatalogError,ValueError) as error:
        parser.exit(1,f"未能生成 · {error}\n")
