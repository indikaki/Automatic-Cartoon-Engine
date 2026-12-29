"""Opt-in editorial checks for short-form episodes, before expensive rendering."""
import unicodedata

def review(story):
    scenes=story["scenes"]
    issues=[]
    if not 5 <= len(scenes) <= 14:
        issues.append("Use 5–14 purposeful shots")
    total=sum(s["duration"] for s in scenes)
    if not 15 <= total <= 60:
        issues.append("Target 15–60 seconds")
    beats=[s.get("story_beat") for s in scenes]
    required=["hook","problem","attempt","twist","payoff"]
    pos=-1
    for beat in required:
        try: pos=beats.index(beat,pos+1)
        except ValueError: issues.append("Missing ordered story beat: "+beat)
    if scenes[0]["duration"]>3:
        issues.append("Open with a short visual hook")
    spoken={}
    for i,s in enumerate(scenes,1):
        names={a.get("speaker") for a in s.get("actors",[])}
        for line in s.get("dialogue",[]):
            name=line.get("speaker")
            if name not in names and name not in ("Narrator","කථකයා","හැමෝම"):
                issues.append(f"Shot {i}: speaker is not on screen")
            words=unicodedata.normalize("NFC",line["text"]).split()
            if len(words)>12:
                issues.append(f"Shot {i}: shorten dialogue")
            spoken.setdefault(name,set()).add(line.get("style","default"))
        if sum(len(l["text"].split()) for l in s.get("dialogue",[]))>max(1,(s["duration"]-s.get("lead",0))*2.5):
            issues.append(f"Shot {i}: dialogue may exceed shot time")
    for name,styles in spoken.items():
        if len(styles)>1: issues.append(f"Keep voice style consistent: {name}")
    return issues
