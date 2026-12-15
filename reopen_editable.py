import bpy,json
from pathlib import Path
s=bpy.context.scene; r=s.render
ms=sorted((m.frame,m.camera.name) for m in s.timeline_markers if m.camera)
sounds=[(a.name,len(a.packed_file.data) if a.packed_file else 0) for a in bpy.data.sounds]
missing=[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file and(not i.filepath or not Path(bpy.path.abspath(i.filepath)).exists())]
assert len(ms)==9 and ms[0][0]==1 and ms[-1][0]==1201
assert (s.frame_start,s.frame_end,r.fps)==(1,1440,24)
assert (r.resolution_x,r.resolution_y,r.resolution_percentage)==(3840,2160,100)
assert not r.use_border and not r.use_crop_to_border and any(x[1]>0 for x in sounds)
assert not missing,missing
Path("v9/editable-reopen.json").write_text(json.dumps(dict(markers=ms,frames=[1,1440],fps=24,native_dimensions=[3840,2160],use_border=r.use_border,packed_sounds=sounds,missing_images=missing,scene=s.name),ensure_ascii=False,indent=2))
