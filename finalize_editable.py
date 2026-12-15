import bpy, json
from pathlib import Path
s=bpy.context.scene;r=s.render
s.frame_set(1)
assert (s.frame_start,s.frame_end,r.fps)==(1,1440,24)
r.use_border=False;r.use_crop_to_border=False
r.resolution_x,r.resolution_y,r.resolution_percentage=3840,2160,100
r.filepath='//renders/frame-'; r.use_overwrite=False
r.image_settings.file_format='PNG';r.image_settings.color_depth='16'
bpy.ops.wm.save_as_mainfile(filepath=str(Path("v9/Mount_Fuji_V9_九镜可编辑校样.blend").resolve()),compress=True)
