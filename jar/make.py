import bpy as b, os, sys, json, math, re
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
mode=sys.argv[-1]
if mode not in ('gray','look','draft','final') or not b.app.background or b.data.filepath: raise ValueError('Use a fresh Blender background session and choose gray, look, draft or final')
d=json.loads((root/'design.json').read_text(encoding='utf-8-sig'))
colors={'jade':(.018,.21,.17),'plum':(.24,.035,.12),'ink':(.02,.05,.15)}
if not re.fullmatch('[A-Z]{1,6}',d['name']) or d['color'] not in colors or not .3<=d['lift']<=.8 or not 0<=d['turn']<=90: raise ValueError('Check name, color, lift and turn')
out=root/mode
out.mkdir()
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.world=b.data.worlds.new('Studio')
s.world.color=(.15,.15,.15)
r=s.render
r.engine='CYCLES'
r.use_persistent_data=True
s.cycles.samples=32 if mode=='final' else 6 if mode=='look' else 2
s.cycles.use_denoising=True
r.resolution_x,r.resolution_y=(1920,1080) if mode=='final' else (640,360)
r.resolution_percentage=100
r.fps=24
s.frame_start,s.frame_end=1,96
r.image_settings.file_format='PNG'
def mat(n,c,m=0):
 a=b.data.materials.new(n);a.use_nodes=True
 p=a.node_tree.nodes.get('Principled BSDF').inputs
 p['Base Color'].default_value=(*((.45,)*3 if mode=='gray' else c),1)
 p['Metallic'].default_value=0 if mode=='gray' else m
 p['Roughness'].default_value=.31
 a.diffuse_color=p['Base Color'].default_value
 return a
body=mat('Enamel',colors[d['color']]);gold=mat('Champagne',(.87,.56,.27),.72);iv=mat('Milk',(.96,.87,.68));stone=mat('Sand',(.56,.48,.41))
def ring(n,x,z,h,a,parent=None):
 b.ops.mesh.primitive_cylinder_add(vertices=96,radius=x,depth=h)
 o=b.context.object;o.name=n;o.parent=parent;o.location.z=z;o.data.materials.append(a)
 v=o.modifiers.new('Soft','BEVEL');v.width=min(.045,h*.28);v.segments=4
 return o
ring('Ground',100,-.4,.4,stone)
ring('Stand',1.45,.1,.2,iv)
jar=ring('Jar',.85,.75,1.1,body)
ring('Neck',.74,.61,.12,gold,jar)
ring('Seal',.69,.67,.02,iv,jar)
lid=ring('Lid',.86,1.6,.34,gold)
ring('Inlay',.78,.17,.025,body,lid)
if mode!='gray':
 b.ops.object.text_add()
 o=b.context.object;o.name='Label';o.parent=jar;o.location=(0,-.855,0);o.rotation_euler.x=math.pi/2
 t=o.data;t.body=d['name'];t.align_x=t.align_y='CENTER';t.size=.24;t.extrude=.004;t.materials.append(iv)
for f,angle in [(1,-d['turn']),(37,0),(96,0)]:
 jar.rotation_euler.z=math.radians(angle);jar.keyframe_insert('rotation_euler',frame=f)
for f,z in [(1,1.6),(37,1.6),(61,1.6+d['lift']),(85,1.6),(96,1.6)]:
 lid.location.z=z;lid.keyframe_insert('location',frame=f)
def aim(o):o.rotation_euler=(Vector((0,0,1.28))-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size in [((-3,-4,5),420,4),((3,2,4),560,3),((2,-4,2),90,2)]:
 b.ops.object.light_add(type='AREA',location=pos);o=b.context.object;o.data.energy=power;o.data.size=size;aim(o)
b.ops.object.camera_add(location=(0,-8,3.55));s.camera=b.context.object;s.camera.data.lens=50;aim(s.camera)
r.filepath='//jar_'
s.frame_set(61)
b.ops.wm.save_as_mainfile(filepath=str(out/'Jar.blend'))
for f in ([1,37,61,85] if mode=='gray' else [61] if mode=='look' else range(1,97)):
 s.frame_set(f);r.filepath=str(out/('jar_%04d.png'%f));b.ops.render.render(write_still=True)
