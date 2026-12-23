import bpy, math, sys, time
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; D=a[0]; modo=a[1]
src=open(D+'/escena.py',encoding='utf8').read()
# reutiliza materiales, luces y render de la muela
antes,despues=src.split("N=90\n"); _,render=despues.split("S.render.engine='CYCLES'"); 
exec(antes)
for o in(D_,P_): o.hide_render=True
def malla(n,fr,z0,z1,nz,nt=160):
    v=[];f=[]
    for i in range(nz+1):
        z=z0+(z1-z0)*i/nz
        for k in range(nt):
            t=2*math.pi*k/nt; r=fr(z,t); v.append((r*math.cos(t),r*math.sin(t),z))
    for i in range(nz):
        for k in range(nt):
            j=(k+1)%nt; f.append((i*nt+k,i*nt+j,(i+1)*nt+j,(i+1)*nt+k))
    v+= [(0,0,z0),(0,0,z1)]; c0,c1=len(v)-2,len(v)-1
    for k in range(nt):
        j=(k+1)%nt; f.append((c0,j,k)); f.append((c1,nz*nt+k,nz*nt+j))
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.update(); me.polygons.foreach_set('use_smooth',[True]*len(f))
    o=bpy.data.objects.new(n,me); S.collection.objects.link(o); o.parent=raiz
    m=o.modifiers.new('e','EDGE_SPLIT'); m.split_angle=math.radians(38); return o
def tornillo(z,t):
    h=(z+1.45)/1.45; nucleo=.115+.115*min(1,h*1.5)**.6; ext=.17+.125*min(1,h*1.9)**.7
    if h>.93: return .285
    p=.105; x=(z/p-t/(2*math.pi))%1.0
    d=max(0,1-abs(x-.5)/.36); d=min(1,d*1.5)
    if h>.80: p2=.05; x=(z/p2-t/(2*math.pi))%1.0; return .262+.022*max(0,1-abs(x-.5)/.4)
    if h<.05: ext=nucleo=.115*max(.2,(h/.05)**.5)
    return nucleo+(ext-nucleo)*d
def pilar(z,t):
    pts=[(0,.20),(.06,.285),(.16,.31),(.20,.27),(.62,.19),(.655,.17)]
    for (z0,r0),(z1,r1) in zip(pts,pts[1:]):
        if z<=z1+1e-6: return r0+(r1-r0)*(z-z0)/(z1-z0)
    return pts[-1][1]
T=malla('tornillo',tornillo,-1.45,0,900,220); A=malla('pilar',pilar,0,.655,260)
m,t,b=mat('titanio'); b.inputs['Metallic'].default_value=1; b.inputs['Base Color'].default_value=(.56,.60,.63,1); b.inputs['Roughness'].default_value=.27; T.data.materials.append(m)
m,t,b=mat('oro'); b.inputs['Metallic'].default_value=1; b.inputs['Base Color'].default_value=(.80,.83,.85,1); b.inputs['Roughness'].default_value=.16; A.data.materials.append(m)
S.world.node_tree.nodes['Background'].inputs[1].default_value=.9
N=60
def pose(f):
    u=f/(N-1); j=sm(u/.55); k=sm((u-.38)/.5)
    raiz.rotation_euler=(0,0,math.radians(-30+150*u)); raiz.location=(0,0,.20)
    T.location.z=-.50*(1-j)+.02; T.rotation_euler.z=-math.radians(420)*(1-j)
    A.location.z=.02+.0*(1-j); E_.location.z=.03+.62*(1-k)
    camara(9+7*k,9.2-1.5*k,0)
exec("S.render.engine='CYCLES'"+render.replace("{pre}","{pre}i"))
