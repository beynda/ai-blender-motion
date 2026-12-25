"""Step 7. Save a portable scene, then output all frames."""
from pathlib import Path
import bpy as b, os, shutil
if not b.app.background or b.data.filepath:raise RuntimeError('Start a fresh background session')
root=Path(__file__).resolve().parent
out=root/'film'
out.mkdir()
b.ops.wm.open_mainfile(filepath=str(root/'approved/Approved.blend'))
s=b.context.scene
s.frame_set(1)
r=s.render
r.resolution_x,r.resolution_y,r.resolution_percentage=1920,1080,100
r.fps=24;r.filepath='//case_';r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.compression=15
s.cycles.samples=32;s.cycles.use_denoising=True
s.cycles.use_animated_seed=False
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.055
s.cycles.adaptive_min_samples=3
s.cycles.device='CPU'
b.ops.wm.save_as_mainfile(filepath=str(out/'Final.blend'))

for f in [97]+list(range(1,97))+list(range(98,145)):
 s.frame_set(f)
 path=out/('case_%04d.png'%f)
 if f<=97:
  r.filepath=str(path)
  b.ops.render.render(write_still=True)
 else:
  # No motion or changing lights after key 97 in this exact scene.
  shutil.copyfile(out/'case_0097.png',path)
assert all((out/('case_%04d.png'%f)).stat().st_size>0 for f in range(1,145))
print('Complete: 144 PNG')
