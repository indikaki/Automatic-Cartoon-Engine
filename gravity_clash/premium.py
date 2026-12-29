import bpy, math, random, os
from mathutils import Vector
from math import sin, cos, pi
rng=random.Random(int(os.getenv('GITHUB_RUN_ID','42')))
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version >= (4,2,0) else 'BLENDER_EEVEE'
scene.render.resolution_x=1080;scene.render.resolution_y=1920;scene.render.resolution_percentage=100
scene.render.fps=60;scene.frame_start=1;scene.frame_end=1200
scene.world.color=(.12,.12,.12)
def mat(name,c,metal=0,rough=.3,emit=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 p.inputs['Emission Color' if 'Emission Color' in p.inputs else 'Emission'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
 return m
dark=mat('Obsidian',(.025,.045,.08),.75);gold=mat('Gold',(.8,.35,.04),.8);cyan=mat('Neon cyan',(.02,.65,1),.3,.25,3)
palette=[(1,.035,.07),(.02,.3,1),(1,.55,.015),(.02,.85,.25),(.65,.05,1),(.95,.2,.02)]
def cube(name,loc,scale,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 b=o.modifiers.new('Rounded edges','BEVEL');b.width=.08;b.segments=3;o.modifiers.new('Normals','WEIGHTED_NORMAL');return o
def sphere(loc,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=.38,location=loc);o=bpy.context.object;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def key(o,f,loc):
 o.location=loc;o.keyframe_insert(data_path='location',frame=f)
def text(body,loc,size,m):
 bpy.ops.object.text_add(location=loc);o=bpy.context.object;o.data.body=body;o.data.align_x='CENTER';o.data.size=size;o.data.extrude=.008;o.data.materials.append(m);return o
cube('Arena',(0,0,-.25),(9,13,.5),dark)
for x in [-4.45,4.45]:cube('Light rail',(x,0,.08),(.09,13,.15),cyan)
for y in [-6.45,6.45]:cube('Light rail',(0,y,.08),(9,.09,.15),cyan)
for j in range(9):
 for i in range(7):
  cube('Tile',((i-3)*1.22,(j-4)*1.35,.02),(1.17,1.30,.08),dark)
balls=[sphere(((i-2.5)*1.25,4,.48),mat('Team '+str(i),c,.48,.19)) for i,c in enumerate(palette)]
# Simulate elastic disc collisions and a shrinking circular survival boundary.
pos=[Vector(((i-2.5)*1.25,2.8)) for i in range(6)]
vel=[Vector((rng.uniform(-2,2),rng.uniform(-3,-1))) for i in range(6)]
alive=[True]*6;death=[1200]*6
bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.012,major_segments=96,minor_segments=8,location=(0,0,.12));ring=bpy.context.object;ring.data.materials.append(cyan)
for f in range(1,1201):
 t=f/60;radius=4.1 if t<3 else max(.65,4.1-(t-3)*.23)
 if f%3==1:
  ring.scale=(radius,radius,1);ring.keyframe_insert(data_path='scale',frame=f)
 for i in range(6):
  if not alive[i]:continue
  if t>2:
   vel[i]+=Vector((sin(t*2+i),cos(t*2+i)))*.025
   pos[i]+=vel[i]/60
   for a,limit in [(0,4.0),(1,5.9)]:
    if abs(pos[i][a])>limit:pos[i][a]=math.copysign(limit,pos[i][a]);vel[i][a]*=-1
   for j in range(i):
    if not alive[j]:continue
    d=pos[i]-pos[j]
    if .001<d.length<.76:
     n=d.normalized();over=(.76-d.length)/2;pos[i]+=n*over;pos[j]-=n*over
     rel=(vel[i]-vel[j]).dot(n)
     if rel<0:vel[i]-=rel*n;vel[j]+=rel*n
   if t>4 and sum(alive)>1 and pos[i].length>radius:
    alive[i]=False;death[i]=f
    key(balls[i],f,(pos[i].x,pos[i].y,.48));key(balls[i],f+25,(pos[i].x,pos[i].y,-2))
  if alive[i] and f%3==1:key(balls[i],f,(pos[i].x,pos[i].y,.48))
winner=max(range(6),key=lambda i:(alive[i],death[i]))
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0,-11,18));cam=bpy.context.object;aim(cam,(0,0,0));cam.data.type='ORTHO';cam.data.ortho_scale=16;scene.camera=cam
for loc,power,color,size in [((0,1,10),2200,(.7,.85,1),8),((-6,-3,5),1700,(.1,.5,1),5),((6,4,5),1800,(1,.25,.12),5)]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.color=color;o.data.shape='DISK';o.data.size=size;aim(o,(0,0,0))
# Camera-facing titles in safe margins.
white=mat('Title',(.9,.95,1),0,.5,1)
def hud(body,x,y,size,m,start=1,end=1200):
 o=text(body,(0,0,0),size,m);o.parent=cam;o.location=(x,y,-8);o.rotation_euler=(0,0,0)
 for f,hide in [(1,start>1),(max(1,start-1),start>1),(start,False),(end,False),(end+1,True)]:
  o.hide_render=hide;o.keyframe_insert(data_path='hide_render',frame=f)
hud('GRAVITY CLASH',0,6.7,.65,cyan)
hud('LAST BALL STANDING',0,5.85,.48,white)
hud('PICK YOUR COLOR',0,-5.8,.55,white,1,120)
hud('WHO WILL SURVIVE?',0,-5.8,.48,white,121,1000)
hud(['RED','BLUE','GOLD','GREEN','PURPLE','ORANGE'][winner]+' WINS',0,-5.8,.65,white,1001,1200)
hud('@gravityclash',0,-6.7,.42,cyan)
scene.render.image_settings.file_format='PNG'
scene.render.filepath=os.path.abspath('premium_frames/')
if os.getenv('PILOT_PREVIEW')=='1':
 scene.render.resolution_percentage=50
 for f in [1,360,720,1080]:
  scene.frame_set(f);scene.render.filepath=os.path.abspath('preview-%04d.png'%f);bpy.ops.render.render(write_still=True)
else:bpy.ops.render.render(animation=True)
