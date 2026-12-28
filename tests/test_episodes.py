import sys, unittest, tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'lotus'))
from episodes import episode,select
from direction import direction
class AutoStories(unittest.TestCase):
    def test_catalog(self):
        seen=set()
        for i in range(1,17):
            story=episode(i)
            scenes=story["scenes"]
            self.assertEqual(len(scenes),8)
            seen.add((story["title"],scenes[1]["actors"][0]["type"],scenes[4]["actors"][1]["type"]))
            for s in scenes:
                self.assertTrue(direction(s,0,[])[1])
                for line in s["dialogue"]:
                    self.assertIn(line["speaker"],[a["speaker"] for a in s["actors"]])
        self.assertEqual(len(seen),16)
    def test_inbox(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            self.assertIsNone(select(17,p))
            (p/'017.json').write_text('{"title":"new","scenes":[{"background":"forest_waterfall","actors":[]}]}')
            self.assertEqual(select(17,p)['title'],'new')
            (p/'017.txt').touch()
            with self.assertRaises(ValueError):select(17,p)
    def test_receipts(self):
        from queue_episode import choose
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            seen=set()
            for _ in range(4):
                k,data=choose(p,seen)
                self.assertNotIn(k,seen)
                seen.add(k)
            self.assertIsNone(choose(p,seen))
            (p/'022.json').write_text(data)
            self.assertIsNone(choose(p,seen))
            (p/'022.json').write_text(data.replace('පියාඹන මල','අලුත් නම'))
            self.assertIsNotNone(choose(p,seen))
