import bpy, math, sys, os, time
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; D=a[0]; modo=a[1]
S=bpy.context.scene; ob=bpy.data.objects
E_,D_,P_=ob['esmalte'],ob['dentina'],ob['pulpa']
def mat(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; return m,m.node_tree,m.node_tree.nodes['Principled BSDF']
# esmalte: porcelana traslúcida
m,t,b=mat('esmalte'); b.inputs['Base Color'].default_value=(.95,.92,.86,1); b.inputs['Roughness'].default_value=.16
b.inputs['Subsurface Weight'].default_value=.55; b.inputs['Subsurface Radius'].default_value=(.16,.13,.10); b.inputs['Subsurface Scale'].default_value=1
b.inputs['Coat Weight'].default_value=.6; b.inputs['Coat Roughness'].default_value=.05; b.inputs['IOR'].default_value=1.5
E_.data.materials.append(m)
# dentina: marfil, pasa a vidrio
m,t,b=mat('dentina'); n=t.nodes; L=t.links
no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=7; no.inputs['Detail'].default_value=6
cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.70,.53,.34,1); cr.color_ramp.elements[1].color=(.86,.73,.54,1); cr.color_ramp.elements[0].position=.3; cr.color_ramp.elements[1].position=.7
L.new(no.outputs['Fac'],cr.inputs[0]); L.new(cr.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.38
b.inputs['Subsurface Weight'].default_value=.4; b.inputs['Subsurface Radius'].default_value=(.12,.07,.04); b.inputs['Subsurface Scale'].default_value=1
bu=n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.08; bu.inputs['Distance'].default_value=.02; no2=n.new('ShaderNodeTexNoise'); no2.inputs['Scale'].default_value=30; L.new(no2.outputs['Fac'],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
gl=n.new('ShaderNodeBsdfPrincipled'); gl.inputs['Base Color'].default_value=(.80,.93,.96,1); gl.inputs['Roughness'].default_value=.07; gl.inputs['Transmission Weight'].default_value=1; gl.inputs['IOR'].default_value=1.015; gl.inputs['Coat Weight'].default_value=.6; gl.inputs['Coat Roughness'].default_value=.05; gl.inputs['Coat IOR'].default_value=1.5
mx=n.new('ShaderNodeMixShader'); L.new(b.outputs[0],mx.inputs[1]); L.new(gl.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],n['Material Output'].inputs['Surface']); vidrio=mx.inputs[0]
D_.data.materials.append(m)
# pulpa
m,t,b=mat('pulpa'); b.inputs['Base Color'].default_value=(.80,.07,.05,1); b.inputs['Roughness'].default_value=.3; b.inputs['Subsurface Weight'].default_value=.4; b.inputs['Subsurface Radius'].default_value=(.2,.05,.03)
b.inputs['Emission Color'].default_value=(1,.19,.12,1); emi=b.inputs['Emission Strength']; P_.data.materials.append(m)
raiz=bpy.data.objects.new('raiz',None); S.collection.objects.link(raiz)
for o in(E_,D_,P_): o.parent=raiz
raiz.location=(0,0,.12)
def luz(loc,tam,pot,col):
    l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=tam; l.energy=pot; l.color=col
    o=bpy.data.objects.new('l',l); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
luz((-3.2,-3.2,3.6),(2.2,2.8),260,(1,.93,.84))
luz((3.8,-1.4,1.2),(1.0,4),120,(.72,.92,1))
luz((2.0,3.6,2.4),(3,2),210,(.55,.86,.95))
luz((-3.6,2.6,-.4),(1,4),120,(.60,.88,1))
luz((0,-1.5,-4),(3,3),28,(.6,.85,.95))
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.16,.20,.22,1); w.node_tree.nodes['Background'].inputs[1].default_value=.45
cam=bpy.data.cameras.new('c'); cam.lens=85; co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co
def camara(elev,dist,zc=0):
    e=math.radians(elev); co.location=(0,-dist*math.cos(e),zc+dist*math.sin(e)); co.rotation_euler=(Vector((0,0,zc))-co.location).to_track_quat('-Z','Y').to_euler()
sm=lambda x:max(0,min(1,x))**2*(3-2*max(0,min(1,x)))
N=90
def pose(f):
    u=f/(N-1)
    # 0-.18 entera girando | .18-.45 sube el esmalte | .45-.75 dentina se vuelve vidrio | .75-1 se vuelve a armar
    abre=sm((u-.14)/.26)-sm((u-.76)/.22); vid=sm((u-.42)/.2)-sm((u-.72)/.12)
    raiz.rotation_euler=(0,0,math.radians(-28+360*(.08*u+.92*sm(u))*1.0))
    E_.location.z=.80*abre; raiz.location.z=.18-.30*abre
    vidrio.default_value=.97*vid; emi.default_value=.05+.22*vid
    camara(24-13*abre+4*vid,7.3+1.0*abre,0)
S.render.engine='CYCLES'; pr=bpy.context.preferences; bpy.ops.preferences.addon_enable(module='cycles'); c=pr.addons['cycles'].preferences; c.compute_device_type='HIP'; c.refresh_devices()
for x in c.devices: x.use=('6700' in x.name)
print('DISP',[(x.name,x.use) for x in c.devices])
S.cycles.device='GPU'; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'; S.cycles.max_bounces=10; S.cycles.transmission_bounces=8
S.render.film_transparent=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.35
S.render.image_settings.file_format='PNG' if modo=='prueba' else 'WEBP'; S.render.image_settings.color_mode='RGBA'; S.render.image_settings.quality=76
if modo=='prueba':
    S.render.resolution_x,S.render.resolution_y=480,600; S.cycles.samples=48; fs=[int(x) for x in a[2].split(',')]; pre='p'
else:
    S.render.resolution_x,S.render.resolution_y=760,950; S.cycles.samples=80; i,j=int(a[2]),int(a[3]); fs=range(i,j); pre='f/'
for f in fs:
    t0=time.time(); pose(f); S.render.filepath=f'{D}/{pre}{f:03d}'; bpy.ops.render.render(write_still=True); print('CUADRO',f,round(time.time()-t0,1),flush=True)
