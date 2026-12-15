"""C08 V9 selected PET display shells: 3 product families, not a globally graded shot."""
import os, bpy, json
from pathlib import Path
from mathutils import Vector
root=Path('v9/vending').resolve()
s=bpy.context.scene; f=int(os.environ.get('FUJI_C08_FRAME','1116'));s.frame_set(f)
assert s.camera.name.startswith('08 · Honcho')
r=s.render;r.engine='CYCLES';r.use_border=r.use_crop_to_border=False
r.resolution_x,r.resolution_y,r.resolution_percentage=960,540,100
r.image_settings.file_format='PNG';r.image_settings.color_depth='8'
s.cycles.device='CPU';s.cycles.samples=12;s.cycles.use_denoising=True
alt=os.environ.get('FUJI_C08_TEST','A')=='B'
# Heights in metres. Keep paired SKUs consistent and shelf-contact z=0.
# Radially resculpt discretely through the body/shoulder/neck bands, applying the
# same map to all shell, label, cap and interior surfaces so nothing detaches.
# They are three fictional display samples, not a photographed planogram.
spec={
 '03 · 朝もや':[(0,0,.95),(.024,.024,.98),(.131,.122,.96),(.161,.144,.94),(.187,.158,.97),(.214,.185,.98)],
 '08 · 一煎':[(0,0,1.00),(.024,.023,1.05),(.131,.126,1.01),(.161,.150,1.04),(.187,.176,1.0),(.214,.202,1.0)],
 '09 · 麦の風':[(0,0,.93),(.024,.023,.95),(.131,.126,.93),(.161,.139,.94),(.187,.169,1.02),(.214,.196,1.0)]}
data=[]
if alt:
 for key, profile in spec.items():
  matches=[o for o in s.objects if o.name.startswith('本町 • 雪代 | '+key+' • P500')]
  assert len(matches)==1
  o=matches[0]
  assert o.parent.name=='本町 • 雪代 | cabinet datum'
  o.data=o.data.copy()
  oldmax=max(v.co.z for v in o.data.vertices)
  assert .2139<oldmax<.2142
  for v in o.data.vertices:
   x,y,z0=v.co
   z=max(0,min(.214,z0*.214/oldmax))
   for (lo,y0,r0),(hi,y1,r1) in zip(profile,profile[1:]):
    if z<=hi+1.e-6:
     a=(z-lo)/(hi-lo); m=r0+(r1-r0)*a
     # Interpolation preserves uv & original seams.
     v.co=(x*m,y*m,y0+(y1-y0)*a)
     break
  assert abs(max(v.co.z for v in o.data.vertices)-profile[-1][1])<1.e-6
  assert min(v.co.z for v in o.data.vertices)==0.0
  o.data.update()
  data.append({'name':o.name,'original_height_m':oldmax,'new_height_m':max(v.co.z for v in o.data.vertices),'min_z':min(v.co.z for v in o.data.vertices),'same_cabinet_local_location':list(o.location)})
 name='C08-profile-B'
else:
 name='C08-profile-A'
(root/f'{name}-F{f}.json').write_text(json.dumps({'frame':f,'camera':s.camera.name,'matrix':list(map(list,s.camera.matrix_world)),'lens':s.camera.data.lens,'exposure':s.view_settings.exposure,'objects':data},indent=2,ensure_ascii=False))
r.filepath=str(root/f'{name}-F{f}.png');bpy.ops.render.render(write_still=True)
