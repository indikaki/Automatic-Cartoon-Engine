"""Plan changed scripts, then render only the validated queue."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from generate import render
from plan import parse, plan

STORIES = Path("lotus/stories")
SUFFIXES = {".json", ".txt", ".md"}


def jobs(env):
    if env.get("GITHUB_EVENT_NAME") == "workflow_dispatch" or env.get("SCRIPT"):
        if not env.get("SCRIPT", "").strip():
            raise ValueError("Enter a script. No default story will be rendered.")
        return [("manual", None)]
    before = env.get("BEFORE", "")
    if not before:
        return []
    if not before.strip("0"):
        cmd = ["git", "ls-files", "-z", "--", str(STORIES)]
    else:
        cmd = ["git", "diff", "--name-only", "--no-renames", "-z",
               "--diff-filter=AMT", before, "HEAD", "--", str(STORIES)]
    paths = subprocess.check_output(cmd).split(b"\0")
    return [(os.fsdecode(p), Path(os.fsdecode(p))) for p in paths
            if p and Path(os.fsdecode(p)).suffix.lower() in SUFFIXES]


def prepare(queue, env):
    queue.mkdir(parents=True, exist_ok=False)
    records = []
    for index, (name, path) in enumerate(jobs(env), 1):
        record = {"source": name}
        try:
            if path is None:
                raw = env["SCRIPT"]
            else:
                if path.is_symlink() or not path.resolve().is_relative_to(STORIES.resolve()):
                    raise ValueError("Script must be a regular story file")
                raw = path.read_text(encoding="utf-8-sig")
            story = plan(parse(raw))
            stem = f"story-{index:03d}"
            (queue / (stem + ".json")).write_text(
                json.dumps(story, ensure_ascii=False, indent=2), encoding="utf-8")
            record.update(stem=stem, scenes=len(story["scenes"]))
        except (ValueError, TypeError, KeyError, AttributeError, OSError) as exc:
            record["error"] = str(exc)
        records.append(record)
        print(json.dumps(record, ensure_ascii=False), flush=True)
    (queue / "manifest.json").write_text(json.dumps(records), encoding="utf-8")
    return records


def process(queue, out):
    records = json.loads((queue / "manifest.json").read_text(encoding="utf-8"))
    out.mkdir(exist_ok=True)
    for row in records:
        if "error" in row:
            continue
        stem = row["stem"]
        try:
            story = json.loads((queue / (stem + ".json")).read_text(encoding="utf-8"))
            with tempfile.TemporaryDirectory(dir=out) as tmp:
                movie = Path(tmp) / "movie.mp4"
                render(story, movie)
                subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(movie),
                                "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"], check=True)
                movie.replace(out / (stem + ".mp4"))
            row["video"] = stem + ".mp4"
        except (OSError, subprocess.SubprocessError, ValueError, RuntimeError, KeyError, TypeError) as exc:
            row["error"] = str(exc)
            print(json.dumps(row, ensure_ascii=False), file=sys.stderr)
    (out / "results.json").write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    return records


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("stage", choices=["prepare", "render", "check"])
    cli.add_argument("path", type=Path)
    args = cli.parse_args()
    if args.stage == "check":
        story = plan(parse(args.path.read_text(encoding="utf-8-sig")))
        print(json.dumps(story, ensure_ascii=False, indent=2))
        return 0
    if args.stage == "prepare":
        records = prepare(args.path, os.environ)
        count = sum("stem" in r for r in records)
        if os.getenv("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
                print(f"count={count}", file=f)
        if count and os.getenv("CHECK_ONLY") != "true":
            return 0  # Report partial failures after rendering valid stories.
    else:
        records = process(args.path, Path("videos"))
    return int(any("error" in r for r in records))


if __name__ == "__main__":
    sys.exit(main())
