"""V9 real nine-camera check and editable candidate; no write to original .blend."""
import bpy,json
from pathlib import Path
p=Path('v9').resolve()
src=Path('c09_right_4132_clear_slot.py').read_text()
exec(src[:src.index("snap('E-clear-slot-F1370.png')")],{})
s=bpy.context.scene; r=s.render; s.frame_set(1)
assert s.frame_start==1 and s.frame_end==1440 and r.fps==24
marks=[(a.frame,a.camera.name) for a in sorted(s.timeline_markers,key=lambda x:x.frame) if a.camera]
assert len(marks)==9,marks
auds=[(a.name,bool(a.packed_file)) for a in bpy.data.sounds]
assert any(packed for _,packed in auds),auds
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Mount_Fuji_V9_九镜可编辑候选.blend'),compress=False)
out=p/'previews';out.mkdir(exist_ok=True)
r.engine='CYCLES';r.resolution_x=640;r.resolution_y=360;r.resolution_percentage=100
r.use_border=False;r.use_crop_to_border=False;r.use_persistent_data=True
s.cycles.device='CPU';s.cycles.samples=5;s.cycles.use_denoising=True
r.image_settings.file_format='JPEG';r.image_settings.quality=94
rows=[]
for i,(a,cam) in enumerate(marks):
 end=(marks[i+1][0]-1) if i+1<len(marks) else 1440
 f=(a+end)//2 if i!=8 else 1370
 s.frame_set(f)
 c=s.camera;assert c.name==cam,(i,f,c.name,cam)
 filename=f'C{i+1:02d}-f{f:04d}.jpg'
 r.filepath=str(out/filename)
 bpy.ops.render.render(write_still=True)
 rows.append(dict(shot=i+1,frame=f,range=[a,end],camera=cam,lens_mm=c.data.lens,position=list(c.matrix_world.translation),render=filename,device=s.cycles.device,spp=5,dimensions=[640,360]))
 (out/'metadata.json').write_text(json.dumps({'fps':r.fps,'packed_audio':auds,'rows':rows},ensure_ascii=False,indent=2))
