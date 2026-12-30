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
    for post in posts:
        if post.get("status") in ("scheduled", "sending", "error", "draft", "needs_approval"):
            print("Queue entry:", post.get("id"), "status=" + str(post.get("status")),
                  "due=" + str(post.get("dueAt")), flush=True)
    counts_by_tag = Counter(t for p in posts for t in tags(p["text"])
                            if re.fullmatch(r"#GC(?:V2)?\d{6}R[123]|#GClip[0-9a-f]{16}", t))
    duplicates = sorted(t for t, n in counts_by_tag.items() if n > 1)
    if duplicates:
        print("WARNING duplicate markers:", ", ".join(duplicates), flush=True)
    early = []
    for p in posts:
        delivery_tags = sorted(t for t in tags(p["text"]) if re.fullmatch(r"#GC(?:V2)?\d{6}R[123]", t))
        if not delivery_tags:
            continue
        if p["status"] == "error":
            print("WARNING Buffer failed post:", " ".join(delivery_tags), flush=True)
        due = parse_time(p.get("dueAt"))
        print("Batch record:", " ".join(delivery_tags), "status=" + p["status"],
              "due=" + str(p.get("dueAt")), flush=True)
        if p["status"] == "sent":
            for tag in delivery_tags:
                if tag.startswith("#GCV2"):
                    continue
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


def scheduled_due(day, slot):
    """Today's scheduled TikTok slot; due_at() is relative to the generation day."""
    return due_at(day - dt.timedelta(days=1), slot)


def enqueue_existing(posts, day, slot, digest=None):
    """Idempotency guard for a Buffer post scheduled for today's slot."""
    tag = release_marker(day, slot)
    legacy = marker(day, slot)
    expected = scheduled_due(day, slot)
    matching = [p for p in posts if tag in tags(p.get("text")) or
                legacy in tags(p.get("text")) or
                (digest and digest in tags(p.get("text")))]
    if not matching:
        # A legacy/unmarked post already occupying this exact TikTok slot is
        # never overwritten or duplicated; Buffer remains the source of truth.
        occupied = [p for p in posts if parse_time(p.get("dueAt")) == expected]
        if len(occupied) > 1:
            raise SystemExit("Multiple Buffer posts already occupy this slot: " + tag)
        if occupied:
            post = occupied[0]
            if post.get("status") not in ("scheduled", "sent", "sending"):
                raise SystemExit("Existing slot post requires review: " + tag + " status=" + str(post.get("status")))
            print("Slot already occupied by existing Buffer post; no duplicate:", tag,
                  post.get("status"), post.get("dueAt"), flush=True)
            return True
        return False
    if len(matching) != 1:
        raise SystemExit("Duplicate scheduled clip/slot detected. No new post: " + tag)
    post = matching[0]
    post_tags = tags(post.get("text"))
    if tag not in post_tags and legacy not in post_tags:
        raise SystemExit("This video hash is already used by another post. No duplicate: " + tag)
    status = post.get("status")
    if status not in ("scheduled", "sent", "sending"):
        raise SystemExit("Existing Buffer post requires review: " + tag + " status=" + str(status))
    due = parse_time(post.get("dueAt"))
    if tag in post_tags and due != expected:
        raise SystemExit("Existing scheduled post has a different time: " + tag)
    if status == "scheduled" and due != expected:
        raise SystemExit("Legacy scheduled post has a different time: " + tag)
    if status == "sent" and due and due > dt.datetime.now(UTC):
        raise SystemExit("Buffer marked a future post sent; no duplicate created: " + tag)
    print("Already queued/used:", tag if tag in post_tags else legacy, status, flush=True)
    return True


def enqueue(org, cid, posts):
    """Upload today's three random clips to Buffer and queue the existing 12/18/22 slots."""
    day = batch_day()
    files = sorted(Path("videos").glob("*.mp4"))
    if len(files) != 3 or any(f.is_symlink() for f in files):
        raise SystemExit("Expected exactly three verified MP4s from the daily random batch")
    for slot, file in enumerate(files, 1):
        caption_file = file.with_suffix(".txt")
        if not caption_file.is_file():
            raise SystemExit("Missing caption for " + file.name)
        caption = caption_file.read_text().strip()
        if not caption:
            raise SystemExit("Empty caption for " + file.name)
        digest = "#GClip" + hashlib.sha256(file.read_bytes()).hexdigest()[:16]
        if enqueue_existing(posts, day, slot, digest):
            continue
        due = scheduled_due(day, slot)
        if due <= dt.datetime.now(UTC):
            print("Missed slot; will not create a late post:", slot, due.isoformat(), flush=True)
            continue
        # Re-read immediately before mutation to protect against another workflow/manual post.
        posts = recent(org, cid)
        if enqueue_existing(posts, day, slot, digest):
            continue
        asset = upload(org, file)
        if due <= dt.datetime.now(UTC):
            raise SystemExit("Slot passed while uploading. Asset kept; no late post created.")
        text = f"{caption} {marker(day, slot)} {release_marker(day, slot)} {digest}"
        schedule(cid, text, asset, due.isoformat())
        # The mutation is deliberately never retried blindly. A later backup run
        # checks Buffer by marker/hash before attempting any missing slot.
        posts = recent(org, cid)
        if not enqueue_existing(posts, day, slot, digest):
            raise SystemExit("Scheduled post is not visible in Buffer yet; later retry will re-check.")
    print("Daily enqueue pass complete; existing scheduled slots preserved.", flush=True)


def release_marker(day, slot):
    # New actual-release namespace; legacy slots were all sent prematurely.
    return f"#GCV2{day:%y%m%d}R{slot}"


def release_window(now, slot):
    """Only publish at/after the assigned Colombo time, never from a stale run."""
    local = now.astimezone(COLOMBO)
    due = dt.datetime.combine(local.date(), dt.time((12,18,22)[slot-1]), COLOMBO)
    return due <= local < due + dt.timedelta(minutes=90)


def release_existing(posts, day, slot, digest=None):
    tag = release_marker(day, slot)
    legacy = marker(day, slot)
    matching = [p for p in posts if tag in tags(p.get("text")) or
                legacy in tags(p.get("text")) or
                (digest and digest in tags(p.get("text")))]
    if not matching:
        return False
    if len(matching) != 1:
        raise SystemExit("Duplicate clip/slot detected. No repost: " + tag)
    post_tags = tags(matching[0].get("text"))
    if tag not in post_tags and legacy not in post_tags:
        raise SystemExit("Clip was already used in another slot/date. No repost: " + tag)
    status = matching[0]["status"]
    if status not in ("sent", "sending", "scheduled"):
        raise SystemExit("Existing Buffer post requires review: " + tag + " status=" + status)
    print("Existing release:", tag if tag in post_tags else legacy, status,
          "(legacy marker; preserving duplicate protection)" if legacy in post_tags else "",
          flush=True)
    return True


def share_now(cid, text, asset):
    q = """mutation { createPost(input:{
       channelId:%s text:%s schedulingType:automatic mode:shareNow
       assets:[{video:{id:%s}}]
    }) { ... on PostActionSuccess { post { id status dueAt } } ... on MutationError { message } } }"""
    result = api(q % tuple(map(json.dumps, (cid,text,asset))))["createPost"]
    post = (result or {}).get("post") or {}
    if not post.get("id") or post.get("status") not in ("sent","sending","scheduled"):
        raise SystemExit("Buffer did not confirm immediate delivery; check before retry.")
    due = parse_time(post.get("dueAt"))
    if due and due > dt.datetime.now(UTC) + dt.timedelta(minutes=5):
        raise SystemExit("Buffer unexpectedly scheduled a future time; no blind retry.")
    print("Buffer accepted timed release:", post["status"], flush=True)


def release(mode, org, cid, posts):
    slot = int(os.environ["RELEASE_SLOT"])
    if slot not in (1,2,3):
        raise SystemExit("Invalid release slot")
    now = dt.datetime.now(COLOMBO)
    day = batch_day()
    # A queued runner crossing midnight cannot publish yesterday's clip.
    if day != now.date() or not release_window(now, slot):
        raise SystemExit("Outside assigned publishing window. No upload.")
    if release_existing(posts, day, slot):
        write_output("needed", "false")
        return
    if mode == "release-check":
        write_output("needed", "true")
        return
    files = sorted(Path("videos").glob("*.mp4"))
    if len(files) != 3 or any(f.is_symlink() for f in files):
        raise SystemExit("Expected three verified clips from the daily batch")
    file = files[slot-1]
    digest = "#GClip" + hashlib.sha256(file.read_bytes()).hexdigest()[:16]
    if release_existing(posts, day, slot, digest):
        return
    if not release_window(dt.datetime.now(COLOMBO), slot):
        raise SystemExit("Publishing window expired before upload")
    asset = upload(org,file)
    if not release_window(dt.datetime.now(COLOMBO), slot):
        raise SystemExit("Publishing window expired during asset upload. No post.")
    text = f"{file.with_suffix('.txt').read_text().strip()} {release_marker(day,slot)} {digest}"
    share_now(cid,text,asset)
    # Verify persisted record; no blind mutation retry on timeout.
    if not release_existing(recent(org,cid),day,slot,digest):
        raise SystemExit("Post not visible yet; next backup checks before retrying.")


def main():
    mode = os.getenv("DELIVERY", "audit")
    if mode not in ("audit", "enqueue", "release-check", "release"):
        raise SystemExit("Unsupported delivery mode; no posts created.")
    org, cid = channel()
    posts = recent(org, cid)
    audit(posts)
    if mode == "enqueue":
        enqueue(org,cid,posts)
    elif mode != "audit":
        release(mode,org,cid,posts)


if __name__ == "__main__":
    main()
