"""前端积木浏览器回归测试，可选依赖 Playwright 与本地 Chromium。只打开自己的离线示例。"""
from pathlib import Path
import argparse
import re
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[1]
keys = ("gallery", "poster", "atlas", "object", "console", "story", "play", "service", "product", "chat")

def exercise(page, key):
    loc = page.locator
    def press(selector):
        loc(selector).click(timeout=2200)
    def contains(selector, text):
        expect(loc(selector)).to_contain_text(text, timeout=2200)
    if key == "gallery":
        press("#next")
        contains("#caption", "夜渡")
        contains("#sceneTitle", "白月")
        press("#prev")
        contains("#caption", "落日帆影")
        press("summary")
        expect(loc("details")).to_have_attribute("open", "")
    if key == "poster":
        press(".schedule button:nth-child(2)")
        contains("#time", "西厅")
        press(".schedule button:nth-child(3)")
        contains("#artists", "入夜合奏团")
        expect(loc("[aria-pressed=true]")).to_have_count(1)
    if key == "atlas":
        press("button.dot[data-stop='1']")
        contains("#detail", "旧书铺")
        press(".route [data-stop='2']")
        expect(loc(".dot[data-stop='2']")).to_have_attribute("aria-pressed", "true")
        expect(loc("#route")).to_have_attribute("stroke-dashoffset", "0")
        press(".route [data-stop='0']")
        expect(loc("#route")).to_have_attribute("stroke-dashoffset", "100")
    if key == "object":
        press("[aria-label=赤陶]")
        contains("#mat", "赤陶")
        press("summary")
        contains("#sku", "L–03–C")
        press("[aria-label=石墨]")
        contains("#lamptitle", "石墨")
        contains("#sku", "L–03–I")
    if key == "console":
        press(".filters button:nth-child(2)")
        contains("#total", "1,097")
        press(".bar:nth-child(2)")
        contains("#detail", "140 人次")
        press(".filters button:nth-child(3)")
        contains("#detail", "98 人次")
        press("summary")
        expect(loc("#rows tr")).to_have_count(8)
        contains("#rows tr[data-here=true]", "10:00")
    if key == "story":
        press("nav a:nth-child(3)")
        contains("#reading", "0.8")
        press("nav a:nth-child(1)")
        contains("#reading", "1.2")
        if page.viewport_size['width'] > 700:
            loc("#two").scroll_into_view_if_needed()
            contains("#reading", "2.8")
    if key == "play":
        press(".hot[data-item='2']")
        contains("#score", "0 / 3")
        press(".hot[data-item='0']")
        loc(".hot[data-item='0']").dispatch_event("click")
        contains("#score", "1 / 3")
        loc(".choices [data-item='2']").press("Enter")
        press(".hot[data-item='1']")
        contains("#clue", "信已送达")
        press("#reset")
        contains("#score", "0 / 3")
    if key == "product":
        press(".scope button:nth-child(2)")
        contains("#line","船")
        press("#toggle")
        contains("#kind","原话")
        press(".tabs button:nth-child(2)")
        contains("#line","二楼")
        contains("#kind","重点")
        expect(loc("#marker")).to_have_attribute("style", re.compile(r".*104px.*"))
    if key == "chat":
        press(".prompts button:nth-child(2)")
        contains("#answer","3 本")
        press("#cite")
        contains("#source","14 天")
        loc("#input").fill("停车收费吗？")
        loc("#input").press("Enter")
        contains("#answer","没有可靠答案")
        expect(loc("#cite")).to_be_hidden()
        press("#clear")
        loc("#input").press("Enter")
        expect(loc("#input")).to_be_focused()
        expect(loc("#error")).to_be_visible()
    if key == "service":
        press("#entry button")
        expect(loc("#error")).to_be_focused()
        press("#error a")
        expect(loc("#morning")).to_be_focused()
        press("#morning")
        loc("#people").select_option(label="3 人")
        press("#entry button")
        press("#edit")
        expect(loc("#people")).to_have_value("3 人")
        expect(loc("#morning")).to_be_checked()
        press("#entry button")
        press("#fail")
        press("#submit")
        contains("#error", "模拟保存失败")
        expect(loc("#done")).to_be_hidden()
        contains("#count", "3 人")
        press("#submit")
        loc("#submit").dispatch_event("click")
        contains("#receipt", "DEMO-001")
        press("#again")
        expect(loc("#morning")).not_to_be_checked()

def layout(page, label):
    overflow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 1, (label, "页面横向溢出", overflow)
    assert page.locator("h1").count() == 1, label

def check_studio(page,output):
    import zipfile
    import sys
    sys.path.insert(0,str(root))
    from scripts import design
    db=design.data(root,True)
    page.emulate_media(reduced_motion="no-preference")
    page.goto((root/design.DESIGN_PAGE).as_uri())
    loc=page.locator
    expect(loc("#styleTitle")).to_have_text("图录展陈")
    for width,height in [(1366,844),(1060,760),(820,800),(390,844),(320,700)]:
        page.set_viewport_size(dict(width=width,height=height))
        layout(page,width)
        if output:
            page.screenshot(path=output/f"studio-{width}.png",full_page=width<450)
    page.set_viewport_size(dict(width=1366,height=870))
    loc("#phone").click()
    expect(loc("#phone")).to_have_attribute("aria-pressed","true")
    frame=page.frame_locator("#art")
    frame.locator("#next").click()
    expect(frame.locator("#caption")).to_contain_text("夜渡")
    loc("#desk").click()
    loc("#expand").click()
    page.keyboard.press("Escape")
    expect(loc("body")).not_to_have_class("expanded")
    loc("#references").click()
    expect(loc("dialog a")).to_have_count(len(db["sources"]))
    page.keyboard.press("Escape")
    loc("#help").click()
    expect(loc("#dialogBody")).to_contain_text("AGENTS.md")
    loc("#close").click()
    loc("#examples").click()
    loc(".sample").filter(has_text="器物特写").click()
    expect(loc("#styleTitle")).to_have_text("器物特写")
    for key in keys:
        loc(f"button[data-style={key}]").click()
        expect(loc("#styleTitle")).to_have_text(db["profiles"][key]["name"])
        expect(loc("#purpose")).to_have_text("产品选择")
        expect(loc("#art")).to_have_attribute("title",db["profiles"][key]["name"]+" · "+db["profiles"][key]["tryIt"])
    loc("#auto").click()
    loc("[data-tab=details]").click()
    with page.expect_download() as event:
        loc("#refPanel .guide").click()
    assert event.value.path().read_text(encoding="utf8")==db["files"]["elements/ui-object/v1/demo.html"]
    for q in ("已定展览预约，风格选节奏海报，配色已定，放弃小游戏","已确定古城导览，布局已定，保留报名","古城导览，附找物小游戏","现有首页只加一个小游戏入口","只改标题字号，保留品牌色","做个美术馆预约页面，没有图片，不要动效","音乐节海报，竖版","请给产品官网做材质选择","只改报警时间","做一个简洁的展览网站，<img src=x onerror=print()>"):
        loc("#brief").fill(q)
        expect(loc("#zip")).to_be_disabled()
        loc("#run").click()
        plan=design.classify(db,q)
        if "keeplayout" in plan["flags"]:
            expect(loc("#hint")).to_contain_text("保留已定版式")
        elif "keepcolor" in plan["flags"] and plan["mode"]=="page":
            expect(loc("#hint")).to_contain_text("沿用指定配色")
        loc("[data-tab=prompt]").click()
        assert loc("#text").text_content()==design.assemble(db,plan),q
        assert not loc("#text img").count()
        with page.expect_download() as event:
            loc("#zip").click()
        with zipfile.ZipFile(event.value.path()) as z:
            want=design.package(db,plan)
            assert z.testzip() is None
            assert set(z.namelist())==set(want)
            for n,text in want.items():
                assert z.read(n).decode()==text,(n,q)
    page.set_viewport_size(dict(width=320,height=650))
    loc("#brief").fill("只改按钮动效，保留布局")
    loc("#brief").press("Control+Enter")
    expect(loc("#single")).to_be_visible()
    layout(page,"手机微调")
    for name in ["prompt","details","preview"]:
        loc("[data-tab="+name+"]").click()
        layout(page,name)
    print("设计室 · 预览、方向切换、文本安全、导出文件逐字一致",flush=True)

def inspect(output, studio=True):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 800}, accept_downloads=True)
        page.set_default_timeout(3500)
        errors, network = [], []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: network.append(r.url) if r.url.startswith("http") else None)
        page.route("http://**/*", lambda route: route.abort())
        page.route("https://**/*", lambda route: route.abort())
        if output:
            output.mkdir(exist_ok=True, parents=True)
        for key in keys:
            url = (root / "elements" / ("ui-" + key) / "v1" / "demo.html").as_uri()
            for width, height in [(1280,800),(820,740),(690,640),(390,844),(320,640)]:
                page.set_viewport_size({"width":width,"height":height})
                page.emulate_media(reduced_motion="reduce" if width < 390 else "no-preference")
                page.goto(url)
                layout(page,(key,width))
                helper=(root/"design/check-ui.mjs").read_text(encoding="utf8").replace("export function","function")
                checks=page.evaluate("()=>{"+helper+"\nreturn inspectLayout(document)}")
                defects=[s for s in checks["warnings"] if s["problem"]!="核对点击范围"]
                assert not defects,(key,width,defects)
                if output and width in (820,390):
                    page.screenshot(path=output/f"{key}-{width}.png")
                if width in (1280,320):
                    exercise(page,key)
                    layout(page,(key,width,"after"))
                if width < 390:
                    assert page.evaluate("document.getAnimations().length") == 0, key
                assert not errors and not network, (errors,network)
            print(key, "通过",flush=True)
        if studio:
            check_studio(page,output)
        assert not errors and not network, (errors,network)
        browser.close()
        print("已检查横向溢出、桌面和窄屏交互、减少动态效果、脚本错误与外部请求。")

if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screens", type=Path)
    parser.add_argument("--demos-only",action="store_true")
    args=parser.parse_args()
    inspect(args.screens, not args.demos_only)
