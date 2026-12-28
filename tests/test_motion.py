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

    def test_speaker_listener_and_camera(self):
        from staging import attention_track, camera, preview_dialogue
        scenes = plan(parse((ROOT / "lotus/stories/forest-friends.json").read_text()))["scenes"]
        code = drawing_source((ROOT / "lotus/lake.cpp").read_text())
        code += "\nvoid expressions(double t,double u){"
        for mode,scene in enumerate(scenes):
            cues=preview_dialogue(scene,scene["duration"])
            self.assertEqual(len(cues),len(scene["dialogue"]))
            code += "{"+camera(scene,mode)
            for actor in scene["actors"]:
                code += attention_track(actor, scene, cues)
            code += "cairo_restore(c);}"
        code += "}"
        subprocess.run(["g++","-std=c++17","-x","c++","-fsyntax-only","-"],input=code,text=True,check=True)
        scene=scenes[1]
        cues=preview_dialogue(scene,scene["duration"])
        listeners=attention_track(scene["actors"][0],scene,cues)
        self.assertIn("720.0,220.0,false,1",listeners)
        self.assertIn("true,1",listeners)
        self.assertIn("blend",camera(scene,1))
        self.assertEqual(camera(dict(scene,camera=False),1),"cairo_save(c);")

    def test_dialogue_smoothing(self):
        source=drawing_source((ROOT / "lotus/lake.cpp").read_text())
        body=source[source.index("struct Performance"):source.index("Performance acting;")]
        test="""#include <cassert>
using D=double;
D eased(D x){return x<=0?0:x>=1?1:x*x*(3-2*x);}
"""+body+"""
int main(){
 for(int i=0;i<120;i++){
  D t=i/30.;
  Performance listener, speaker;
  listener.cue(t,1,2,700,230,false,1,0);
  speaker.cue(t,1,2,400,450,true,1,0);
  assert(listener.speaking==0);
  assert(listener.weight>=0&&listener.weight<=1);
  if(t<.85||t>2.4)assert(listener.weight==0);
  if(t>1.3&&t<2)assert(listener.targetX==700&&speaker.speaking==1);
 }
}"""
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"acting"
            subprocess.run(["g++","-std=c++17","-x","c++","-","-o",str(path)],input=test,text=True,check=True)
            subprocess.run([str(path)],check=True)

    def test_separate_instructions(self):
        for visual in ("forest bear walks right, rabbit hops left",
                       "කැලෑවේ වලසා දකුණට ඇවිදිනවා. හාවා වමට පනිනවා"):
            cast = {a["type"]:a for a in plan(parse(visual))["scenes"][0]["actors"]}
            self.assertLess(cast["rabbit"]["dx"],0)
            self.assertGreater(cast["bear"]["dx"],0)
            self.assertEqual(cast["rabbit"]["action"],"hop")
            self.assertEqual(cast["bear"]["action"],"walk")

    def test_depth_direction(self):
        for visual,sign in (("forest deer walks away",-1),("forest lion walks toward camera",1)):
            actor=plan(parse(visual))["scenes"][0]["actors"][0]
            self.assertEqual(actor["dx"],0)
            self.assertGreater(actor["dy"]*sign,0)
