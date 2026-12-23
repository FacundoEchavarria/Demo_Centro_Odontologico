import bpy, math, sys, os, time
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; D=a[0]; modo=a[1]
S=bpy.context.scene; ob=bpy.data.objects
E_,D_,P_=ob['esmalte'],ob['dentina'],ob['pulpa']
def mat(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; return m,m.node_tree,m.node_tree.nodes['Principled BSDF']
for x in('corona','leche_corona','leche_raiz'): ob[x].hide_render=True
def nodo(t,tipo,**v):
    n=t.nodes.new(tipo)
    for k,x in v.items(): n.inputs[k.replace('_',' ')].default_value=x
    return n
def rampa(t,pts):
    n=t.nodes.new('ShaderNodeValToRGB'); e=n.color_ramp.elements
    while len(e)<len(pts): e.new(.5)
    for x,(p,c) in zip(e,pts): x.position=p; x.color=(*c,1)
    return n
def esmalte(nombre,z0,z1,cuello=(.86,.62,.36)):
    # Porcelana: cálida en el cuello, blanca en el medio y apenas azulada y más fina en las puntas.
    # z0 es la altura del cuello y z1 la de las puntas, en coordenadas del objeto (z0 puede ser mayor).
    m,t,b=mat(nombre); L=t.links; co=nodo(t,'ShaderNodeTexCoord'); se=nodo(t,'ShaderNodeSeparateXYZ'); L.new(co.outputs['Object'],se.inputs[0])
    mr=nodo(t,'ShaderNodeMapRange'); mr.inputs['From Min'].default_value=z0; mr.inputs['From Max'].default_value=z1; L.new(se.outputs['Z'],mr.inputs['Value'])
    cr=rampa(t,[(0,cuello),(.26,(.93,.80,.61)),(.60,(.97,.905,.78)),(1,(.86,.91,.95))]); L.new(mr.outputs[0],cr.inputs[0])
    # tono tostado muy leve en el fondo de los surcos
    ge=nodo(t,'ShaderNodeAttribute'); ge.attribute_name='surco'; po=rampa(t,[(0,(1,1,1)),(.55,(.90,.76,.56)),(1,(.52,.33,.17))]); L.new(ge.outputs['Fac'],po.inputs[0])
    mu=t.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=.85; L.new(cr.outputs[0],mu.inputs[6]); L.new(po.outputs[0],mu.inputs[7]); L.new(mu.outputs[2],b.inputs['Base Color'])
    b.inputs['Subsurface Weight'].default_value=.6; b.inputs['Subsurface Radius'].default_value=(.075,.052,.034); b.inputs['Subsurface Scale'].default_value=1; b.inputs['IOR'].default_value=1.55
    # brillo irregular y ondulación mínima, para que los reflejos no parezcan de plástico
    n1=nodo(t,'ShaderNodeTexNoise',Scale=5.,Detail=3.); L.new(co.outputs['Object'],n1.inputs['Vector']); r=nodo(t,'ShaderNodeMapRange'); r.inputs['To Min'].default_value=.20; r.inputs['To Max'].default_value=.36; L.new(n1.outputs[0],r.inputs['Value']); L.new(r.outputs[0],b.inputs['Roughness'])
    mp=nodo(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(3,3,34); L.new(co.outputs['Object'],mp.inputs[0]); n2=nodo(t,'ShaderNodeTexNoise',Scale=1.,Detail=2.); L.new(mp.outputs[0],n2.inputs['Vector'])
    b1=nodo(t,'ShaderNodeBump',Strength=.10,Distance=.012); L.new(n2.outputs[0],b1.inputs['Height']); b2=nodo(t,'ShaderNodeBump',Strength=.16,Distance=.03); L.new(n1.outputs[0],b2.inputs['Height']); L.new(b1.outputs[0],b2.inputs['Normal']); L.new(b2.outputs[0],b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value=.45; b.inputs['Coat Roughness'].default_value=.10; return m
E_.data.materials.append(esmalte('esmalte',-.02,.80)); ob['corona'].data.materials.append(esmalte('ceramica',-.25,.80)); ob['leche_corona'].data.materials.append(esmalte('leche',-.15,.58,(.95,.88,.76)))
# dentina: marfil con vetas a lo largo de la raíz; "vidrio" la vuelve transparente y deja solo el borde
m,t,b=mat('dentina'); n=t.nodes; L=t.links
co=nodo(t,'ShaderNodeTexCoord'); mp=nodo(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(9,9,1.3); L.new(co.outputs['Object'],mp.inputs[0])
no=nodo(t,'ShaderNodeTexNoise',Scale=1.3,Detail=7.,Roughness=.6); L.new(mp.outputs[0],no.inputs['Vector']); cr=rampa(t,[(.30,(.66,.43,.21)),(.52,(.82,.62,.37)),(.72,(.90,.75,.52))]); L.new(no.outputs[0],cr.inputs[0])
se=nodo(t,'ShaderNodeSeparateXYZ'); L.new(co.outputs['Object'],se.inputs[0]); mr=nodo(t,'ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-1.35; mr.inputs['From Max'].default_value=.35; L.new(se.outputs['Z'],mr.inputs['Value'])
tz=rampa(t,[(0,(.80,.66,.50)),(.35,(1,.97,.92)),(.78,(1,.95,.86)),(1,(1,.86,.62))]); L.new(mr.outputs[0],tz.inputs[0]); mu=n.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; L.new(cr.outputs[0],mu.inputs[6]); L.new(tz.outputs[0],mu.inputs[7]); L.new(mu.outputs[2],b.inputs['Base Color'])
b.inputs['Roughness'].default_value=.46; b.inputs['Subsurface Weight'].default_value=.45; b.inputs['Subsurface Radius'].default_value=(.12,.06,.03); b.inputs['Subsurface Scale'].default_value=1; b.inputs['Coat Weight'].default_value=.12; b.inputs['Coat Roughness'].default_value=.25
bu=nodo(t,'ShaderNodeBump',Strength=.28,Distance=.02); L.new(no.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
lw=nodo(t,'ShaderNodeLayerWeight',Blend=.5); bo=rampa(t,[(.25,(.015,)*3),(.70,(.10,)*3),(1,(.62,)*3)]); L.new(lw.outputs['Facing'],bo.inputs[0])
tr=n.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(1,.985,.96,1); am=nodo(t,'ShaderNodeBsdfPrincipled',Roughness=.25); am.inputs['Base Color'].default_value=(.98,.84,.62,1); am.inputs['Emission Color'].default_value=(1,.80,.55,1); am.inputs['Emission Strength'].default_value=.12
g1=n.new('ShaderNodeMixShader'); L.new(bo.outputs[0],g1.inputs[0]); L.new(tr.outputs[0],g1.inputs[1]); L.new(am.outputs[0],g1.inputs[2])
br=nodo(t,'ShaderNodeBsdfAnisotropic',Roughness=.09); fr=rampa(t,[(0,(.03,)*3),(.55,(.07,)*3),(1,(.55,)*3)]); L.new(lw.outputs['Facing'],fr.inputs[0]); g2=n.new('ShaderNodeMixShader'); L.new(fr.outputs[0],g2.inputs[0]); L.new(g1.outputs[0],g2.inputs[1]); L.new(br.outputs[0],g2.inputs[2])
mx=n.new('ShaderNodeMixShader'); L.new(b.outputs[0],mx.inputs[1]); L.new(g2.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],n['Material Output'].inputs['Surface']); vidrio=mx.inputs[0]
D_.data.materials.append(m); ob['leche_raiz'].data.materials.append(m)
# pulpa: tejido con vasos finos
m,t,b=mat('pulpa'); L=t.links; co=nodo(t,'ShaderNodeTexCoord'); mp=nodo(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.38); L.new(co.outputs['Object'],mp.inputs[0]); no=nodo(t,'ShaderNodeTexNoise',Scale=6.,Detail=1.); no.inputs['Distortion'].default_value=.6; L.new(mp.outputs[0],no.inputs['Vector'])
cr=rampa(t,[(.40,(.86,.12,.075)),(.47,(.80,.08,.05)),(.50,(.58,.028,.028)),(.53,(.80,.08,.05)),(.62,(.90,.17,.10))]); L.new(no.outputs[0],cr.inputs[0]); L.new(cr.outputs[0],b.inputs['Base Color']); L.new(cr.outputs[0],b.inputs['Emission Color'])
bu=nodo(t,'ShaderNodeBump',Strength=.35,Distance=.02); L.new(no.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
b.inputs['Roughness'].default_value=.30; b.inputs['Subsurface Weight'].default_value=.35; b.inputs['Subsurface Radius'].default_value=(.12,.03,.02); b.inputs['Coat Weight'].default_value=.4; b.inputs['Coat Roughness'].default_value=.12; emi=b.inputs['Emission Strength']; P_.data.materials.append(m)
raiz=bpy.data.objects.new('raiz',None); S.collection.objects.link(raiz)
for o in(E_,D_,P_): o.parent=raiz
raiz.location=(0,0,.12)
def luz(loc,tam,pot,col):
    l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=tam; l.energy=pot; l.color=col
    o=bpy.data.objects.new('l',l); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
# LUCES_BUSTO: las originales, que siguen usando los retratos del equipo.
def luces_busto():
    for l in [x for x in ob if x.type=='LIGHT']: ob.remove(l)
    luz((-3.2,-3.2,3.6),(2.2,2.8),260,(1,.93,.84)); luz((3.8,-1.4,1.2),(1.0,4),120,(.72,.92,1)); luz((2.0,3.6,2.4),(3,2),210,(.55,.86,.95)); luz((-3.6,2.6,-.4),(1,4),120,(.60,.88,1)); luz((0,-1.5,-4),(3,3),28,(.6,.85,.95))
def suave(loc,tam,pot,col): o=luz(loc,tam,pot,col); o.data.shape='ELLIPSE'; return o
suave((-3.0,-3.4,3.8),(3.4,3.0),420,(1,.915,.80))
suave((3.9,-1.6,1.4),(.9,4.6),120,(.80,.94,1))
suave((2.0,3.6,2.6),(3.4,2.2),260,(.62,.89,.96))
suave((-3.7,2.4,-.2),(1.1,4.6),170,(.66,.90,1))
suave((0,-2.6,-3.6),(3.4,3),45,(.75,.90,.95)).visible_glossy=False
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.16,.20,.22,1); w.node_tree.nodes['Background'].inputs[1].default_value=.45
cam=bpy.data.cameras.new('c'); cam.lens=85; co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co
def camara(elev,dist,zc=0):
    e=math.radians(elev); co.location=(0,-dist*math.cos(e),zc+dist*math.sin(e)); co.rotation_euler=(Vector((0,0,zc))-co.location).to_track_quat('-Z','Y').to_euler()
sm=lambda x:max(0,min(1,x))**2*(3-2*max(0,min(1,x)))
N=179
def pose(f):
    u=f/(N-1)
    # 0-.18 entera girando | .18-.45 sube el esmalte | .45-.75 dentina se vuelve vidrio | .75-1 se vuelve a armar
    abre=sm((u-.14)/.26)-sm((u-.76)/.22); vid=sm((u-.42)/.2)-sm((u-.72)/.12)
    raiz.rotation_euler=(0,0,math.radians(-28+360*(.08*u+.92*sm(u))*1.0))
    E_.location.z=.88*abre; raiz.location.z=.18-.30*abre
    vidrio.default_value=.97*vid; emi.default_value=.05+.22*vid
    camara(24-13*abre+4*vid,7.3+1.15*abre,0)
S.render.engine='CYCLES'; pr=bpy.context.preferences; bpy.ops.preferences.addon_enable(module='cycles'); c=pr.addons['cycles'].preferences; c.compute_device_type='HIP'; c.refresh_devices()
for x in c.devices: x.use=('6700' in x.name)
print('DISP',[(x.name,x.use) for x in c.devices])
S.cycles.device='GPU'; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'; S.cycles.max_bounces=10; S.cycles.transparent_max_bounces=16; S.cycles.denoising_use_gpu=True; S.render.use_persistent_data=True; S.cycles.transmission_bounces=8
S.render.film_transparent=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.45
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'
if modo=='prueba':
    S.render.resolution_x,S.render.resolution_y=480,600; S.cycles.samples=48; fs=[int(x) for x in a[2].split(',')]; pre='p'
else:
    S.render.resolution_x,S.render.resolution_y=760,950; S.cycles.samples=160; i,j=int(a[2]),int(a[3]); fs=range(i,j,int(a[4]) if len(a)>4 else 1); pre='f/'
for f in fs:
    t0=time.time(); pose(f); S.render.filepath=f'{D}/{pre}{f:03d}'; bpy.ops.render.render(write_still=True); print('CUADRO',f,round(time.time()-t0,1),flush=True)
