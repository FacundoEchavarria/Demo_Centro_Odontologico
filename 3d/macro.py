import sys
a=sys.argv[sys.argv.index('--')+1:]; D=a[0]; modo='final'
src=open(D+'/escena.py',encoding='utf8').read().split("for f in fs:")[0].replace("a[1]","'final'").replace("a[2]","'0'").replace("a[3]","'1'")
exec(src)
pose(0); raiz.rotation_euler=(0,0,math.radians(35)); raiz.location=(0,0,0)
cam.lens=100; cam.dof.use_dof=True; cam.dof.aperture_fstop=.35
co.location=(-1.6,-3.6,2.9); t=Vector((.05,0,.66)); co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler(); cam.dof.focus_distance=(t-co.location).length-.32
S.render.resolution_x,S.render.resolution_y=1500,1200; S.cycles.samples=200 if len(a)<2 else 40; S.render.filepath=D+'/f/macro'; bpy.ops.render.render(write_still=True); print('CUADRO macro')
