"""One revision after reviewing the six stills. Save separately."""
from pathlib import Path
import bpy as b, math as m
if not b.app.background or b.data.filepath:raise RuntimeError('Start a fresh background session')
root=Path(__file__).resolve().parent
out=root/'approved';out.mkdir()
b.ops.wm.open_mainfile(filepath=str(root/'looks/B.blend'))
s=b.context.scene
# Raise the composition as the lid opens, keeping camera location and lens fixed.
for f,value in [(1,-.055),(37,-.055),(97,.038)]:
 s.camera.data.shift_y=value
 s.camera.data.keyframe_insert('shift_y',frame=f)
def shader(n):return b.data.materials[n].node_tree.nodes.get('Principled BSDF').inputs
shader('Floor')['Roughness'].default_value=.79
shader('Floor')['Metallic'].default_value=0
shader('Floor')['Base Color'].default_value=(.014,.024,.048,1)
shader('Floor')['Specular IOR Level'].default_value=.09
b.data.objects['Strip'].data.energy=445
b.data.objects['Strip'].data.size=1.1
shader('Foil')['Emission Strength'].default_value=.19
shader('Lining')['Base Color'].default_value=(.006,.016,.047,1)
shader('Lining')['Sheen Weight'].default_value=.26
shader('RingGold')['Roughness'].default_value=.122
shader('RingGold')['Base Color'].default_value=(1,.62,.22,1)
# Triangular facets with cool reflection tints for a stylized cut.
g=b.data.objects['Brilliant']
for color in [(.012,.065,.185),(.02,.23,.55),(.39,.89,1),(.95,.995,1),(.015,.13,.24)]:
 mat=b.data.materials['Gem'].copy()
 p=mat.node_tree.nodes.get('Principled BSDF').inputs
 p['Base Color'].default_value=(*color,1)
 p['Emission Color'].default_value=(*color,1)
 p['Emission Strength'].default_value=.38
 p['Metallic'].default_value=.38
 g.data.materials.append(mat)
import bmesh
bm=bmesh.new();bm.from_mesh(g.data)
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)==4])
bm.to_mesh(g.data);bm.free()
for i,face in enumerate(g.data.polygons):
 face.material_index=2 if len(face.vertices)>3 else [1,3,2,5,4,1,0,3,5,1,3][(i*7)%11]
s.frame_set(1);s.render.filepath='//case_'
b.ops.wm.save_as_mainfile(filepath=str(out/'Approved.blend'))
s.cycles.samples=10
for f in [97,37,67,1,120,144]:
 s.frame_set(f);s.render.filepath=str(out/('frame_%04d.png'%f));b.ops.render.render(write_still=True)
