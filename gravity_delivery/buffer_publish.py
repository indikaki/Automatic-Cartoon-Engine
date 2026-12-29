"""Buffer transport for the Gravity Clash scheduled workflow. No third-party packages."""
import base64
import datetime as dt
import hashlib
import json
import os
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
    })
    if data.get("type") != "video" or data.get("status") != "ready" or not data.get("id"):
        raise SystemExit("Buffer did not confirm a ready video")
    print("Validated MP4 upload to Buffer", flush=True)
    return data["id"]


def recent(org, cid):
    query = """{ posts(first:50,input:{organizationId:%s,filter:{
        channelIds:[%s],status:[sent,scheduled]}}) { edges { node { text } } } }"""
    edges = api(query % (json.dumps(org), json.dumps(cid)))["posts"]["edges"]
    return [e["node"]["text"] or "" for e in edges]


def schedule(cid, text, asset, due):
    q = """mutation { createPost(input:{
       channelId:%s text:%s schedulingType:automatic mode:customScheduled dueAt:%s
       assets:[{video:{id:%s}}]
    }) { ... on PostActionSuccess { post { id dueAt } } ... on MutationError { message } } }"""
    result = api(q % tuple(map(json.dumps, (cid, text, due, asset))))["createPost"]
    if not (result or {}).get("post", {}).get("id"):
        raise SystemExit("Buffer declined scheduling. Check publishing permissions or queue limits.")
    print("Scheduled @gravityclash", result["post"]["dueAt"])


def main():
    org, cid = channel()
    files = sorted(Path("videos").glob("*.mp4"))
    if len(files) != 3 or any(f.is_symlink() for f in files):
        raise SystemExit("Expected three verified videos")
    if os.getenv("DELIVERY") != "schedule":
        upload(org, files[0])
        recent(org, cid)
        print("PASS upload and queue access. No posts created.")
        return
    day = dt.datetime.fromisoformat(os.environ["BATCH_TIME"].replace("Z", "+00:00")).astimezone(COLOMBO).date()
    known = recent(org, cid)
    for slot, (file, hour) in enumerate(zip(files, (12, 18, 22)), 1):
        due = dt.datetime.combine(day + dt.timedelta(days=1), dt.time(hour), COLOMBO)
        marker = f"#GC{day:%y%m%d}R{slot}"
        digest = hashlib.sha256(file.read_bytes()).hexdigest()[:16]
        tag = "#GClip" + digest
        if any(marker in text or tag in text for text in known):
            print("Skipping duplicate", marker)
            continue
        if due <= dt.datetime.now(UTC) + dt.timedelta(minutes=5):
            raise SystemExit("Stale batch. Not posting expired slots.")
        caption = file.with_suffix(".txt").read_text().strip()
        text = f"{caption} {marker} {tag}"
        asset = upload(org, file)
        schedule(cid, text, asset, due.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"))
        known.append(text)


if __name__ == "__main__":
    main()
