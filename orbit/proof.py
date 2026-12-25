import bpy as b
from pathlib import Path
root=Path(__file__).resolve().parent
assert b.app.background and not b.data.filepath
b.ops.wm.open_mainfile(filepath=str(root/'rebuild/Orbit.blend'))
out=root/'proof'
out.mkdir()
s=b.context.scene
s.render.resolution_percentage=25
s.cycles.samples=2
a=b.data.materials.new('Test')
a.diffuse_color=(.4,.4,.4,1)
s.view_layers[0].material_override=a
for f in [121,193]+list(range(1,121)):
 s.frame_set(f)
 s.render.filepath=str(out/('test_%04d.png'%f))
 b.ops.render.render(write_still=True)
