import bpy, math, sys, time
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; D=a[0]; modo=a[1]
src=open(D+'/escena.py',encoding='utf8').read()
# reutiliza materiales, luces y render de la muela
antes,despues=src.split("N=179\n"); _,render=despues.split("S.render.engine='CYCLES'"); 
exec(antes)
for o in(D_,P_): o.hide_render=True
E_.hide_render=True; E_=ob['corona']; E_.hide_render=False; E_.parent=raiz
def torneado(n,filas,nt=288):
    # filas: funciones t -> (radio, z), de abajo hacia arriba y después hacia adentro. Cierra las dos puntas.
    v=[];f=[]
    for fi in filas:
        for k in range(nt):
            t=2*math.pi*k/nt; r,z=fi(t); v.append((r*math.cos(t),r*math.sin(t),z))
    nz=len(filas)-1
    for i in range(nz):
        for k in range(nt):
            j=(k+1)%nt; f.append((i*nt+k,i*nt+j,(i+1)*nt+j,(i+1)*nt+k))
    z0=sum(p[2] for p in v[:nt])/nt; z1=sum(p[2] for p in v[-nt:])/nt; v+=[(0,0,z0),(0,0,z1)]; c0,c1=len(v)-2,len(v)-1
    for k in range(nt):
        j=(k+1)%nt; f.append((c0,j,k)); f.append((c1,nz*nt+k,nz*nt+j))
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.update(); me.polygons.foreach_set('use_smooth',[True]*len(f))
    o=bpy.data.objects.new(n,me); S.collection.objects.link(o); o.parent=raiz
    m=o.modifiers.new('e','EDGE_SPLIT'); m.split_angle=math.radians(35); return o
def hexa(r):  # radio de un hexágono de esquinas apenas redondeadas; r es la distancia al lado
    return lambda t: min(r/math.cos((t+math.pi/6)%(math.pi/3)-math.pi/6), r*1.125)
esc=lambda a,b,x: sm((x-a)/(b-a))
LARGO=1.45
def cuerpo(z,t):
    h=(z+LARGO)/LARGO
    nucleo=.105+.135*min(1,h*1.25)**.75; ext=.185+.112*min(1,h*1.7)**.7
    # punta redondeada
    if h<.10: q=math.sqrt(max(0,1-((.10-h)/.10)**2)); nucleo*=q; ext=nucleo+(ext-nucleo)*q**1.5
    # rosca de filete ancho: flanco superior casi plano, inferior inclinado
    p=.118; x=(z/p-t/(2*math.pi))%1.
    d=esc(.10,.52,x)*(1-esc(.70,.86,x))
    # micro-rosca cerca del cuello
    if h>.76:
        k=esc(.76,.80,h); p2=.036; x2=(z/p2-t/(2*math.pi))%1.; m=.268+.017*(.5-.5*math.cos(2*math.pi*x2)); r=nucleo+(ext-nucleo)*d; r=r*(1-k)+m*k
    else: r=nucleo+(ext-nucleo)*d
    # tres canales de corte en la punta
    c=(1-esc(.20,.40,h))*max(0,math.cos(1.5*(t-1.2*h)))**10
    return r*(1-.40*c)
ZC=-.115
F=[(lambda t,z=-LARGO+(LARGO+ZC)*i/760: (cuerpo(z,t),z)) for i in range(761)]
F+=[(lambda t,r=r,z=z:(r,z)) for r,z in((.278,ZC+.004),(.290,ZC+.014),(.290,-.020),(.286,-.006),(.274,0),(.222,0),(.214,-.010))]
F+=[(lambda t,z=z:(hexa(.158)(t),z)) for z in(-.045,-.05,-.30)]
T=torneado('tornillo',F)
# pilar: encastre hexagonal, perfil que se abre hacia la encía, hombro y muñón con una cara plana
def munon(z):
    def g(t):
        r=.218-.055*(z-.17)/.50; r-=.0035*(.5-.5*math.cos(2*math.pi*(z-.17)/.055)); return min(r,(.158-.02*(z-.17))/max(.05,math.cos(t+1.9))),z
    return g
P=[(lambda t,z=z,q=q:(hexa(.150)(t)*q,z)) for z,q in((-.25,.90),(-.235,1),(-.012,1))]
P+=[(lambda t,r=r,z=z:(r,z)) for r,z in((.212,-.004),(.226,.004))]
P+=[(lambda t,u=i/24:(.226+.108*(u*u*(3-2*u)),.004+.125*u)) for i in range(1,25)]
P+=[(lambda t,r=r,z=z:(r,z)) for r,z in((.338,.137),(.337,.150),(.328,.158),(.250,.162),(.232,.168))]
P+=[munon(.17+.47*i/110) for i in range(111)]
P+=[(lambda t:(munon(.64)(t)[0]*.965,.652)),(lambda t:(.092,.652)),(lambda t:(.084,.640)),(lambda t:(.084,.46))]
A=torneado('pilar',P)
def metal(n,col,r0,r1,esc_,fuerza,estria=(1,1,1)):
    m,t,b=mat(n); L=t.links; b.inputs['Metallic'].default_value=1; b.inputs['Base Color'].default_value=(*col,1)
    co=nodo(t,'ShaderNodeTexCoord'); mp=nodo(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=estria; L.new(co.outputs['Object'],mp.inputs[0]); no=nodo(t,'ShaderNodeTexNoise',Scale=esc_,Detail=4.); L.new(mp.outputs[0],no.inputs['Vector'])
    mr=nodo(t,'ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=r0; mr.inputs['To Max'].default_value=r1; L.new(no.outputs[0],mr.inputs['Value']); L.new(mr.outputs[0],b.inputs['Roughness'])
    bu=nodo(t,'ShaderNodeBump',Strength=fuerza,Distance=.004); L.new(no.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal']); return m
# titanio arenado en la rosca, pulido en el cuello; pilar dorado por nitruro de titanio
T.data.materials.append(metal('titanio',(.44,.455,.48),.28,.40,60,.35)); T.data.materials.append(metal('pulido',(.74,.76,.78),.12,.20,14,.05,(1,1,12)))
T.data.polygons.foreach_set('material_index',[0 if sum(T.data.vertices[k].co.z for k in p.vertices)/len(p.vertices)<ZC else 1 for p in T.data.polygons])
A.data.materials.append(metal('dorado',(.86,.62,.30),.13,.24,14,.06,(1,1,14)))
S.world.node_tree.nodes['Background'].inputs[1].default_value=.9
N=119
def pose(f):
    u=f/(N-1); j=sm(u/.55); k=sm((u-.38)/.5)
    raiz.rotation_euler=(0,0,math.radians(-30+150*u)); raiz.location=(0,0,.10)
    T.location.z=-.50*(1-j)+.02; T.rotation_euler.z=-math.radians(420)*(1-j)
    A.location.z=.02; E_.location.z=.03+.155+.66*(1-k)
    camara(9+7*k,9.2-1.5*k,0)
exec("S.render.engine='CYCLES'"+render.replace("{pre}","{pre}i"))
