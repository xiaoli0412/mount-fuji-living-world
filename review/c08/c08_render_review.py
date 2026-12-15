"""Generate consistent full-frame and matched crop board; verify same camera/light exposure."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import numpy as np
import json
root=Path(__file__).resolve().parent
p=[root/f'C08-profile-{v}-F1116' for v in 'AB']
source=[json.loads(t.with_suffix('.json').read_text()) for t in p]
for key in ['camera','frame','matrix','lens','exposure']: assert source[0][key]==source[1][key]
im=[Image.open(t.with_suffix('.png')).convert('RGB') for t in p]
d=np.max(np.abs(np.asarray(im[0],dtype='int16')-np.asarray(im[1],dtype='int16')),axis=2)
ys,xs=np.where(d>8)
report={'count_gt8':len(xs),'total':d.size,'changed_area_gt8':[int(min(xs)),int(min(ys)),int(max(xs)),int(max(ys))] if len(xs) else [],'pixel_count_outside_machine':int((d[:,:290]>8).sum()), 'p99':float(np.percentile(d,99)), 'camera':source[0]['camera'],'frame':source[0]['frame'],'objects':source[1]['objects'],'tests':'12 samples CPU, common existing F1116 animated camera, lighting, lens, exposure, denoising'}
(root/'c08_profile_comparison.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
board=Image.new('RGB',(1664,930),(19,28,38))
font_src='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
font=ImageFont.truetype(font_src,34); small=ImageFont.truetype(font_src,23)
dr=ImageDraw.Draw(board)
dr.text((24,16),'第八镜 ｜ 售货机样品瓶轮廓试验',font=font,fill=(237,242,247))
dr.text((24,68),'本町商业街 · 位置未证实的道具 · 同机位 Cycles 前后对照',font=small,fill=(165,184,200))
for i,img in enumerate(im):
 x=24+i*824
 dr.text((x,117),['A  原样品瓶','B  三款不同瓶肩与瓶身高度'][i],font=small,fill=(231,237,246))
 board.paste(img.resize((792,446)),(x,155))
 board.paste(img.crop((344,23,876,225)).resize((792,301)),(x,613))
board.save(root/'C08-F1116-A-B-internal.jpg',quality=95,subsampling=0)
print(json.dumps(report,ensure_ascii=False))
