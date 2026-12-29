import subprocess,sys,unittest,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/"lotus"
sys.path.insert(0,str(ROOT))
from staging import drawing_source
from episodes import episode

class ContactTests(unittest.TestCase):
    def test_continuity(self):
        scenes=episode(1)['scenes']
        for left,right in zip(scenes,scenes[1:]):
            pos={a['type']:a['x']+a.get('dx',0) for a in left['actors']}
            for a in right['actors']:
                if a['type'] in pos:self.assertEqual(pos[a['type']],a['x'])
    def test_grip_per_frame(self):
        src=drawing_source((ROOT/'lake.cpp').read_text())+(ROOT/'direction.hpp').read_text()+(ROOT/'kite.hpp').read_text()+r"""
#include <cassert>
int main(){
 // Check all three other props at catch and transfer.
 trackObject(2,5,1.62,.5);assert(abs(ox-827)<.1&&abs(oy-604)<.1);
 trackObject(2,5,2.4,.75);assert(abs(oy-566)<.1);
 trackObject(2,6,2.4,.6);assert(abs(ox-665)<.1&&abs(oy-566)<.1);
 trackObject(3,5,2.4,.75);assert(abs(ox-81-665)<.1&&abs(ox+81-827)<.1&&abs(oy-513)<.1);
 trackObject(4,5,2.4,.75);assert(abs(ox-827)<.1&&abs(oy-484)<.1);
 for(int i=0;i<174;i++){
  D t=i/30.;
  kite.sample(5,t,23.6+t);
  assert(kite.y>65 && kite.x<880);
  if(t>=1.52&&t<=4.07){
    assert(abs(kite.bx-kite.hx)<.01 && abs(kite.by+32-kite.hy)<.01);
  }
  if(t>=3.71)assert(abs(kite.hx-(914-77*1.13))<.1&&abs(kite.hy-524)<.1);
  if(t>4.07 && kite.by<kite.y+72)assert(kite.bx-kite.x>96);
  if(i){
   KiteRig prev;prev.sample(5,t-1./30.,23.6+t-1./30.);
   assert(hypot(prev.bx-kite.bx,prev.by-kite.by)<20);
  }
 }
}
"""
        with tempfile.TemporaryDirectory() as d:
            exe=Path(d)/"check"
            subprocess.run(["g++","-x","c++","-","-l:libcairo.so.2","-o",str(exe)],input=src,text=True,check=True)
            subprocess.run([str(exe)],check=True)
