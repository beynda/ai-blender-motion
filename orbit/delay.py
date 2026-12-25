import bpy, pathlib
src=pathlib.Path(bpy.data.filepath)
dest=src.with_name('Orbit-delay.blend')
if not src.is_file() or dest.exists(): raise RuntimeError('Check input or existing output')
sensor=bpy.data.objects['Sensor']
ad=sensor.animation_data
curves=[c for layer in ad.action.layers for strip in layer.strips for bag in strip.channelbags if bag.slot_handle==ad.action_slot_handle for c in bag.fcurves if c.data_path=='rotation_euler' and c.array_index==0]
curve,=curves
def times():return [k.co.x for k in curve.keyframe_points]
if times()!=[1,169,217,360]: raise ValueError(times())
print(times())
for k in curve.keyframe_points:
 if k.co.x in (169,217):
  x,l,r=k.co.x,k.handle_left.x,k.handle_right.x
  k.co.x=x+12;k.handle_left.x=l+12;k.handle_right.x=r+12
curve.update()
print(times())
if times()!=[1,181,229,360]:raise ValueError(times())
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
