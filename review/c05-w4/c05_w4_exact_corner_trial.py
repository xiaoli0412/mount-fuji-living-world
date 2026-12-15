"""W4 photographed return only: geometrically anchored closed siding and concrete foot.
No light changes, no geometry beyond this one parcel's corner, no frontage claim."""
import bpy,json,os,math
from pathlib import Path
from mathutils import Vector
root=Path('v9/city/C05-W4').resolve()
lookup=json.loads(Path('v9/location/c05_turn_evidence/C05-W4-exact-corner-and-ground.json').read_text())
pose=lookup['along'];C=Vector(pose['corner']);T=Vector(pose['return_t']);S=Vector(pose['street_s']);N=Vector(pose['return_n']);M=Vector(pose['street_n'])
s=bpy.context.scene;f=int(os.environ.get('FUJI_W4_FRAME','696'));s.frame_set(f);assert s.camera.name.startswith('05 ·')
mode=os.environ.get('FUJI_W4_TEST','A')
obs=s.objects['Hero plaster / Nishiura wall 4']; assert len(obs.data.polygons)>15
for v,q in zip(obs.data.polygons[15].vertices,lookup['faces_raw']['15']['points']):
 assert (obs.matrix_world@obs.data.vertices[v].co-Vector(q)).length<.002
def mason(name,col,rough=.77,scale=138,distance=.00065):
 ma=bpy.data.materials.new(name);ma.use_nodes=True
 ns=ma.node_tree.nodes;l=ma.node_tree.links
 bs=ns.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1)
 bs.inputs['Roughness'].default_value=rough;bs.inputs['Specular IOR Level'].default_value=.30
 g=ns.new('ShaderNodeNewGeometry');t=ns.new('ShaderNodeTexNoise')
 t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=2.4
 l.new(g.outputs['Position'],t.inputs['Vector'])
 b=ns.new('ShaderNodeBump');b.inputs['Strength'].default_value=.21;b.inputs['Distance'].default_value=distance
 l.new(t.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],bs.inputs['Normal'])
 return ma
def material_siding():
 ma=mason('V9 C05 W4 · chalked pale grey-beige vertical siding',(.39,.370,.332),.77,111.)
 ns=ma.node_tree.nodes;l=ma.node_tree.links
 g=next(n for n in ns if n.type=='NEW_GEOMETRY')
 old=next(n for n in ns if n.type=='BUMP')
 bs=ns.get('Principled BSDF')
 v=ns.new('ShaderNodeVectorMath');v.operation='SUBTRACT';l.new(g.outputs['Position'],v.inputs[0]);v.inputs[1].default_value=C
 t=ns.new('ShaderNodeVectorMath');t.operation='DOT_PRODUCT';l.new(v.outputs[0],t.inputs[0]);t.inputs[1].default_value=T
 def m(typ, a, b=None):
  n=ns.new('ShaderNodeMath');n.operation=typ
  for i,vv in enumerate([a,b]):
   if vv is None:continue
   if isinstance(vv,(int,float)):n.inputs[i].default_value=vv
   else:l.new(vv,n.inputs[i])
  return n.outputs[0]
 slot=m('ADD',m('DIVIDE',t.outputs['Value'],.152),.087)
 x=m('FRACT',slot)
 seam=m('MINIMUM',x,m('SUBTRACT',1.,x))
 factor=ns.new('ShaderNodeMapRange');factor.clamp=True;factor.interpolation_type='SMOOTHERSTEP'
 l.new(seam,factor.inputs['Value']);factor.inputs['From Min'].default_value=.003;factor.inputs['From Max'].default_value=.022 if mode=='C' else .038
 factor.inputs['To Min'].default_value=.72 if mode=='C' else .47;factor.inputs['To Max'].default_value=1.0
 mix=ns.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.
 mix.inputs[1].default_value=(.37,.349,.313,1.)
 fac=factor.outputs[0]
 if mode=='C':
  rnd=ns.new('ShaderNodeTexWhiteNoise');rnd.noise_dimensions='1D';l.new(m('FLOOR',slot),rnd.inputs['W'])
  fac=m('MULTIPLY',fac,m('ADD',.967,m('MULTIPLY',rnd.outputs['Value'],.065)))
 l.new(fac,mix.inputs[2]);l.new(mix.outputs[0],bs.inputs['Base Color'])
 bump=ns.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.62;bump.inputs['Distance'].default_value=.00133 if mode=='C' else .0023
 l.new(factor.outputs[0],bump.inputs['Height']);l.new(old.outputs[0],bump.inputs['Normal']);l.new(bump.outputs[0],bs.inputs['Normal'])
 return ma
def high(kind,d):
 arr=[k for k in lookup['foot_controls'] if k['type']==kind]
 for a,b in zip(arr,arr[1:]):
  if a['along_m']<=d+1.e-6<=b['along_m']:
   z0=a['Nishiura · surveyed surface, 1m interpolated grade'][0]
   z1=b['Nishiura · surveyed surface, 1m interpolated grade'][0]
   t=(d-a['along_m'])/(b['along_m']-a['along_m'])
   return z0+(z1-z0)*t
 raise ValueError(d)
def pp(axis,n,a,b,z):
 w=C+axis*a+n*b;w.z=z;return w
def part(name,axis,n,s0,s1,o0,o1,z0,z1,mat,bevel=.002):
 v=[]
 for upper in [False,True]:
  for d,off in [(s0,o0),(s1,o0),(s1,o1),(s0,o1)]:
   z=(z1 if upper else z0);v.append(pp(axis,n,d,off,z(d) if callable(z) else z))
 faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 if axis.cross(n).z<0:faces=[tuple(reversed(q)) for q in faces]
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],faces);me.update();me.materials.append(mat)
 ob=bpy.data.objects.new(name,me);lay.objects.link(ob)
 if bevel:
  mod=ob.modifiers.new('Small physically weathered edge','BEVEL');mod.width=bevel;mod.segments=2
 return ob
if mode in {'B','C'}:
 lay=bpy.data.collections.new('V9 C05 W4 · verified turn kept reversible');s.collection.children.link(lay)
 mesh=obs.data.copy();obs.data=mesh
 m=material_siding();mesh.materials.append(m)
 assert len(mesh.materials)==2
 mesh.polygons[15].material_index=1
 toe=mason('V9 C05 W4 · short cool concrete foot',(.204,.206,.196),.81,188,.0006)
 edge=mason('V9 C05 W4 · worn brown corner trim',(.153,.103,.060),.71,115,.0018)
 # Foot sunk into the evaluated ground at each endpoint, height not exaggerated for picture.
 for axis,n,key,end in [(T,N,'return',1.01),(S,M,'street',.54)]:
  b=lambda d:high(key,d)-.012
  top=lambda d:high(key,d)+.241
  part('W4 · short existing cool foot '+key,axis,n,0.,end,-.012,.018,b,top,toe)
  part('W4 · weathered narrow corner '+key,axis,n,0.,.054,-.003,.021,top,-67.654 if key=='return' else -68.548,edge)
if os.environ.get('FUJI_W4_EXPORT')=='1':
 assert mode=='C'
 viewport=bpy.data.scenes.new('C05 W4 verified local geometry — asset only')
 viewport.collection.children.link(lay)
 coords=[obs.matrix_world@mesh.vertices[i].co for i in mesh.polygons[15].vertices]
 panel=bpy.data.meshes.new('W4 reference-supported return face 15')
 panel.from_pydata(coords,[],[(0,1,2,3)]);panel.materials.append(m);panel.update()
 ob=bpy.data.objects.new('C05 W4 · pale vertical return face only',panel);lay.objects.link(ob)
 for j in lay.objects:j.asset_mark()
 note=bpy.data.texts.new('W4回墙｜替换与许可')
 note.write('仅取证侧的独立可编辑资产，包含一张与原W4 #15 对应的三维建筑表面与四个脚线/角条实体。若用集合替换，请在另存工程先隐藏旧W4 #15再追加，准确世界坐标；不要让同址两个面的Z重叠。相机、店面、灯、参考照片均未打包。现场色调、细板间距、脚线高是参考重建，不是测绘。')
 dst=root/'MF_ARCH_C05_W4_现场转角_v003.blend'
 assert not dst.exists()
 bpy.data.libraries.write(str(dst),{viewport,note},fake_user=True,compress=True)
 print('independent local W4 saved',dst,flush=True)
 raise SystemExit(0)
r=s.render;r.engine='CYCLES';r.resolution_x,r.resolution_y,r.resolution_percentage=960,540,100
r.use_border=r.use_crop_to_border=False;r.use_persistent_data=False
r.image_settings.file_format='PNG';r.image_settings.color_depth='8'
s.cycles.device='CPU';s.cycles.samples=12;s.cycles.use_denoising=True
stem=root/f'C05-W4-F{f}-{mode}'
stem.with_suffix('.json').write_text(json.dumps(dict(frame=f,mode=mode,camera=s.camera.name,matrix=list(map(list,s.camera.matrix_world)),lens=s.camera.data.lens,exposure=s.view_settings.exposure,edited_wall_face=15,original_ground=True,height_assumed=.241,roof_unchanged=True),indent=2))
r.filepath=str(stem.with_suffix('.png'));bpy.ops.render.render(write_still=True)
