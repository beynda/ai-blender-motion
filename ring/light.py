"""Step 5. Two light setups for the same pose."""
import bpy as b, os
from pathlib import Path
from mathutils import Vector
if not b.app.background or b.data.filepath:raise RuntimeError('Start a fresh background session')
root=Path(__file__).resolve().parent
out=root/'looks'
out.mkdir()
b.ops.wm.open_mainfile(filepath=str(root/'case/Case.blend'))
s=b.context.scene
s.frame_set(97)
r=s.render;r.resolution_x,r.resolution_y=960,540
s.cycles.samples=16;s.cycles.use_denoising=True
s.cycles.max_bounces=5;s.cycles.sample_clamp_indirect=3
s.world.color=(.115,.145,.22)
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
def paint(name,color,rough,metal=0,sheen=0,glow=0):
 a=b.data.materials[name];a.use_nodes=True;a.diffuse_color=(*color,1)
 nodes=a.node_tree.nodes;links=a.node_tree.links
 p=nodes.get('Principled BSDF').inputs
 p['Base Color'].default_value=(*color,1)
 p['Metallic'].default_value=metal;p['Roughness'].default_value=rough
 if glow:
  p['Emission Color'].default_value=(*color,1);p['Emission Strength'].default_value=glow
 if sheen:
  p['Sheen Weight'].default_value=sheen
  p['Sheen Tint'].default_value=(.24,.39,.7,1)
  p['Sheen Roughness'].default_value=.36
  n=nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=265;n.inputs['Detail'].default_value=2
  tex=nodes.new('ShaderNodeTexCoord')
  links.new(tex.outputs['Object'],n.inputs['Vector'])
  bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.001
  links.new(n.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],p['Normal'])
 return p
paint('Shell',(.009,.025,.074),.46,0,.32)
paint('Lining',(.012,.036,.095),.61,0,.42)
paint('Floor',(.012,.023,.052),.43,.14)
paint('Gold',(.91,.52,.18),.235,.91)
paint('Foil',(1,.64,.26),.31,.72,0,.32)
paint('RingGold',(1,.57,.17),.16,.94,0,.05)
paint('Pave',(.94,.97,1),.115,.68,0,.22)
p=paint('Gem',(.15,.64,.92),.08,.56,0,.055)
p['Coat Weight'].default_value=.6
p['Transmission Weight'].default_value=.23
p['IOR'].default_value=1.94
for o in list(s.objects):
 if o.type=='LIGHT':b.data.objects.remove(o,do_unlink=True)
def panel(name,pos,watts,color,w,h,target=(0,0,.6)):
 b.ops.object.light_add(type='AREA',location=pos);o=b.context.object;o.name=name
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 a=o.data;a.energy=watts;a.color=color;a.shape='RECTANGLE';a.size=w;a.size_y=h
panel('Softbox',(-3.2,-3.6,5.5),780,(1,.89,.76),4,3)
for variant in ['A','B']:
 if variant=='B':panel('Strip',(3.4,1.9,3.8),610,(.64,.8,1),.65,4)
 r.filepath='//'+variant+'.png'
 b.ops.wm.save_as_mainfile(filepath=str(out/(variant+'.blend')))
 r.filepath=str(out/(variant+'.png'))
 b.ops.render.render(write_still=True)
