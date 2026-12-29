import bpy as b, math as m
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.world=b.data.worlds.new('night')
s.world.color=(.16,.2,.32)
s.render.engine='CYCLES'
s.cycles.samples=10
s.cycles.max_bounces=3
s.cycles.use_denoising=False
s.render.film_transparent=True
s.render.resolution_percentage=100
s.view_settings.view_transform='Standard'
def mat(c,metal=.45,emit=0):
 a=b.data.materials.new('paint')
 a.use_nodes=True
 p=a.node_tree.nodes.get('Principled BSDF')
 for k,v in [('Base Color',(*c,1)),('Roughness',.23),('Metallic',metal),('Emission Color' if b.app.version[0]>=4 else 'Emission',(*c,1)),('Emission Strength',emit)]:p.inputs[k].default_value=v
 return a
def obj(a):
 o=b.context.object;o.data.materials.append(a)
 for p in o.data.polygons:p.use_smooth=True
 return o
b.ops.object.camera_add(location=(0,0,15))
cam=s.camera=b.context.object
cam.data.type='ORTHO'
for x,y,z,e,w,h in [(-4,5,6,630,5,.75),(5,2,3,400,.6,5),(0,-5,2,200,4,.4)]:
 b.ops.object.light_add(type='AREA',location=(x,y,z))
 o=b.context.object;o.data.energy=e;o.data.shape='RECTANGLE';o.data.size=w;o.data.size_y=h
 o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
def render(n,size,width):
 cam.data.ortho_scale=width;s.render.resolution_x=s.render.resolution_y=size
 s.render.filepath='//'+n+'.png' if b.data.filepath else __import__('os').path.abspath(n+'.png')
 b.ops.render.render(write_still=True)
b.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=64,radius=1)
ball=obj(mat((1,1,1)))
for i,c in enumerate([(1,.009,.027),(.006,.28,1),(1,.58,.003),(.012,.97,.24),(.5,.022,1),(1,.015,.46)]):
 ball.data.materials[0]=mat(c,.39,.14)
 render('orb'+str(i),256,2.02)
ball.hide_render=True
steel=mat((.062,.105,.185),.8);ink=mat((.009,.022,.049),.35);ice=mat((.006,.57,.86),.2,1.8)
for r,h,z,a in [(5,.4,-.35,steel),(4.87,.4,-.27,ink),(4.56,.4,-.2,steel),(4.38,.36,-.16,ink)]:
 b.ops.mesh.primitive_cylinder_add(vertices=192,radius=r,depth=h,location=(0,0,z))
 o=obj(a)
 for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
 q=o.modifiers.new('round','BEVEL');q.width=.06;q.segments=4
for r,w,a in [(4.95,.022,ice),(4.65,.065,steel),(4.42,.022,ice),(4.3,.03,steel)]:
 b.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=w,major_segments=192,location=(0,0,.015));obj(a)
for i in range(96):
 t=i*m.pi/48
 b.ops.mesh.primitive_cube_add(size=1,location=(4.78*m.cos(t),4.78*m.sin(t),.01))
 o=b.context.object;o.scale=(.13,.055,.05);o.rotation_euler.z=t;o.data.materials.append(ice if i%4==0 else steel)
render('arena',1080,10.15)
