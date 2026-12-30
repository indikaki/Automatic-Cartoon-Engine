"""Procedural, non-AI racing videos for Gravity Clash.

Both cars and environments are drawn/rendered from deterministic geometry so
new seeds produce fresh races without relying on stock footage or AI images.
"""
from pathlib import Path
import math, os, random, subprocess, sys, wave
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

W, H, FPS = 1080, 1920, 60
DURATION, INTRO, COUNTDOWN, RACE = 36.0, 2.0, 3.0, 25.0
CAR_MODES = ("supercar_gp", "coastal_gt")
CAR_COLORS = [
    (238, 47, 65), (38, 143, 255), (255, 190, 36),
    (39, 218, 155), (166, 90, 244), (242, 242, 248)
]
COUNTRIES = ["ITALY", "JAPAN", "GERMANY", "BRAZIL", "FRANCE", "SRI LANKA"]

def validate(mode):
    if mode not in RACE_MODES:
        raise ValueError("Unknown Gravity Clash race mode: " + str(mode))
    assert len(set(RACE_MODES)) == len(RACE_MODES)
    return True

def font(size, bold=True):
    candidates = [
        "gravity_premium/BarlowCondensed_700Bold_Italic.ttf",
        "/usr/share/fonts/truetype/artifacts/barlow-condensed/BarlowCondensed_700Bold_Italic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    ]
    for path in candidates:
        if os.path.isfile(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def label(draw, xy, text, size, fill="white", anchor="mm", stroke=2):
    draw.text(xy, text, font=font(size), fill=fill, anchor=anchor,
              stroke_width=stroke, stroke_fill="#08111d")

@lru_cache(maxsize=6)
def car_sprite(index):
    color = CAR_COLORS[index]
    im = Image.new("RGBA", (240, 390), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Ground shadow and wide racing tyres.
    d.ellipse((24, 34, 218, 372), fill=(0, 0, 0, 135))
    for x in (27, 177):
        for y in (86, 260):
            d.rounded_rectangle((x, y, x+38, y+91), 12, (8, 12, 18, 255))
            d.line((x+7, y+12, x+7, y+78), fill=(86, 96, 109, 255), width=4)
            d.line((x+29, y+12, x+29, y+78), fill=(86, 96, 109, 255), width=4)
    # Sculpted body with a vertical paint gradient.
    mask = Image.new("L", im.size, 0)
    md = ImageDraw.Draw(mask)
    body = [(105, 20), (148, 37), (174, 91), (188, 164), (179, 285),
            (158, 347), (82, 347), (61, 285), (52, 164), (66, 91), (91, 37)]
    md.polygon(body, fill=255)
    yy = np.arange(390, dtype=np.float32)[:, None]
    xx = np.arange(240, dtype=np.float32)[None, :]
    light = np.clip(0.69 + 0.28*(1-yy/390) + 0.17*np.exp(-((xx-82)/34)**2), 0.35, 1.2)
    arr = np.zeros((390,240,4), dtype=np.uint8)
    for c in range(3):
        arr[:,:,c] = np.clip(color[c]*light + (18 if c < 2 else 24), 0, 255)
    arr[:,:,3] = np.asarray(mask)
    body_layer = Image.fromarray(arr, "RGBA")
    im.alpha_composite(body_layer)
    d = ImageDraw.Draw(im)
    # Aerodynamic nose, cockpit glass, roof and rear deck.
    d.polygon([(92,47),(148,47),(166,112),(74,112)], fill=(24,39,54,255), outline=(195,222,239,255))
    d.polygon([(79,126),(161,126),(168,207),(72,207)], fill=(13,28,43,255), outline=(130,178,208,255))
    d.line((120,128,120,203), fill=(100,139,165,255), width=4)
    d.polygon([(74,222),(166,222),(158,284),(82,284)], fill=tuple(min(255,c+35) for c in color)+(255,))
    d.line((83,239,157,239), fill=(238,244,250,210), width=4)
    # Rear wing, tail lamps, diffuser, exhausts and highlights.
    d.rounded_rectangle((43,326,197,345), 7, (25,31,39,255))
    d.rectangle((36,338,204,350), fill=(170,185,198,255))
    d.rounded_rectangle((66,294,174,315), 6, (22,27,34,255))
    d.rounded_rectangle((66,300,105,311), 4, (255,40,48,255))
    d.rounded_rectangle((135,300,174,311), 4, (255,40,48,255))
    d.ellipse((91,350,108,367), fill=(95,104,113,255))
    d.ellipse((132,350,149,367), fill=(95,104,113,255))
    d.line((78,84,91,49), fill=(255,255,255,170), width=5)
    d.line((162,84,149,49), fill=(255,255,255,110), width=3)
    d.line((77,265,92,283), fill=(255,255,255,110), width=3)
    return im


RACE_MODES = ("supercar_gp", "coastal_gt", "bike_gp", "lorry_rumble",
              "bus_battle", "van_sprint", "animal_stampede", "rocket_rally")
MODE_TITLES = {
    "supercar_gp":"SUPERCAR GRAND PRIX", "coastal_gt":"COASTAL GT",
    "bike_gp":"SUPERBIKE GRAND PRIX", "lorry_rumble":"GIANT LORRY RUMBLE",
    "bus_battle":"DOUBLE DECKER BUS RACE", "van_sprint":"VAN CITY SPRINT",
    "animal_stampede":"WILD ANIMAL DASH", "rocket_rally":"ROCKET RALLY"
}
MODE_SUBTITLES = {
    "supercar_gp":"CITY CIRCUIT", "coastal_gt":"OCEAN DRIVE",
    "bike_gp":"MOUNTAIN SPEEDWAY", "lorry_rumble":"HEAVY HAUL HIGHWAY",
    "bus_battle":"DOWNTOWN EXPRESSWAY", "van_sprint":"URBAN DELIVERY CIRCUIT",
    "animal_stampede":"SAVANNAH DIRT TRACK", "rocket_rally":"ORBITAL NEON CIRCUIT"
}
MODE_RACER_LABELS = {
    "bike_gp":"RIDER", "lorry_rumble":"HAULER", "bus_battle":"EXPRESS",
    "van_sprint":"VAN", "rocket_rally":"ROCKET"
}
ANIMAL_SPECIES = ("CHEETAH", "HORSE", "TIGER", "ELEPHANT", "PANDA", "DEER")

def participant_names(mode, seed):
    if mode in ("supercar_gp", "coastal_gt"):
        return COUNTRIES[:]
    if mode == "animal_stampede":
        return random.Random(seed).sample(ANIMAL_SPECIES, len(ANIMAL_SPECIES))
    prefix = MODE_RACER_LABELS.get(mode, "RACER")
    return [f"{prefix} {i+1:02d}" for i in range(6)]

def validate_race_mode(mode):
    if mode not in RACE_MODES:
        raise ValueError("Unknown Gravity Clash race mode: " + str(mode))
    return True

def vehicle_sprite(mode, index):
    if mode in ("supercar_gp", "coastal_gt"):
        return car_sprite(index)
    color = CAR_COLORS[index]
    im = Image.new("RGBA", (240, 390), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((22, 30, 218, 375), fill=(0, 0, 0, 125))
    if mode == "bike_gp":
        # Two racing tyres, slim fairing, handlebars and visible rider helmet.
        d.rounded_rectangle((91, 28, 149, 125), 27, (7, 12, 19, 255))
        d.rounded_rectangle((91, 258, 149, 366), 25, (7, 12, 19, 255))
        d.line((120, 75, 120, 318), fill=(135, 148, 161, 255), width=13)
        d.line((64, 116, 176, 116), fill=(12, 18, 27, 255), width=13)
        d.polygon([(120, 72),(157,128),(151,247),(120,298),(89,247),(83,128)],
                  fill=color+(255,), outline=(235,244,250,255))
        d.ellipse((89, 132, 151, 195), fill=(18,31,47,255), outline=(180,215,233,255), width=4)
        d.ellipse((99, 142, 141, 184), fill=(240,244,248,255))
        d.polygon([(91,204),(149,204),(164,268),(76,268)], fill=(22,30,43,255))
        d.ellipse((98, 42, 142, 87), fill=(245,248,252,255), outline=color+(255,), width=7)
        d.line((105, 65, 135, 65), fill=(18,31,47,255), width=7)
        d.line((96, 286, 144, 286), fill=(255,255,255,210), width=5)
    elif mode == "lorry_rumble":
        # Long articulated trailer, visible cargo panels, tractor cab and six wheels.
        for x in (22, 180):
            for y in (82, 174, 282):
                d.rounded_rectangle((x,y,x+38,y+75),12,(8,12,18,255))
                d.line((x+8,y+10,x+8,y+64),fill=(104,116,127,255),width=4)
        d.rounded_rectangle((48, 22, 192, 270), 18, (190,199,205,255), outline=(238,244,248,255), width=5)
        d.rectangle((60, 42, 180, 246), fill=color+(255,))
        for y in (72, 126, 180, 234):
            d.line((67,y,173,y), fill=(255,255,255,105), width=5)
        d.rounded_rectangle((55, 270, 185, 367), 20, color+(255,), outline=(238,244,248,255), width=5)
        d.polygon([(70,282),(170,282),(160,333),(80,333)], fill=(20,39,57,255), outline=(180,216,235,255))
        d.rectangle((82, 342, 158, 357), fill=(40,49,58,255))
        d.rounded_rectangle((76, 350, 108, 365), 5, (255,47,47,255))
        d.rounded_rectangle((132, 350, 164, 365), 5, (255,47,47,255))
    elif mode == "bus_battle":
        # Tall double-decker body with two rows of passenger windows.
        for x in (20, 184):
            for y in (82, 265):
                d.rounded_rectangle((x,y,x+36,y+72),12,(8,12,18,255))
        d.rounded_rectangle((43, 20, 197, 370), 28, color+(255,), outline=(238,244,248,255), width=6)
        for y in (72, 145, 218):
            for x in (58, 104, 150):
                d.rounded_rectangle((x,y,x+34,y+48), 7, (15,39,57,255), outline=(191,225,242,255), width=3)
        d.rounded_rectangle((65, 28, 175, 61), 8, (14,31,47,255))
        d.rectangle((56, 332, 184, 348), fill=(34,44,54,255))
        d.rounded_rectangle((61, 351, 104, 363), 5, (255,49,49,255))
        d.rounded_rectangle((136, 351, 179, 363), 5, (255,49,49,255))
    elif mode == "van_sprint":
        # Compact delivery van with roof panel, windshield and rear cargo doors.
        for x in (24, 178):
            for y in (93, 275):
                d.rounded_rectangle((x,y,x+38,y+78),12,(8,12,18,255))
        d.rounded_rectangle((48, 30, 192, 360), 28, color+(255,), outline=(238,244,248,255), width=5)
        d.polygon([(66,48),(174,48),(165,125),(75,125)], fill=(16,37,55,255), outline=(193,224,239,255))
        d.rounded_rectangle((68, 142, 172, 286), 12, tuple(max(0,c-30) for c in color)+(255,))
        d.line((120,150,120,278), fill=(240,245,249,190), width=4)
        d.rectangle((73, 302, 167, 325), fill=(35,44,54,255))
        d.rounded_rectangle((65, 337, 108, 353), 5, (255,48,48,255))
        d.rounded_rectangle((132, 337, 175, 353), 5, (255,48,48,255))
        d.line((83, 90, 157, 90), fill=(255,255,255,150), width=4)
    elif mode == "animal_stampede":
        species = ANIMAL_SPECIES[index]
        fur = {
            "CHEETAH":(204,151,78), "HORSE":(130,78,48), "TIGER":(224,119,42),
            "ELEPHANT":(128,143,151), "PANDA":(236,235,222), "DEER":(173,119,68)
        }[species]
        # Four moving legs, torso, head, ears and a species-specific silhouette.
        leg=(48,54,58,255)
        for x in (60,150):
            for y in (112,238):
                d.rounded_rectangle((x,y,x+29,y+112),12,leg)
                d.ellipse((x-3,y+94,x+33,y+124),fill=(32,35,39,255))
        d.ellipse((48,95,192,295),fill=fur+(255,),outline=(247,228,191,255),width=4)
        d.ellipse((76,34,164,154),fill=fur+(255,),outline=(247,228,191,255),width=4)
        if species in ("ELEPHANT","PANDA"):
            d.ellipse((35,52,93,145),fill=fur+(255,))
            d.ellipse((147,52,205,145),fill=fur+(255,))
        else:
            d.polygon([(82,70),(68,18),(105,48)],fill=fur+(255,))
            d.polygon([(135,48),(174,18),(158,80)],fill=fur+(255,))
        if species == "ELEPHANT":
            d.rounded_rectangle((102,104,138,205),16,(119,133,142,255))
            d.arc((95,164,145,230),0,180,fill=(75,88,96,255),width=10)
        elif species == "HORSE":
            d.polygon([(84,50),(94,20),(145,32),(162,77)],fill=(48,31,26,255))
            d.line((90,95,150,95),fill=(240,205,153,255),width=7)
        elif species == "TIGER":
            for x,y in ((74,135),(160,154),(88,220),(145,240),(110,180)):
                d.line((x,y,x+23,y+19),fill=(32,30,26,255),width=9)
        elif species == "CHEETAH":
            for x,y in ((78,142),(154,155),(94,225),(145,245),(115,188),(130,115)):
                d.ellipse((x,y,x+9,y+9),fill=(42,35,27,255))
        elif species == "PANDA":
            d.ellipse((82,64,110,94),fill=(20,24,29,255))
            d.ellipse((130,64,158,94),fill=(20,24,29,255))
            d.ellipse((91,89,112,112),fill=(20,24,29,255))
            d.ellipse((128,89,149,112),fill=(20,24,29,255))
        else:
            d.line((80,265,50,320,30,302),fill=(96,65,40,255),width=13)
            d.polygon([(86,39),(68,3),(104,26)],fill=(127,83,49,255))
            d.polygon([(145,35),(174,4),(160,54)],fill=(127,83,49,255))
        d.ellipse((100,108,110,118),fill=(10,15,20,255))
        d.ellipse((132,108,142,118),fill=(10,15,20,255))
        d.ellipse((113,128,129,140),fill=(25,25,25,255))
    elif mode == "rocket_rally":
        # Metallic rocket fuselage, nose cone, porthole, stabilisers and exhaust.
        d.polygon([(120,8),(178,114),(166,286),(120,348),(74,286),(62,114)],
                  fill=color+(255,), outline=(234,244,255,255))
        d.polygon([(120,8),(148,105),(120,128),(92,105)],fill=(235,242,249,255))
        d.polygon([(65,218),(15,330),(82,300)],fill=(255,80,45,255))
        d.polygon([(175,218),(225,330),(158,300)],fill=(255,80,45,255))
        d.ellipse((88,130,152,194),fill=(12,36,60,255),outline=(201,233,250,255),width=7)
        d.ellipse((102,144,138,180),fill=(91,194,231,255))
        d.rectangle((98,238,142,290),fill=(43,58,74,255))
        d.polygon([(90,320),(120,388),(150,320)],fill=(255,166,42,255))
        d.polygon([(103,330),(120,390),(137,330)],fill=(255,239,153,255))
        d.line((91,103,110,53),fill=(255,255,255,180),width=6)
    else:
        raise ValueError("Unknown racer type: "+mode)
    return im

def background(mode, seed):
    rng = random.Random(seed)
    y = np.linspace(0,1,H,dtype=np.float32)[:,None]
    x = np.linspace(0,1,W,dtype=np.float32)[None,:]
    a = np.zeros((H,W,3),dtype=np.uint8)
    if mode == "coastal_gt":
        top = np.array([16,82,132]); bottom = np.array([105,174,189])
    elif mode == "rocket_rally":
        top = np.array([5,8,34]); bottom = np.array([34,24,82])
    elif mode == "animal_stampede":
        top = np.array([81,154,198]); bottom = np.array([204,160,91])
    elif mode == "bike_gp":
        top = np.array([39,90,119]); bottom = np.array([117,151,117])
    else:
        top = np.array([14,35,62]); bottom = np.array([174,126,84])
    for c in range(3):
        a[:,:,c] = (top[c]*(1-y)+bottom[c]*y).astype(np.uint8)
    im = Image.fromarray(a, "RGB")
    d = ImageDraw.Draw(im)
    horizon = 410
    if mode == "coastal_gt":
        d.rectangle((0,horizon,1080,850), fill=(26,139,184))
        for j in range(18):
            yy = horizon+20+j*22
            d.line((0,yy,1080,yy), fill=(95,205,220), width=2)
        d.polygon([(0,360),(180,320),(300,370),(420,395),(0,660)], fill=(48,104,75))
        d.polygon([(0,470),(150,405),(280,450),(410,500),(0,770)], fill=(31,79,62))
        d.polygon([(790,380),(1080,325),(1080,760),(850,650)], fill=(49,111,76))
        d.polygon([(900,385),(1080,350),(1080,555)], fill=(82,140,84))
        for side in (-1,1):
            for j in range(8):
                px = 35+j*65 if side < 0 else 770+j*48
                py = 355+rng.randrange(-20,90)
                d.line((px,py,px,py-85), fill=(49,66,43), width=8)
                d.ellipse((px-35,py-105,px+35,py-55), fill=(27,107,70))
    elif mode == "animal_stampede":
        d.rectangle((0,horizon,1080,900), fill=(191,151,83))
        d.polygon([(0,420),(210,340),(410,430),(600,350),(850,430),(1080,360),(1080,850),(0,850)],fill=(93,125,76))
        d.polygon([(0,510),(220,440),(440,510),(690,430),(900,520),(1080,460),(1080,920),(0,920)],fill=(111,143,78))
        for side in (-1,1):
            for j in range(9):
                px=50+j*65 if side<0 else 740+j*40
                py=440+rng.randrange(-20,100)
                d.rectangle((px-5,py-105,px+5,py),fill=(72,54,32))
                d.ellipse((px-38,py-145,px+38,py-65),fill=(43,105,59))
    elif mode == "rocket_rally":
        d.rectangle((0,horizon,1080,850),fill=(13,17,51))
        for j in range(95):
            px=rng.randrange(1080);py=rng.randrange(80,850);rr=rng.choice((1,2,3))
            d.ellipse((px-rr,py-rr,px+rr,py+rr),fill=rng.choice(((180,211,255),(255,235,180),(132,159,232))))
        d.ellipse((780,250,1080,550),fill=(74,57,133),outline=(164,135,255),width=8)
        d.ellipse((825,290,1050,515),fill=(45,38,98))
        d.ellipse((20,280,220,480),fill=(26,88,123),outline=(112,210,247),width=7)
    elif mode == "bike_gp":
        d.rectangle((0,horizon,1080,850),fill=(64,105,105))
        d.polygon([(0,460),(190,290),(380,470),(570,270),(790,455),(980,290),(1080,400),(1080,850),(0,850)],fill=(49,91,78))
        d.polygon([(0,500),(210,360),(410,540),(610,350),(830,540),(1080,390),(1080,900),(0,900)],fill=(75,118,83))
    else:
        d.rectangle((0,horizon,1080,800), fill=(53,76,92))
        for side in (-1,1):
            for j in range(13):
                px = 5+j*62 if side < 0 else 770+j*28
                bh = rng.randrange(90,270)
                d.rectangle((px,horizon-bh,px+48,horizon), fill=rng.choice([(29,48,66),(36,55,71),(43,61,77)]))
                for wy in range(horizon-bh+18,horizon-8,25):
                    for wx in range(px+8,px+42,16):
                        d.rectangle((wx,wy,wx+5,wy+8), fill=(227,178,95))
        d.rectangle((760,340,1080,470), fill=(40,49,61))
        d.rectangle((770,360,1080,380), fill=(209,44,50))
        label(d,(920,404),"GRAND PRIX",26,"white")
    # Distant grandstands / coastal resort silhouettes.
    if mode == "coastal_gt":
        d.rectangle((710,330,900,410), fill=(232,220,188))
        d.rectangle((735,300,875,350), fill=(190,78,49))
        label(d,(805,375),"COASTAL GT",20,"#ffffff")
    elif mode not in ("animal_stampede","rocket_rally"):
        d.polygon([(0,410),(1080,410),(1080,460),(0,460)], fill=(31,43,55))
        for x0 in range(0,1080,30):
            d.line((x0,415,x0+18,455), fill=(115,132,142), width=2)
    return im

def road_geometry(y, progress, mode):
    depth = max(0.0, min(1.0, (y-390)/1530))
    bend = math.sin(progress*6.0 + depth*1.8) * (35 + 95*depth)
    if mode == "coastal_gt":
        bend += math.sin(progress*3.2 + depth*2.4)*60*depth
    center = 540 + bend
    half = 145 + 355*depth
    return center, half

def draw_road(im, progress, mode):
    d = ImageDraw.Draw(im)
    ys = list(range(390,1921,36))
    left=[]; right=[]
    for y in ys:
        c,h=road_geometry(y,progress,mode)
        left.append((int(c-h),y)); right.append((int(c+h),y))
    road_color = (67,62,48) if mode == "animal_stampede" else ((23,25,55) if mode == "rocket_rally" else (39,44,51))
    d.polygon(left+right[::-1], fill=road_color)
    # Asphalt texture and edge rumble strips.
    for j in range(75):
        y=420+j*20
        if y>=1910: break
        c,h=road_geometry(y,progress,mode)
        rngx=(j*97+int(progress*1000))%max(1,int(h*1.6))
        xx=int(c-h+rngx)
        d.line((xx,y,xx+9,y+4), fill=(72,78,84), width=2)
    for side in (-1,1):
        pts=[]
        for y in ys:
            c,h=road_geometry(y,progress,mode)
            pts.append((int(c+side*h),y))
        d.line(pts, fill=(238,239,229), width=8)
        d.line([(x-side*12,y) for x,y in pts], fill=(207,42,47), width=8)
        # Guard rail posts and reflective panels.
        for j,y in enumerate(range(490,1900,92)):
            c,h=road_geometry(y,progress,mode); x=int(c+side*(h+18))
            d.line((x,y-18,x,y+24), fill=(170,181,185), width=5)
            d.ellipse((x-5,y-20,x+5,y-10), fill=(255,222,126))
    # Lane markers move toward the camera to create speed.
    offset=(progress*2350)%250
    for lane in (-1,0,1):
        for j in range(12):
            y=430+j*150+offset
            if y>1910: y-=1500
            if y<400 or y>1910: continue
            c,h=road_geometry(y,progress,mode)
            x=c+lane*h*.31
            d.line((x,y,x,y+max(10,int(18+(y-400)*.045))), fill=(204,207,202), width=max(2,int(3+(y-400)*.006)))
    # Finish gantry, visible during the final approach.
    if progress > .82:
        y=720
        c,h=road_geometry(y,progress,mode)
        if progress > .94:
            d.rectangle((c-h,y-12,c+h,y+12), fill=(235,237,235))
            for i in range(28):
                x=c-h+i*(2*h/28)
                d.rectangle((x,y-12,x+2*h/28,y+12), fill=(8,14,22) if i%2==0 else (245,245,240))
            label(d,(c,y-45),"FINISH",38,"#fff0a3")

def overlay_hud(im, mode, elapsed, progress, standings, seed, names):
    d=ImageDraw.Draw(im,"RGBA")
    accent=(255,204,75,255) if mode in ("supercar_gp","lorry_rumble","bus_battle") else ((99,235,255,255) if mode != "animal_stampede" else (180,245,126,255))
    d.rounded_rectangle((48,56,1032,240),34,fill=(5,13,27,224),outline=accent,width=3)
    title=MODE_TITLES[mode]
    label(d,(540,113),"GRAVITY CLASH  /  "+title,53,accent)
    label(d,(540,190),"RACE 01     •     6 RACERS     •     "+MODE_SUBTITLES[mode],27,"#e6f3ff")
    # Position, lap and speed HUD.
    d.rounded_rectangle((65,267,1015,340),22,fill=(5,13,27,205),outline=(100,139,165,180),width=2)
    label(d,(185,304),"LAP  1 / 1",32,"white")
    label(d,(540,304),f"{max(0,int(210+65*math.sin(elapsed*2.4)))} KM/H",34,accent)
    label(d,(880,304),f"{max(0,elapsed):05.1f} s",32,"white")
    # Bottom standings panel.
    d.rounded_rectangle((70,1518,1010,1845),28,fill=(4,12,26,222),outline=accent,width=2)
    label(d,(540,1558),"LIVE RACE CLASSIFICATION",34,accent)
    for rank,(i,p) in enumerate(standings[:6],1):
        y=1610+(rank-1)*36
        color=CAR_COLORS[i]
        d.ellipse((116,y-11,138,y+11),fill=color+(255,))
        label(d,(180,y),f"{rank:02d}",25,"#ffffff")
        label(d,(300,y),names[i],25,"#f4f7fa","lm")
        barw=int(400*max(0,min(1,p)))
        d.rounded_rectangle((475,y-8,875,y+8),7,fill=(37,52,69,255))
        if barw: d.rounded_rectangle((475,y-8,475+barw,y+8),7,fill=color+(255,))
    label(d,(540,1880),"NEW RACE  •  NEW WINNER  •  EVERY RUN",22,"#c8d6e5")

def audio_track(path, seed):
    rng=np.random.default_rng(seed)
    sr=48000
    n=int(sr*DURATION)
    t=np.arange(n,dtype=np.float32)/sr
    rpm=72+20*np.sin(2*np.pi*(.12*t+.018*np.sin(.31*t)))+13*np.sin(2*np.pi*.47*t)
    phase=2*np.pi*np.cumsum(42+rpm*2.1)/sr
    engine=(.10*np.sin(phase)+.055*np.sin(phase*2.01)+.025*np.sin(phase*3.02))
    grit=rng.normal(0,.012,n).astype(np.float32)
    audio=engine+grit
    # Countdown beeps and a finish-line stinger.
    for sec,freq in ((2.0,660),(3.0,660),(4.0,880),(5.0,1100),(32.0,1320),(32.22,1660),(32.44,1980)):
        start=int(sec*sr); length=int(.22*sr)
        if start+length<n:
            z=np.arange(length,dtype=np.float32)/sr
            audio[start:start+length]+=.23*np.sin(2*np.pi*freq*z)*np.exp(-z*10)
    audio=np.tanh(audio*2.1)*.72
    stereo=np.empty((n,2),dtype=np.int16)
    stereo[:,0]=(audio*30000).astype(np.int16)
    stereo[:,1]=(np.roll(audio,230)*30000).astype(np.int16)
    with wave.open(str(path),"wb") as f:
        f.setnchannels(2);f.setsampwidth(2);f.setframerate(sr);f.writeframes(stereo.tobytes())

def render(mode, seed):
    validate(mode)
    rng=random.Random(seed)
    out=Path(f"{mode}-{seed}.mp4")
    wav=Path(f"{mode}-{seed}.wav")
    caption=Path(f"{mode}-{seed}.txt")
    bg=background(mode,seed)
    sprites=[vehicle_sprite(mode,i) for i in range(6)]
    names=participant_names(mode,seed)
    speed=[rng.uniform(.965,1.045) for _ in range(6)]
    lane0=[-0.77,-0.46,-0.15,.15,.46,.77]
    lane_phase=[rng.random()*math.tau for _ in range(6)]
    audio_track(wav,seed)
    command=["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24",
             "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(wav),
             "-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",
             "-c:a","aac","-b:a","160k","-movflags","+faststart",str(out)]
    proc=subprocess.Popen(command,stdin=subprocess.PIPE)
    try:
        for frame_no in range(round(DURATION*FPS)):
            t=frame_no/FPS
            race_t=max(0,min(RACE,t-INTRO-COUNTDOWN))
            camera=race_t/RACE
            progress=[min(1.04,camera*s) for s in speed]
            lead=max(progress)
            im=bg.copy()
            draw_road(im,camera,mode)
            # Draw traffic furthest away first; the nearest cars stay prominent.
            cars=[]
            for i,p in enumerate(progress):
                y=int(1130-(p-camera)*1800)
                y=max(510,min(1510,y))
                c,h=road_geometry(y,camera,mode)
                lane=lane0[i]+.09*math.sin(t*.72+lane_phase[i])
                x=int(c+lane*h*.56)
                scale=max(.63,min(1.12,.64+(y-500)/1550*.50))
                cars.append((y,i,x,scale))
            for y,i,x,scale in sorted(cars,reverse=True):
                sprite=sprites[i]
                size=(int(sprite.width*scale),int(sprite.height*scale))
                car=sprite.resize(size,Image.Resampling.LANCZOS)
                angle=math.sin(camera*6+(y-500)/800)*2.4
                car=car.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
                im.paste(car,(x-car.width//2,y-car.height//2),car)
                # Bright reflections and speed streaks.
                if t>5 and i==max(range(6),key=lambda j:progress[j]):
                    dd=ImageDraw.Draw(im)
                    dd.line((x-95,y+100,x-115,y+210),fill=(255,255,255,85),width=4)
                    dd.line((x+95,y+100,x+115,y+210),fill=(255,255,255,65),width=4)
            standings=sorted(enumerate(progress),key=lambda z:z[1],reverse=True)
            overlay_hud(im,mode,race_t,camera,standings,seed,names)
            d=ImageDraw.Draw(im,"RGBA")
            if t<INTRO:
                d.rectangle((0,0,W,H),fill=(3,10,22,85))
                label(d,(540,660),"GRAVITY CLASH",90,"#ffffff")
                label(d,(540,790),MODE_TITLES[mode],100,
                      "#ffce55" if mode in ("supercar_gp","lorry_rumble","bus_battle") else "#65efff")
                label(d,(540,920),"PROCEDURAL RACING  •  SIX UNIQUE RACERS",38,"#e8f5ff")
                label(d,(540,1250),"ENGINE START",48,"#ffffff")
            elif t<INTRO+COUNTDOWN:
                count=3-int(t-INTRO)
                d.rounded_rectangle((380,610,700,1050),70,fill=(4,12,26,218),outline=(255,211,85,255),width=7)
                label(d,(540,800),str(max(1,count)),220,"#ffdb65")
                label(d,(540,950),"GET READY",48,"white")
            elif t>=INTRO+COUNTDOWN+RACE:
                d.rectangle((0,360,W,1460),fill=(4,12,24,175))
                winner=standings[0][0]
                label(d,(540,565),"CHECKERED FLAG",72,"#ffffff")
                label(d,(540,700),"RACE WINNER",54,"#75f5dc")
                label(d,(540,850),names[winner],120,"#ffdc67")
                label(d,(540,980),MODE_TITLES[mode],38,"#ffffff")
                # Confetti from a deterministic seed.
                conf=random.Random(seed+frame_no//8)
                for j in range(75):
                    xx=conf.randrange(90,990); yy=conf.randrange(1050,1430)
                    col=CAR_COLORS[j%6]
                    d.rectangle((xx,yy,xx+7,yy+15),fill=col+(220,))
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        if proc.wait()!=0:
            raise RuntimeError("FFmpeg failed while rendering "+mode)
    except Exception:
        try: proc.stdin.close()
        except Exception: pass
        proc.kill()
        raise
    descriptions = {
        "supercar_gp":"🏁 Six supercars battle through a city circuit to a checkered finish.",
        "coastal_gt":"🌊 Six GT racers battle along a winding ocean-side circuit.",
        "bike_gp":"🏍️ Six superbikes race through a scenic mountain speedway.",
        "lorry_rumble":"🚛 Six giant lorries battle on a heavy-haul highway.",
        "bus_battle":"🚌 Six double-decker buses race through the downtown expressway.",
        "van_sprint":"🚐 Six custom vans sprint through a neon city circuit.",
        "animal_stampede":"🐆 Six wild animals race across a savannah dirt track.",
        "rocket_rally":"🚀 Six rockets blast around an orbital neon raceway."
    }
    caption.write_text(descriptions[mode]+" #GravityClash #RacingGame #Gaming #TikTok\n",encoding="utf-8")
    wav.unlink(missing_ok=True)
    print("Rendered",out,"at 1080x1920 / 60 FPS",flush=True)

def smoke_test():
    for mode in RACE_MODES:
        validate(mode)
        seed = 20261231
        sample = background(mode, seed)
        sprites = [vehicle_sprite(mode, i) for i in range(6)]
        assert all(sprite.size == (240, 390) for sprite in sprites)
        draw_road(sample, 0.37, mode)
        overlay_hud(sample, mode, 12.0, 0.37, list(enumerate([0.9,0.8,0.7,0.6,0.5,0.4])), seed,
                    participant_names(mode, seed))
    print("All eight racing modes passed sprite, scenery and HUD smoke tests.", flush=True)

if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="--test":
        smoke_test()
    else:
        render(sys.argv[1],int(sys.argv[2]))
