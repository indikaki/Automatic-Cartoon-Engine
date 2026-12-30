"""Buffer transport for the Gravity Clash scheduled workflow. No third-party packages."""
import base64
import datetime as dt
import hashlib
import json
import os
import re
from collections import Counter
from pathlib import Path
import time
import urllib.error
import urllib.request

UTC = dt.timezone.utc
COLOMBO = dt.timezone(dt.timedelta(hours=5, minutes=30))
TARGET = "gravityclash"


def request(url, body, headers, retry=True):
    key = os.environ.get("BUFFER_API_KEY", "").strip()
    if not key:
        raise SystemExit("Missing BUFFER_API_KEY")
    req = urllib.request.Request(url, body, dict(headers, Authorization="Bearer " + key))
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=90) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            if not retry or exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise SystemExit(f"Buffer HTTP {exc.code} on {req.host}") from None
        except (OSError, ValueError):
            if not retry or attempt == 2:
                raise SystemExit("Buffer response uncertain. Check queue before retrying.") from None
        time.sleep(15 * (attempt + 1))


def api(query):
    data = request("https://api.buffer.com", json.dumps({"query": query}).encode(),
                   {"Content-Type": "application/json"}, not query.startswith("mutation"))
    if data.get("errors") or not data.get("data"):
        raise SystemExit("Buffer rejected GraphQL operation. Check scopes and API schema.")
    return data["data"]


def channel():
    matches = []
    for org in api("{ account { organizations { id } } }")["account"]["organizations"]:
        q = '{ channels(input:{organizationId:%s}) { id name service isDisconnected } }'
        for c in api(q % json.dumps(org["id"]))["channels"]:
            if c["service"].lower() == "tiktok" and c["name"].lower().lstrip("@") == TARGET:
                if c["isDisconnected"]:
                    raise SystemExit("Reconnect TikTok in Buffer")
                matches.append((org["id"], c["id"]))
    if len(matches) != 1:
        raise SystemExit("Expected exactly one connected @gravityclash TikTok channel")
    print("Verified TikTok @gravityclash", flush=True)
    return matches[0]


def upload(org, file):
    def encoded(s):
        return base64.b64encode(s.encode()).decode()
    body = file.read_bytes()
    if not 0 < len(body) < 100000000 or body[4:8] != b"ftyp":
        raise SystemExit("Unexpected MP4 format or size")
    data = request("https://uploads.buffer.com/uploads", body, {
        "Content-Type": "application/offset+octet-stream",
        "Tus-Resumable": "1.0.0",
        "Upload-Length": str(len(body)),
        "Upload-Metadata": "filename " + encoded(file.name) + ",organizationId " + encoded(org)
    }, retry=False)
    if data.get("type") != "video" or data.get("status") != "ready" or not data.get("id"):
        raise SystemExit("Buffer did not confirm a ready video")
    print("Validated MP4 upload to Buffer", flush=True)
    return data["id"]


def recent(org, cid):
    """Read every page, including failed/in-flight/draft posts. Fail closed."""
    q = """{ posts(first:50%s,input:{organizationId:%s,filter:{
        channelIds:[%s],status:[sent,scheduled,sending,error,draft,needs_approval]}}) {
        edges { node { id text status dueAt } }
        pageInfo { hasNextPage endCursor } } }"""
    posts, cursors, cursor = [], set(), ""
    while True:
        page = api(q % (cursor, json.dumps(org), json.dumps(cid)))["posts"]
        posts.extend(e["node"] for e in page["edges"])
        info = page["pageInfo"]
        if not info["hasNextPage"]:
            return posts
        end = info["endCursor"]
        if not end or end in cursors:
            raise SystemExit("Buffer pagination did not advance. No posts created.")
        cursors.add(end)
        cursor = ",after:" + json.dumps(end)


def parse_time(value):
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00")) if value else None


def marker(day, slot):
    return f"#GC{day:%y%m%d}R{slot}"


def due_at(day, slot):
    return dt.datetime.combine(day + dt.timedelta(days=1), dt.time((12,18,22)[slot-1]), COLOMBO)


def tags(text):
    return set(re.findall(r"#[A-Za-z0-9]+", text or ""))


def audit(posts):
    counts = Counter(p["status"] for p in posts)
    print("Buffer statuses:", dict(counts), flush=True)
    counts_by_tag = Counter(t for p in posts for t in tags(p["text"])
                            if re.fullmatch(r"#GC\d{6}R[123]|#GClip[0-9a-f]{16}", t))
    duplicates = sorted(t for t, n in counts_by_tag.items() if n > 1)
    if duplicates:
        print("WARNING duplicate markers:", ", ".join(duplicates), flush=True)
    early = []
    for p in posts:
        delivery_tags = sorted(t for t in tags(p["text"]) if re.fullmatch(r"#GC\d{6}R[123]", t))
        if not delivery_tags:
            continue
        if p["status"] == "error":
            print("WARNING Buffer failed post:", " ".join(delivery_tags), flush=True)
        due = parse_time(p.get("dueAt"))
        print("Batch record:", " ".join(delivery_tags), "status=" + p["status"],
              "due=" + str(p.get("dueAt")), flush=True)
        if p["status"] == "sent":
            for tag in delivery_tags:
                try:
                    expected_day = dt.datetime.strptime("20" + tag[3:9], "%Y%m%d").date()
                except ValueError:
                    print("WARNING invalid batch date:", tag, flush=True)
                    continue
                expected_due = due_at(expected_day, int(tag[-1]))
                if expected_due > dt.datetime.now(UTC) or (due and due > dt.datetime.now(UTC)):
                    early.append(tag)
    if early:
        print("WARNING future-due posts marked sent:", ", ".join(early), flush=True)
    return early


def existing(posts, day, slot, digest=None):
    expected = marker(day, slot)
    matched = [p for p in posts if expected in tags(p["text"]) or
               (digest and digest in tags(p["text"]))]
    if not matched:
        return False
    if len(matched) != 1:
        raise SystemExit("Duplicate records found for " + expected + "; review in Buffer.")
    post = matched[0]
    if expected not in tags(post["text"]):
        raise SystemExit("Clip was used on another date. Not reposting " + expected)
    if post["status"] not in ("scheduled", "sent", "sending"):
        raise SystemExit("Existing post requires review: " + expected + " status=" + post["status"])
    due = parse_time(post.get("dueAt"))
    if due != due_at(day, slot):
        raise SystemExit("Existing post time differs from intended slot: " + expected)
    if post["status"] == "sent" and due > dt.datetime.now(UTC):
        raise SystemExit("Buffer marked a future post sent; no new posts created.")
    print("Skipping existing", expected, post["status"], flush=True)
    return True


def batch_day():
    return dt.date.fromisoformat(os.environ.get("BATCH_DAY") or
        dt.datetime.now(COLOMBO).date().isoformat())


def write_output(key, value):
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            print(f"{key}={value}", file=out)


def schedule(cid, text, asset, due):
    q = """mutation { createPost(input:{
       channelId:%s text:%s schedulingType:automatic mode:customScheduled dueAt:%s
       assets:[{video:{id:%s}}]
    }) { ... on PostActionSuccess { post { id dueAt status } } ... on MutationError { message } } }"""
    result = api(q % tuple(map(json.dumps, (cid, text, due, asset))))["createPost"]
    if not (result or {}).get("post", {}).get("id"):
        raise SystemExit("Buffer declined scheduling. Check publishing permissions or queue limits.")
    post = result["post"]
    if post["status"] != "scheduled" or parse_time(post["dueAt"]) != parse_time(due):
        raise SystemExit("Buffer returned unexpected status/time; verify before any retry.")
    print("Scheduled @gravityclash", post["dueAt"], flush=True)


def main():
    mode = os.getenv("DELIVERY", "audit")
    if mode not in ("audit", "preflight", "schedule"):
        raise SystemExit("Unsupported delivery mode; no posts created.")
    org, cid = channel()
    posts = recent(org, cid)
    early = audit(posts)
    if mode == "audit":
        return
    day = batch_day()
    if early:
        raise SystemExit("Buffer timing anomaly; review future-due sent posts before publishing.")
    pending = [slot for slot in (1,2,3) if not existing(posts, day, slot)]
    if mode == "preflight":
        write_output("day", day.isoformat())
        write_output("seed", day.strftime("%Y%m%d"))
        write_output("needed", "true" if pending else "false")
        print("Remaining slots:", pending)
        return
    files = sorted(Path("videos").glob("*.mp4"))
    if len(files) != 3 or any(f.is_symlink() for f in files):
        raise SystemExit("Expected three verified videos")
    for slot, file in enumerate(files, 1):
        digest = "#GClip" + hashlib.sha256(file.read_bytes()).hexdigest()[:16]
        if existing(posts, day, slot, digest):
            continue
        due = due_at(day, slot)
        if due <= dt.datetime.now(UTC) + dt.timedelta(minutes=5):
            raise SystemExit("Stale slot. No late or duplicate posting.")
        caption = file.with_suffix(".txt").read_text().strip()
        text = f"{caption} {marker(day, slot)} {digest}"
        # Read/write failures are not retried blindly. Next backup re-reads Buffer.
        asset = upload(org, file)
        schedule(cid, text, asset, due.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"))
        posts.append({"text":text, "status":"scheduled", "dueAt":due.isoformat()})
    # Confirm persisted state independently of mutation response.
    verified = recent(org, cid)
    if not all(existing(verified, day, slot) for slot in (1,2,3)):
        raise SystemExit("Buffer did not retain all three slots; next backup will reconcile.")
    print("PASS all three slots verified in Buffer.")


if __name__ == "__main__":
    main()
