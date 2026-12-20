"""前端选择、输出范围、跨端一致性与本地代码回归。"""
from pathlib import Path
import hashlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import design
from scripts.build_design_page import render
from catalog import text_file,export

def checksum(value):
    return hashlib.sha256(value.encode("utf8")).hexdigest()

class DesignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db=design.data(ROOT,True)
        cls.orders=json.loads(text_file(ROOT/"tests/design-orders.json"))
    def select(self,text,style="auto"):
        return design.classify(self.db,text,style)

    def test_conversation(self):
        self.assertGreaterEqual(len(self.orders),100)
        for row in self.orders:
            q,job,style,extra,flags=(row+["",""])[:5]
            with self.subTest(q=q):
                p=self.select(q)
                self.assertEqual(job,p["task"] if p["mode"]=="page" else p["mode"])
                self.assertEqual(style,p["style"])
                ids={r.split("@")[0] for r in p["refs"]}
                for requested in extra.split():
                    self.assertTrue(set(requested.split("|")) & ids)
                self.assertTrue(set(flags.split())<=set(p["flags"]))
                self.assertEqual(len(p["refs"]),len(set(p["refs"])))
                self.assertTrue(set(p["refs"])<=self.db["records"].keys())
                if p["mode"] in ("none","edit"):
                    self.assertFalse(p["base"] or p["style"])
                if "flat" in p["flags"]:
                    self.assertFalse(any(design.is_motion(self.db,r) for r in p["refs"]))

    def test_multiple_styles_and_different_functions(self):
        full="美术馆摄影展预约官网，有真实报名接口"
        for key,p in self.db["profiles"].items():
            result=self.select(full,key)
            self.assertEqual(result["style"],key)
            self.assertEqual(result["base"],"street-exhibition-page@1")
            self.assertIn("check-before-submit@1",result["refs"])
            self.assertIn("event-registration-states@1",result["refs"])
            docs=design.package(self.db,result)
            self.assertEqual([f for f in docs if f.endswith("demo.html")],["elements/ui-"+key+"/v1/demo.html"])
            self.assertEqual(self.select(p["example"])["style"],key)
            self.assertIn("design/check-ui.mjs",docs)
            self.assertEqual(self.select("只改字体",key)["refs"],["ui-type@1"])
        self.assertNotIn("event-registration-form@1",self.select("看板管理预约记录")["refs"])
        self.assertNotIn("ui-color@1",self.select("只调整标题字号，配色保留")["refs"])

    def test_constraints_and_files(self):
        for brief in ("只改字号","只改报警时间","做一张演出海报","做个无动画的音乐节官网","只把动效关掉"):
            p=self.select(brief);files=design.package(self.db,p)
            self.assertFalse(any(n.endswith("demo.html") for n in files))
            self.assertNotIn("ui-motion@1",p["refs"])
            self.assertIn(brief,files["AGENTS.md"])
        p=self.select("产品详情页，沿用原品牌色")
        self.assertFalse(any(n.endswith("TOKENS.css") for n in design.package(self.db,p)))
        self.assertNotIn("建议色值",design.assemble(self.db,p))
        self.assertRaises(ValueError,self.select," ")
        self.assertRaises(ValueError,self.select,"超"*3001)
        self.assertRaises(ValueError,self.select,"展览预约网页","undefined")

    def test_a_local_plan_has_no_global_theme(self):
        for brief in ("只给按钮加动效","只换标题字体","只加相册，其他都别动"):
            p=self.select(brief)
            names=design.package(self.db,p)
            self.assertFalse(any(n.startswith("cases/") or n.endswith(("TOKENS.css","demo.html")) for n in names))
        self.assertFalse(self.select("只改后端，保持界面原样")["refs"])

    def test_embedded_game_and_entrance_are_distinct(self):
        for text in ("古城导览，附找物小游戏","限时点灯小游戏","垃圾分类游戏","做一个无动效的寻宝页面"):
            plan=self.select(text)
            files=design.package(self.db,plan)
            self.assertTrue(set(design.GAME_KIT)<=files.keys(),text)
            self.assertIn("createGame",files["AGENTS.md"])
            for name in design.GAME_KIT:
                self.assertEqual(files[name],text_file(ROOT/name))
        for text in ("现有页面加一个小游戏入口","只改游戏得分反馈","街区导览地图不要小游戏",
                     "艺术展网站，小游戏不用做，只要看展品","给我做个街区地图，不带找物小游戏",
                     "音乐节网页，别加寻宝","仅制作游戏主题海报"):
            plan=self.select(text)
            files=design.package(self.db,plan)
            self.assertFalse(set(design.GAME_KIT)&files.keys(),text)
            self.assertNotIn("game-result-replay@1",plan["refs"],text)
        plan=self.select("只给首页加一个游戏入口")
        self.assertEqual(plan["refs"],["ui-feedback@1"])
        self.assertIn("目标路由",design.assemble(self.db,plan))

    def test_pass_on_confirmed_choices(self):
        for text in (
            "已定古城导览，沿用城市画报，放弃小游戏，离线使用",
            "音乐节网页，排除：找物小游戏、报名表、地图联动。只展示节目单",
            "古城导览，小游戏方案已否决",
        ):
            plan=self.select(text)
            self.assertFalse(any(r.startswith("game-") for r in plan["refs"]),text)
            self.assertFalse(set(design.GAME_KIT)&design.package(self.db,plan).keys())
            self.assertIn(text,design.assemble(self.db,plan))
        excluded=self.select("音乐节网页，排除：找物小游戏、报名表、地图联动。只展示节目单")
        self.assertFalse(any(r.startswith(("event-registration-","reception-map-")) for r in excluded["refs"]))
        plan=self.select("方案已确认，做音乐节预约网页，已定配色和布局，请直接实现")
        prompt=design.assemble(self.db,plan)
        self.assertNotIn("建议色值",prompt)
        self.assertIn(self.db["rules"]["words"]["keeplayout"],prompt)
        self.assertNotIn(self.db["profiles"]["poster"]["grid"],prompt)
        self.assertFalse(any(f.endswith("TOKENS.css") for f in design.package(self.db,plan)))
        self.assertNotIn("dark",self.select("产品详情网页，放弃深色模式")["flags"])
        self.assertNotIn("flat",self.select("展览预约，已选图录展陈，已否决方案：无动画海报")["flags"])
        text="已选报名方案和按钮动画，本次只改标题字体和间距"
        self.assertEqual(set(self.select(text)["refs"]),{"ui-type@1","ui-layout@1"})
        self.assertIn(self.db["rules"]["words"]["confirmed"],design.assemble(self.db,self.select(text)))

    def test_export_no_collision(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"交给 AI.zip"
            p=self.select("报名表，提交失败可以重试")
            design.pack(self.db,p,out)
            self.assertRaises(FileExistsError,design.pack,self.db,p,out)
            with zipfile.ZipFile(out) as source:
                self.assertIsNone(source.testzip())
                self.assertEqual(json.loads(source.read("selection.json")),p)
                for f in source.namelist():
                    self.assertNotIn("..",f)
                    self.assertNotIn("private-projects",f)
                    self.assertFalse(Path(f).is_absolute())
                    self.assertNotIn("orders/",f)
                    self.assertNotIn("D:\\",source.read(f).decode("utf8"))
        self.assertNotIn("private-projects",str(list(self.db["files"])))

    def test_index_and_page(self):
        index=json.loads(text_file(ROOT/"AI-INDEX.json"))
        self.assertTrue((ROOT/index["design"]["start"]).is_file())
        self.assertEqual(set(self.db["profiles"]),set(index["design"]["directions"]))
        for e in index["elements"]:
            if "design" not in e: continue
            self.assertTrue((ROOT/e["design"]["code"]).is_file())
            if "demo" in e:self.assertTrue((ROOT/e["demo"]).is_file())
        self.assertEqual(text_file(ROOT/design.DESIGN_PAGE),render())
        self.assertEqual(len(self.db["sources"]),16)

    def test_old_export_is_scoped(self):
        if not (ROOT/"catalog.sqlite").is_file():
            self.skipTest("还没有重建 SQLite")
        with tempfile.TemporaryDirectory() as tmp,redirect_stdout(io.StringIO()):
            for key,expected in [("web-gallery","前端设计要求"),("active-tab-indicator","局部改动"),("street-exhibition-page","前端设计要求"),("answer-with-source","")]:
                prompt=Path(tmp)/(key+".md")
                export(ROOT,[key],prompt)
                text=text_file(prompt)
                if expected:self.assertIn(expected,text)
                else:self.assertNotIn("前端设计要求",text)

    @unittest.skipUnless(shutil.which("node"),"Node 未安装，跳过跨端校对")
    def test_browser_and_python_identical(self):
        examples=[(r[0],"auto") for r in self.orders]+[("音乐节报名预约页面",k) for k in self.db["profiles"]]
        payload=[]
        for q,style in examples:
            plan=self.select(q,style)
            files=design.package(self.db,plan)
            payload.append(dict(q=q,style=style,want=plan,brief=checksum(design.assemble(self.db,plan)),
                                files={key:checksum(val) for key,val in files.items()}))
        proc=subprocess.run(["node",str(ROOT/"tests/design_core.cjs")],cwd=ROOT,capture_output=True,
                            input=json.dumps(dict(db=self.db,orders=payload),ensure_ascii=False).encode("utf8"),timeout=45)
        self.assertEqual(proc.returncode,0,proc.stderr.decode("utf8",errors="replace")[:1200])
        self.assertIn(str(len(examples)),proc.stdout.decode("utf8"))

if __name__=="__main__":
    unittest.main()
