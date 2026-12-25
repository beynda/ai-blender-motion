"""Step 4. Run in an empty Blender background process."""
import bpy as b, math as m, os
from mathutils import Vector
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
if not b.app.background or b.data.filepath: raise RuntimeError("Start a fresh background session")
root=Path(__file__).resolve().parent
out=root/'case'
out.mkdir()
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.world=b.data.worlds.new("Studio")
s.world.color=(.18,.18,.18)
r=s.render
r.engine='CYCLES'
r.use_persistent_data=True
s.cycles.samples=2
s.cycles.use_denoising=True
s.cycles.max_bounces=4
r.resolution_x,r.resolution_y,r.resolution_percentage=640,360,100
r.fps=24
s.frame_start,s.frame_end=1,144
r.image_settings.file_format='PNG'
r.filepath='//case_'
pi=m.pi
mats={}
for name in ['Shell','Lining','Gold','RingGold','Gem','Pave','Floor','Foil','Shadow']:
 a=b.data.materials.new(name)
 a.diffuse_color=(.42,.42,.42,1)
 mats[name]=a
def obj(name,loc,mesh=None,mat=None,parent=None):
 o=b.data.objects.new(name,mesh);s.collection.objects.link(o)
 o.parent=parent;o.location=loc
 if mat:o.data.materials.append(mats[mat])
 return o
def mesh(name,verts,faces,mat,parent=None,smooth=True):
 d=b.data.meshes.new(name)
 d.from_pydata(verts,[],faces);d.update()
 if smooth:
  for p in d.polygons:p.use_smooth=True
 return obj(name,(0,0,0),d,mat,parent)
def profile(name,rows,mat,parent=None,closed=False,smooth=True):
 n=len(rows[0]);f=[]
 for j in range(len(rows) if closed else len(rows)-1):
  a=j*n;z=((j+1)%len(rows))*n
  for i in range(n):
   t=(i+1)%n;f.append((a+i,a+t,z+t,z+i))
 if not closed:
  f.extend([tuple(reversed(range(n))),tuple(range(z,z+n))])
 return mesh(name,sum(rows,[]),f,mat,parent,smooth)
def rect(w,h,rad,z):
 pts=[]
 for j,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
  for k in range(13):
   a=pi*.5*(j+k/12)
   pts.append((sx*(w-rad)+rad*m.cos(a),sy*(h-rad)+rad*m.sin(a),z))
 return pts
def rim(name,sections,mat,parent=None,closed=False):
 return profile(name,[rect(w,w-.5,rad,z) for w,rad,z in sections],mat,parent,closed)
def ellipse(x,y,z,rx,ry,n=128,a=0):
 return [(x+rx*m.cos(a+2*pi*i/n),y+ry*m.sin(a+2*pi*i/n),z) for i in range(n)]
def bead(name,pos,scale,mat,parent=None):
 b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12)
 o=b.context.object;o.name=name;o.parent=parent;o.location=pos;o.scale=scale;o.data.materials.append(mats[mat])
 for p in o.data.polygons:p.use_smooth=True
 return o
def line(points,thick,mat,parent,loop=False):
 c=b.data.curves.new('Wire','CURVE');c.dimensions='3D';c.bevel_depth=thick;c.bevel_resolution=3;c.use_fill_caps=True
 u=c.splines.new('POLY');u.points.add(len(points)-1)
 for v,p in zip(u.points,points):v.co=(*p,1)
 u.use_cyclic_u=loop
 return obj('Detail',(0,0,0),c,mat,parent)
# The tray is hollow. All horizontal dimensions below are half-extents.
base=obj('Base',(0,0,0))
rim('Tray',[(1.36,.19,0),(1.4,.2,.004),(1.47,.24,.035),(1.498,.26,.1),(1.5,.26,.16),(1.5,.26,.532),(1.494,.254,.556),(1.47,.23,.576),(1.39,.19,.576),(1.37,.17,.55),(1.37,.17,.12),(1.35,.15,.1)],'Shell',base)
rim('Lip',[(1.475,.24,.56),(1.49,.25,.567),(1.49,.25,.591),(1.48,.24,.599),(1.36,.165,.599),(1.35,.16,.59),(1.35,.16,.56)],'Gold',base,True)
rim('Foot',[(1.469,.24,.033),(1.484,.25,.049),(1.485,.25,.057),(1.47,.24,.061)],'Gold',base,True)
# Velvet top with a real radial depression. Map the outer edge to a rounded rectangle.
def cushion(w,h,z):
 row=[]
 for x,y,_ in ellipse(0,0,z,1,1):
  k=((x/w)**10+(y/h)**10)**(-.1)
  row.append((x*k,y*k,z))
 return row
rows=[cushion(1.37,.87,.14),cushion(1.37,.87,.48),cushion(1.31,.81,.533),cushion(1.25,.78,.543)]
rows.extend(ellipse(0,0,z,x,y) for x,y,z in [(1.02,.755,.543),(.9,.73,.53),(.80,.693,.495),(.71,.64,.425),(.64,.59,.395),(.59,.56,.390),(.48,.46,.39),(.41,.4,.405),(.35,.34,.45),(.27,.26,.46),(.15,.14,.46)])
profile('Cushion',rows,'Lining',base)
hinge=obj('Hinge',(0,1,.6));lid=obj('Lid',(0,-1,0),parent=hinge)
rim('Cap',[(1.39,.18,.013),(1.485,.25,.013),(1.5,.26,.035),(1.5,.26,.079),(1.493,.253,.123),(1.46,.22,.173),(1.4,.17,.197),(1.35,.15,.2),(1.04,.15,.2)],'Shell',lid)
rim('Gilt',[(1.47,.24,.001),(1.49,.25,.008),(1.49,.25,.027),(1.47,.24,.032),(1.36,.17,.032),(1.36,.17,.001)],'Gold',lid,True)
rim('Interior',[(1.22,.19,.004),(1.305,.2,.004),(1.34,.19,.011),(1.37,.18,.03)],'Lining',lid)
line(rect(1.28,.78,.17,.004),.0035,'Foil',lid,True)
line(rect(1.295,.795,.175,.2),.004,'Foil',lid,True)
bead('Button',(0,-.999,.487),(.112,.023,.057),'Gold',base)
# A compact engraved sun and wordmark inside and outside
for side in [-1,1]:
 z=.002 if side<0 else .202
 y=-side*.0
 y=side*.205
 line(ellipse(0,y,z,.089,.089,56),.005,'Foil',lid,True)
 for j in range(32):
  a=2*pi*j/32;d=.262 if j%4==0 else .214 if j%2==0 else .165
  line([(t*m.cos(a),y+t*m.sin(a),z) for t in (.115,d)],.004,'Foil',lid)
 c=b.data.curves.new('Signature','FONT');c.body='A U R E L L E';c.align_x=c.align_y='CENTER';c.size=.166;c.extrude=.001
 mark=obj('Signature',(0,-side*.22,z),c,'Foil',lid)
 if side<0:mark.rotation_euler.x=pi
# Broad gold band with a low, forward-facing brilliant and a scalloped setting
jewel=obj('Ring',(0,-.05,.456),parent=base)
profile('Band',[ellipse(0,0,z,t,t) for t,z in [(.436,-.062),(.46,-.066),(.5,-.066),(.526,-.055),(.533,-.027),(.533,.027),(.526,.055),(.503,.066),(.457,.066),(.437,.061),(.426,.042),(.426,-.04)]],'RingGold',jewel,True)
mount=obj('Crown',(0,.453,.023),parent=jewel);mount.rotation_euler.x=m.radians(22)
def gem(x,y,z,k,par,material):
 rows=[ellipse(x,y,z+dz*k,rad*k,rad*k,16,offset*pi/16) for rad,dz,offset in [(.005,-.103,0),(.156,-.004,0),(.157,.004,0),(.127,.032,1),(.084,.052,0)]]
 return profile('Brilliant',rows,material,par,False,False)
gem(0,0,0,1,mount,'Gem')
profile('Basket',[ellipse(0,0,z,t,t,64) for t,z in [(.09,-.085),(.165,-.019),(.169,.001),(.158,.008),(.15,-.008),(.082,-.077)]],'RingGold',mount,True)
for x,y,z in ellipse(0,0,.005,.155,.155,6,pi/6):bead('Prong',(x,y,z),(.014,.014,.026),'RingGold',mount)
for sign in [-1,1]:
 for j in range(6):
  a=sign*(.407+.134*j)
  gem(.48*m.sin(a),.48*m.cos(a),.067,.169,jewel,'Pave')
b.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.001))
b.context.object.data.materials.append(mats['Floor'])
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.light_add(type='AREA',location=(-3,-4,6));o=b.context.object;o.data.energy=600;o.data.size=5;aim(o,(0,0,0))
b.ops.object.camera_add();cam=s.camera=b.context.object;cam.data.lens=40;cam.data.sensor_width=36
for f,pos in [(1,(0,-10,6)),(37,(0,-7,5))]:
 cam.location=pos;aim(cam,(0,0,1))
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
for f,angle in [(37,0),(97,-100)]:
 hinge.rotation_euler.x=m.radians(angle);hinge.keyframe_insert('rotation_euler',frame=f)
for f in [1,37,67,97,120,144]:s.timeline_markers.new(str(f),frame=f)
for f in range(1,145):
 s.frame_set(f)
 pts=[world_to_camera_view(s,cam,lid.matrix_world@Vector((x,y,z))) for x in (-1.5,1.5) for y in (-1,1) for z in (0,.2)]
 if f in (1,37,67,97,144):print('Bounds',f,min(p.x for p in pts),max(p.y for p in pts),flush=True)
 assert max(p.y for p in pts)<1 and min(p.x for p in pts)>0
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(out/'Case.blend'))
for f in range(1,121):
 s.frame_set(f);r.filepath=str(out/('case_%04d.png'%f));b.ops.render.render(write_still=True)
