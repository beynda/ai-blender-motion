"""Step 6. Render six proofs without overwriting the selected look."""
from pathlib import Path
import bpy as b, os
if not b.app.background or b.data.filepath:raise RuntimeError('Start a fresh background session')
root=Path(__file__).resolve().parent
out=root/'checks'
out.mkdir()
b.ops.wm.open_mainfile(filepath=str(root/'looks/B.blend'))
s=b.context.scene
if os.environ.get('RING_CUDA')=='1':
 pref=b.context.preferences.addons['cycles'].preferences
 pref.compute_device_type='CUDA';pref.refresh_devices()
 if not any(d.type=='CUDA' for d in pref.devices):raise RuntimeError('No CUDA device, unset RING_CUDA')
 for d in pref.devices:d.use=d.type=='CUDA'
 s.cycles.device='GPU'
for f in (1,37,67,97,120,144):
 s.frame_set(f)
 s.render.filepath=str(out/('frame_%04d.png'%f))
 b.ops.render.render(write_still=True)
