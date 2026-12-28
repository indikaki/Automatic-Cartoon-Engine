from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lotus"))
from generate import number
from plan import parse, plan
from staging import drawing_source, stage


class MotionTests(unittest.TestCase):
    def test_ground_contact_and_touchdown(self):
        with tempfile.TemporaryDirectory() as folder:
            exe = Path(folder) / "motion"
            subprocess.run(["g++", "-std=c++17", str(ROOT / "tests/motion.cpp"), "-o", str(exe)],check=True)
            subprocess.run([str(exe)],check=True)

    def test_compile_all_four_scenes_without_rendering(self):
        script = parse((ROOT / "lotus/stories/forest-friends.json").read_text())
        source = drawing_source((ROOT / "lotus/lake.cpp").read_text())
        source += "void test_poses(double t){"
        for i, scene in enumerate(plan(script)["scenes"]):
            for actor in scene["actors"]:
                k = ["bear","rabbit","lion","parrot","deer"].index(actor["type"])
                action = ["idle","hop","pull","clap","walk"].index(actor["action"])
                branch, call = stage(actor,k,action,"0",i,scene.get("rescue",False),number)
                if k==3:
                    self.assertIn("branch(",branch)
                    self.assertIn("forest_bird(",call)
                source += branch + call
        subprocess.run(["g++","-std=c++17","-x","c++","-fsyntax-only","-"],input=source+"}",text=True,check=True)

    def test_walk_direction(self):
        for description in ("කැලෑවේ වලසා වමට ඇවිදිනවා","forest bear walking left"):
            a=plan(parse(description))["scenes"][0]["actors"][0]
            self.assertEqual(a["action"],"walk")
            self.assertLess(a["dx"],0)
