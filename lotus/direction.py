"""Choose framing and animate props from verified scene data."""
from staging import camera

def direction(scene,mode,cues):
    base=camera(scene,mode)
    if not scene.get("directed") or mode>=4:return base,"",""
    prop=scene.get("prop")
    beat=scene.get("beat")
    prop_id={"kite":1,"ball":2,"mango":3,"wings":4}.get(prop,0) if type(prop)==str else 0
    if type(beat)!=int or not 0<=beat<=7:prop_id=0
    crop=base
    if prop_id:
        x,y,z=[(415,390,1.1),(568,396,1.36),(711,387,1.18),(903,171,2.05),(887,438,1.37),(753,449,1.54),(727,455,1.42),(640,360,1.06)][beat]
        lead=[0,0,0,1.53,2.25,0,0,0][beat]
        if beat==5 and prop_id==1:y,z=360,1.07
        crop=f"cairo_save(c); shotZoom({x},{y},{z}+.047*u,eased((t-{lead})/.45));"
    elif cues and not scene.get("rescue"):
        for name,start,end in cues:
            a=next((actor for actor in scene.get("actors",[]) if actor.get("speaker")==name),None)
            if not a or end-start<1.4 or a.get("dx") or a.get("dy") or a["type"]=="parrot":continue
            x=float(a["x"]);y=float(a["y"])-153*float(a.get("scale",1))
            crop+=f"shotZoom({x},{y},1.35,eased((t-{float(start)})/.38)*(1-eased((t-{float(end)-.39})/.38)));"
    if not prop_id:return crop,"",""
    return crop,f"trackObject({prop_id},{beat},t,u);",f"drawObject({prop_id},{beat},t,u);"
