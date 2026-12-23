# PNG a WebP. Uso: blender -b --python a_webp.py -- ORIGEN DESTINO [calidad]
# Suaviza y redondea la transparencia de las zonas de vidrio: ese ruido no se ve y duplicaba el peso.
import bpy,sys,glob,os,numpy as np
a=sys.argv[sys.argv.index('--')+1:]; o,d=a[:2]; q=int(a[2]) if len(a)>2 else 84
s=bpy.context.scene; s.view_settings.view_transform='Standard'; s.view_settings.look='None'
r=s.render.image_settings; r.file_format='WEBP'; r.color_mode='RGBA'; r.quality=q
for f in sorted(glob.glob(o+'/*.png')):
    im=bpy.data.images.load(f); w,h=im.size; p=np.empty(w*h*4,np.float32); im.pixels.foreach_get(p); p=p.reshape(h,w,4); A=p[...,3]
    v=np.stack([np.roll(A,(i,j),(0,1)) for i in(-1,0,1) for j in(-1,0,1)]); plano=(v.max(0)-v.min(0)<.16)&(A>.02)&(A<.98)
    if plano.any(): B=v.mean(0); A=np.where(plano,np.round(B*42)/42,A); p[...,3]=A; im.pixels.foreach_set(p.ravel()); im.update()
    im.save_render(d+'/'+os.path.basename(f)[:-3]+'webp',scene=s); bpy.data.images.remove(im)
