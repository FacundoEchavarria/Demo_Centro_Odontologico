import bpy,sys,glob,os
o,d=sys.argv[sys.argv.index('--')+1:]
s=bpy.context.scene; s.view_settings.view_transform='Standard'; s.view_settings.look='None'
r=s.render.image_settings; r.file_format='WEBP'; r.color_mode='RGBA'; r.quality=84
for f in glob.glob(o+'/*.png'): bpy.data.images.load(f).save_render(d+'/'+os.path.basename(f)[:-3]+'webp',scene=s)
