import bpy as b, math as m, os
from mathutils import Vector
if not b.app.background or b.data.filepath:
 raise RuntimeError("Run in a fresh background process only")
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'rebuild')
os.makedirs(out,exist_ok=False)
os.chdir(out)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.world=b.data.worlds.new("Space")
s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.002,.005,.021,1)
s.render.use_persistent_data=True
b.context.preferences.filepaths.save_version=0
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.use_denoising=True
s.render.resolution_x=1920
s.render.resolution_y=1080
s.render.resolution_percentage=100
s.render.fps=24
s.frame_start=1
s.frame_end=360
s.render.image_settings.file_format='PNG'
s.render.filepath='//frames/orbit_'
def mat(n,c,metal=0,emit=0):
 a=b.data.materials.new(n);a.use_nodes=True;a.diffuse_color=(*c,1)
 p=a.node_tree.nodes.get('Principled BSDF').inputs
 p['Base Color'].default_value=(*c,1);p['Metallic'].default_value=metal;p['Roughness'].default_value=.31
 p['Emission Color'].default_value=(*c,1);p['Emission Strength'].default_value=emit
 return a
iv=mat('Porcelain',(.78,.82,.92),.35)
au=mat('Brass',(.95,.43,.075),.66)
dk=mat('Graphite',(.028,.042,.08),.5)
blue=mat('Cells',(.024,.068,.34),.44)
gl=mat('Optics',(.015,.37,1),.2,2)
def obj(n,loc,d,a,typ='box',parent=None):
 if typ=='box':b.ops.mesh.primitive_cube_add(size=1)
 elif typ=='lens':b.ops.mesh.primitive_cylinder_add(vertices=64,radius=.5,depth=1)
 else:b.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=.5)
 o=b.context.object;o.name=n;o.parent=parent;o.location=loc;o.scale=d;o.data.materials.append(a)
 if typ=='lens':o.rotation_euler.x=m.pi/2
 if typ=='sphere':b.ops.object.shade_smooth()
 else:
  mod=o.modifiers.new('Edges','BEVEL');mod.width=.035;mod.segments=3
 return o
def empty(n,pos,parent=None):
 o=b.data.objects.new(n,None);s.collection.objects.link(o);o.parent=parent;o.location=pos;return o
bus=empty('Satellite',(0,0,0))
obj('Hull',(0,0,0),(1.6,1.35,1.25),iv,parent=bus)
obj('Band',(0,-.38,0),(1.65,.18,1.29),au,parent=bus)
obj('Deck',(0,0,.68),(1.3,1,.12),dk,parent=bus)
for j in range(7):obj('Fin',((j-3)*.16,0,.78),(.065,.87,.12),iv,parent=bus)
for sign,side in [(-1,'Left'),(1,'Right')]:
 obj('Shaft',(sign*.98,0,0),(.46,.19,.19),au,parent=bus)
 wing=empty(side,(sign*1.14,0,0),bus)
 obj('Rim',(sign*1.21,0,0),(2.42,.09,1.32),iv,parent=wing)
 for i in range(8):
  for j in range(4):obj('Cell',(sign*(.19+i*.29),-.06,(j-1.5)*.31),(.27,.045,.29),blue,parent=wing)
 for f,ang in [(1,78),(49,78),(121,0),(360,0)]:
  wing.rotation_euler.z=sign*m.radians(ang);wing.keyframe_insert('rotation_euler',frame=f)
eye=empty('Sensor',(0,-.65,0),bus)
for y,r,l,a in [(-.12,.96,.29,dk),(-.28,.87,.09,au),(-.35,.76,.1,dk),(-.41,.56,.05,gl),(-.45,.42,.04,dk),(-.48,.21,.03,gl)]:
 obj('Lens',(0,y,0),(r,r,l),a,'lens',eye)
for f,ang in [(1,0),(169,0),(217,48),(360,48)]:
 eye.rotation_euler.x=m.radians(ang);eye.keyframe_insert('rotation_euler',frame=f)
for f,ang in [(1,-12),(121,0),(360,13)]:
 bus.rotation_euler.y=m.radians(ang);bus.keyframe_insert('rotation_euler',frame=f)
planet=mat('Ocean',(.016,.09,.26),.12)
tree=planet.node_tree
noise=tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=14;noise.inputs['Detail'].default_value=7
ramp=tree.nodes.new('ShaderNodeValToRGB');r=ramp.color_ramp;r.elements[0].position=.41;r.elements[0].color=(.004,.012,.08,1);r.elements[1].position=.63;r.elements[1].color=(.55,.7,.95,1);r.elements.new(.55).color=(.012,.12,.43,1)
tree.links.new(noise.outputs[0],ramp.inputs[0]);tree.links.new(ramp.outputs[0],tree.nodes.get('Principled BSDF').inputs[0])
obj('Planet',(0,2,-23),(41,41,41),planet,'sphere')
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,col,w in [((-5,-6,7),(1,.81,.56),1300),((4,3,4),(.38,.62,1),2100),((3,-5,1),(.48,.62,1),320)]:
 b.ops.object.light_add(type='AREA',location=pos);o=b.context.object;o.data.color=col;o.data.energy=w;o.data.size=5;aim(o,(0,0,0))
b.ops.object.camera_add();cam=s.camera=b.context.object;cam.data.lens=44
for f,pos,t in [(1,(-6,-14,4),(0,0,-1)),(49,(-4,-11,2),(0,0,-.35)),(121,(0,-10,1),(0,0,0)),(169,(1,-5,1),(0,-.7,0)),(217,(1,-5,-1),(0,-.7,-.2)),(265,(3,-8,2),(0,0,-.85)),(313,(5,-12,4),(0,0,-1.25)),(360,(5,-12,4),(0,0,-1.25))]:
 cam.location=pos;aim(cam,t);cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f);s.timeline_markers.new(str(f),frame=f)
for layer in cam.animation_data.action.layers:
 for strip in layer.strips:
  for bag in strip.channelbags:
   for curve in bag.fcurves:
    curve.keyframe_points[-2].interpolation='CONSTANT'
s.frame_set(121)
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Orbit.blend'))
