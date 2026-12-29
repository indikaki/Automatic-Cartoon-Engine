"""Choose framing and animate props from verified scene data."""
from staging import camera

def direction(scene,mode,cues):
    base=camera(scene,mode)
    if (scene.get("artwork") or mode in (5,7)) and scene.get("directed"):
        x,y,z={"wide":(640,360,1),"pair":(640,470,1.31),"detail":(640,562,4.55),
               "left":(415,457,1.89),"right":(852,421,1.68)}[scene.get("shot","wide")]
        return f"cairo_save(c);shotZoom({x},{y},{z}+.04*eased(u),1);","",""
    if not scene.get("directed") or mode>=4:return base,"",""
    prop=scene.get("prop")
    beat=scene.get("beat")
    prop_id={"kite":1,"ball":2,"mango":3,"wings":4}.get(prop,0) if type(prop)==str else 0
    if type(beat)!=int or not 0<=beat<=7:prop_id=0
    crop=base
    if prop=="firefly" and type(beat)==int and 0<=beat<=8:
        cx,cy,z=[(640,360,1),(487,417,1.48),(672,377,1.39),(609,459,1.82),
                 (954,172,2.38),(628,377,1.11),(637,360,1.015),(633,360,1.04),(628,360,1.04)][beat]
        zoom=f"cairo_save(c);moonlit=true;shotZoom({cx},{cy},{z}+.044*eased(u),1);"
        return zoom,f"moonStage({beat},t,u);",f"moonLights({beat},t,u);"
    if prop_id==1:
        # Keep both endpoints in view through the release and catch.
        x,y,z=[(402,388,1.06),(521,398,1.22),(632,360,1.035),
               (877,173,2.03),(771,360,1.03),(769,361,1.04),
               (772,383,1.10),(764,380,1.09)][beat]
        framing=f"cairo_save(c);shotZoom({x},{y},{z}+.026*eased(u),1);"
        track=f"kite.sample({beat},t,clockTime);ox=kite.x;oy=kite.y;branch(930,183.17,clockTime);"
        if beat==5:track+="kite.fly(clockTime);"
        return framing,track,f"kite.draw({beat},t,clockTime);"
    if prop_id:
        x,y,z=[(415,390,1.1),(568,396,1.36),(711,387,1.18),(903,171,2.05),(887,438,1.37),(753,449,1.54),(727,455,1.42),(640,360,1.06)][beat]
        if beat==3 and prop_id in (2,3):x,y,z=793,353,1.20
        crop=f"cairo_save(c); shotZoom({x},{y},{z}+.036*eased(u),1);"
    elif cues and not scene.get("rescue"):
        for name,start,end in cues:
            a=next((actor for actor in scene.get("actors",[]) if actor.get("speaker")==name),None)
            if not a or end-start<1.4 or a.get("dx") or a.get("dy") or a["type"]=="parrot":continue
            x=float(a["x"]);y=float(a["y"])-153*float(a.get("scale",1))
            crop+=f"shotZoom({x},{y},1.35,eased((t-{float(start)})/.38)*(1-eased((t-{float(end)-.39})/.38)));"
    if not prop_id:return crop,"",""
    return crop,f"trackObject({prop_id},{beat},t,u);",f"drawObject({prop_id},{beat},t,u);"
