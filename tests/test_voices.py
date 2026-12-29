import unittest,sys,wave,tempfile,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'lotus'))
from episodes import episode
from voiceset import profile, filters
from lips import marks,poses

class Voices(unittest.TestCase):
 def test_cast(self):
    story=episode(1)
    profiles={l["speaker"]:profile(s,l)[:2] for s in story['scenes'] for l in s["dialogue"]}
    self.assertEqual(len(set(profiles.values())),3)
 def test_controls(self):
    self.assertRaises(ValueError,profile,{},dict(text="x",pitch=5))
    self.assertEqual(profile({},dict(text="x",voice="ashoka"))[0],"ashoka")
 def test_lips(self):
    self.assertEqual({x for x,_ in marks("මා ඕ ඊ")},{"open","seal","wide","round"})
    with tempfile.TemporaryDirectory() as d:
        file=Path(d)/"v.wav"
        with wave.open(str(file),"wb") as w:
            w.setparams((1,2,48000,0,'NONE','NONE'))
            w.writeframes(b'\0\0'*16000+b'\x10\x10'*32000)
        jaw,shape=poses(file,30,[("a",0.,1.)],[dict(text="ඕ ඊ")])
        self.assertEqual(max(jaw[:9]),0)
        self.assertGreater(max(shape),.7)
        self.assertLess(min(shape),-.7)
