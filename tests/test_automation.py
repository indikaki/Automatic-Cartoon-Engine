"""No video, network, voice models or external media needed."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lotus"))
import batch
from plan import parse, plan


class Planner(unittest.TestCase):
    def test_existing_story(self):
        raw = (ROOT / "lotus/stories/forest-friends.json").read_text(encoding="utf8")
        story = plan(parse(raw))
        self.assertEqual(story, json.loads(raw))
        self.assertEqual(sum(len(s["dialogue"]) for s in story["scenes"]), 8)

    def test_sinhala(self):
        story = plan(parse("""**චරිත (Characters):**
1. **ටිකිරි (හාවා):** කඩිසර
**දර්ශනය 01: කැලෑව**
- **දර්ශනය (Visual):** ටිකිරි පැන එයි.
- **ටිකිරි:** "හා!"
**දර්ශනය 02: හවස් වරුව**
හැමෝම එකට: ඔව්!"""))
        a, b = story["scenes"]
        self.assertEqual(a["actors"][0]["action"], "hop")
        self.assertEqual(b["dialogue"][0]["speaker"], "හැමෝම")
        self.assertEqual(b["background"], "forest_sunset")

    def test_lake(self):
        self.assertNotIn("actors", plan(parse("Visual: Lotus Lake"))["scenes"][0])
        a = plan(parse("Scene 1: lake\nVisual: fish and bird"))["scenes"][0]
        self.assertEqual({x["action"] for x in a["actors"]}, {"jump","fly"})

    def test_first_visual_without_scene_heading(self):
        story = plan(parse("දර්ශනය (Visual): ගමේ කුරුල්ලා\nකිකී (ගිරවා): හා!"))
        self.assertEqual(story["scenes"][0]["background"], "village")
        self.assertEqual(len(story["scenes"][0]["actors"]), 1)

    def test_aliases(self):
        actors = plan(parse("Scene 1: forest\nVisual: a rabbit with a carrot"))["scenes"][0]["actors"]
        self.assertEqual([a["type"] for a in actors], ["rabbit"])

    def test_reject_bad_scene(self):
        for field, bad in [("duration", 200), ("actors", [{"type":"lion","x":"bad","y":1}]),
                           ("dialogue", [{"text":"Hello","voice":"invalid"}]),
                           ("actors", [{"type":"rabbit","action":"teleport"}])]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                plan({"scenes":[{"background":"park",field:bad}]})


class Queue(unittest.TestCase):
    def test_no_fallback(self):
        self.assertEqual(batch.jobs({}), [])
        with self.assertRaises(ValueError):
            batch.jobs({"GITHUB_EVENT_NAME":"workflow_dispatch", "SCRIPT":"  "})

    def test_manual(self):
        with tempfile.TemporaryDirectory() as tmp, patch("batch.render") as renderer:
            rows = batch.prepare(Path(tmp)/"queue", {"SCRIPT":"Visual: forest"})
            self.assertEqual(rows[0]["scenes"], 1)
            renderer.assert_not_called()

    def test_real_git_diff_and_partial_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = Path.cwd()
            try:
                os.chdir(tmp)
                def git(*args):
                    return subprocess.check_output(["git","-c","user.name=Test","-c",
                        "user.email=test@example.org", *args]).decode().strip()
                def commit():
                    git("add","-A")
                    git("commit","-qm","test")
                    return git("rev-parse","HEAD")
                git("init","-q")
                d = batch.STORIES
                d.mkdir(parents=True)
                original = d / "deleted.json"
                original.write_text("{}")
                before = commit()
                original.unlink()
                Path("lotus/code.py").touch()
                base = commit()
                self.assertEqual(batch.jobs({"BEFORE":before}), [])
                (d/"කතාව 1.txt").write_text("දර්ශනය 01: කැලෑව", encoding="utf8")
                commit()
                (d/"broken.md").write_text("Scene 1: nowhere")
                (d/"ignore.bin").touch()
                commit()
                rows = batch.prepare(Path("queue"), {"BEFORE":base})
                self.assertEqual(len(rows), 2)
                self.assertEqual(sum("error" in r for r in rows), 1)
                with patch("batch.render", side_effect=RuntimeError("simulated failure")) as draw:
                    result = batch.process(Path("queue"), Path("videos"))
                    draw.assert_called_once()
                    self.assertTrue(all("error" in r for r in result))
                    self.assertFalse(list(Path("videos").glob("*.mp4")))
            finally:
                os.chdir(old)


if __name__ == "__main__":
    unittest.main()
