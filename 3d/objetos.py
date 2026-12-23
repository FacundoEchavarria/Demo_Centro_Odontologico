# Objetos 3D de las cartas. Uso: blender -b muela.blend --python objetos.py -- CARPETA prueba|final nombre1,nombre2
# Después: blender -b --python a_webp.py -- CARPETA/o ../cuadros/objetos
import bpy, sys, math, numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; D=a[0]; modo=a[1]; nombres=a[2].split(',')
antes,desp=open(D+'/escena.py',encoding='utf8').read().split("N=179\n")
exec(antes)
render=desp.split("S.render.engine='CYCLES'")[1].split("if modo==")[0]
exec("S.render.engine='CYCLES'"+render)
S.world.node_tree.nodes['Background'].inputs[1].default_value=.7
def m(n,col,r=.35,metal=0,sss=0,coat=0,trans=0):
    x,t,b=mat(n); b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal
    b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.1,.05,.03); b.inputs['Coat Weight'].default_value=coat; b.inputs['Transmission Weight'].default_value=trans; return x
PETRO=m('petro',(.012,.09,.125),.42,coat=.2); TURQ=m('turq',(.16,.66,.60),.32,coat=.3); BLANCO=m('blanco',(.86,.88,.88),.45); CORAL=m('coral',(.85,.16,.10),.35,coat=.3)
METAL=m('metal',(.62,.66,.69),.2,metal=1); ESP=m('espejo',(.88,.93,.95),.03,metal=1); GOMA=m('goma',(.80,.30,.30),.3,sss=.4,coat=.5); OSCURO=m('oscuro',(.012,.016,.02),.25,coat=.5)
GOMA2=m('grip',(.010,.07,.10),.62); CERDA=m('cerda',(.90,.94,.94),.4,sss=.3); CERDA2=m('cerda2',(.10,.52,.50),.4,sss=.3); PAPEL=m('papel',(.90,.90,.87),.7); GRIS=m('gris',(.50,.58,.61),.6)
ACERO=m('acero',(.84,.86,.88),.34,metal=1); ESM_ARR=esmalte('diente',-.02,.86)   # dientes de la ortodoncia
grupo=[]
def reg(o,mt=None):
    if mt: o.data.materials.clear(); o.data.materials.append(mt)
    o.parent=raiz; grupo.append(o); return o
def caja(sx,sy,sz,loc,mt,r=.06,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(location=False,rotation=False)
    b=o.modifiers.new('b','BEVEL'); b.width=r; b.segments=8; bpy.ops.object.shade_smooth(); return reg(o,mt)
def cil(r,h,loc,mt,rot=(0,0,0),b=.01):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=loc,rotation=rot,vertices=96); o=bpy.context.object; x=o.modifiers.new('b','BEVEL'); x.width=b; x.segments=4; x.limit_method='ANGLE'; bpy.ops.object.shade_smooth(); return reg(o,mt)
def esf(r,loc,mt,esc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=48,ring_count=24); o=bpy.context.object; o.scale=esc; bpy.ops.object.shade_smooth(); return reg(o,mt)
def tubo(pts,r,mt,radios=None):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=8; c.use_fill_caps=True; s=c.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=min(4,len(pts)); c.resolution_u=24
    for i,p in enumerate(pts): s.points[i].co=(*p,1); s.points[i].radius=radios[i] if radios else 1
    o=bpy.data.objects.new('t',c); S.collection.objects.link(o); return reg(o,mt)
def muela(loc=(0,0,0),esc=1,rot=0):
    e=bpy.data.objects.new('m',None); S.collection.objects.link(e); e.parent=raiz; e.location=loc; e.scale=(esc,)*3; e.rotation_euler=(0,0,math.radians(rot)); grupo.append(e)
    for x in(E_,D_):
        c=x.copy(); S.collection.objects.link(c); c.parent=e; c.location=(0,0,0); c.hide_render=False; grupo.append(c)
    return e
import openvdb
def sdf(f,mt,lim=(-1.4,1.4,-1.1,1.1,-2.1,1.35),vx=.02):
    xs=np.arange(lim[0],lim[1],vx);ys=np.arange(lim[2],lim[3],vx);zs=np.arange(lim[4],lim[5],vx)
    X,Y,Z=np.meshgrid(xs,ys,zs,indexing='ij'); d=np.clip(f(X,Y,Z)/vx,-3,3).astype(np.float32)
    g=openvdb.FloatGrid(3.0); g.copyFromArray(d); g.transform=openvdb.createLinearTransform(vx); v,t,q=g.convertToPolygons(0.0); v=v+np.array([xs[0],ys[0],zs[0]])
    me=bpy.data.meshes.new('s'); me.from_pydata(v.tolist(),[],q[:,::-1].tolist()+t[:,::-1].tolist()); me.validate(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new('s',me); S.collection.objects.link(o)
    s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=6; return reg(o,mt)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def elip(X,Y,Z,c,r): k=np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2); return (k-1)*min(r)

def vacio():
    e=bpy.data.objects.new('v',None); S.collection.objects.link(e); e.parent=raiz; grupo.append(e); return e
def cerdas(tiras,mt):
    # Un solo objeto con miles de cerdas finas. tiras: (x, z, largo) de cada mechón; salen hacia -Y.
    rng=np.random.default_rng(4); v=[];f=[]; n=6
    for x,z,l in tiras:
        for k in range(34):
            a_=2.39996*k; q=.027*math.sqrt((k+.5)/34); bx,bz=q*math.cos(a_),q*math.sin(a_); r=.0036; ll=l*(1+rng.uniform(-.025,.025)); ap=1.22
            c0=len(v)
            for (cx,y,cz,rr) in((x+bx,0,z+bz,r),(x+bx*ap,-ll*.96,z+bz*ap,r),(x+bx*ap,-ll,z+bz*ap,r*.45)):
                for h in range(n): t=2*math.pi*h/n; v.append((cx+rr*math.cos(t),y,cz+rr*math.sin(t)))
            for q_ in range(2):
                for h in range(n): j=(h+1)%n; f.append((c0+q_*n+h,c0+q_*n+j,c0+(q_+1)*n+j,c0+(q_+1)*n+h))
            f.append(tuple(c0+2*n+h for h in range(n)))
    me=bpy.data.meshes.new('cerdas'); me.from_pydata(v,[],f); me.validate(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new('cerdas',me); S.collection.objects.link(o); return reg(o,mt)
def limpieza():
    muela((-.25,.1,-.05),.92,-28)
    e=vacio(); n=len(grupo)
    # mango y cabezal en una sola pieza, con cuello fino y lomo de goma
    def mango(X,Y,Z):
        an=np.interp(Z,[-1.7,-1.35,-.95,-.45,-.05,.28,.44,.58,1.06,1.2],[.125,.135,.125,.105,.070,.046,.075,.135,.135,.10]); al=np.interp(Z,[-1.7,-1.2,-.6,-.05,.28,.5,1.2],[.10,.115,.095,.062,.045,.050,.046])
        cy=.05*np.sin(np.clip((Z+1.3)/1.5,0,1)*np.pi); k=(np.abs(X/an)**2.6+np.abs((Y-cy)/al)**2.6)**(1/2.6); return smax((k-1)*np.minimum(an,al)*.9,np.hypot(X,np.maximum(Z-1.0,0))-.137+0*Z-10*np.clip(1.0-Z,0,1),.02)
    sdf(mango,TURQ,(-.2,.2,-.2,.24,-1.7,1.22),.0085)
    sdf(lambda X,Y,Z: smax(mango(X,Y,Z)-.012,np.maximum(np.abs(X)-.062*np.clip((-.28-Z)/.25,0,1)**.5,smax(np.abs(Z+.95)-.66,Y-.03,.02)),.012),GOMA2,(-.2,.2,-.22,.24,-1.7,-.2),.0085)
    filas=[(x,z) for z in np.linspace(.60,1.07,8) for x in(-.093,-.031,.031,.093) if math.hypot(x,max(z-1.0,0))<.125]
    e1=[(x,z,.235+.030*math.cos((z-.6)*26)) for x,z in filas]
    for mt,sel in((CERDA2,lambda x:abs(x)>.05),(CERDA,lambda x:abs(x)<.05)): o=cerdas([q for q in e1 if sel(q[0])],mt); o.location=(0,-.035,0)
    for o in grupo[n:]: o.parent=e
    e.location=(.80,-.52,-.18); e.rotation_euler=(math.radians(6),math.radians(-22),math.radians(-62)); camara(16,8.4)
def arreglo():
    t=muela((0,0,-.05),1,-35); esm,den=[c for c in t.children]
    pieza=ob['corona'].copy(); pieza.data=pieza.data.copy(); S.collection.objects.link(pieza); pieza.parent=t; pieza.location=(0,0,0); pieza.hide_render=False; grupo.append(pieza)
    for c in(esm,den): c.data=c.data.copy()
    bpy.ops.mesh.primitive_ico_sphere_add(radius=1,location=(0,0,0),subdivisions=6); b=bpy.context.object; b.parent=t; b.location=(-.34,-.36,.76); b.scale=(.40,.37,.43); b.rotation_euler=(.3,.2,0); b.hide_render=True; grupo.append(b)
    for o,op in((esm,'DIFFERENCE'),(den,'DIFFERENCE'),(pieza,'INTERSECT')): x=o.modifiers.new('c','BOOLEAN'); x.object=b; x.operation=op; x.solver='EXACT'
    # la pieza es de cerámica turquesa y brillante para que se distinga del diente
    pieza.data.materials.clear(); pieza.data.materials.append(TURQ)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(pieza.evaluated_get(dg)); pieza.modifiers.clear(); pieza.data=me
    x=pieza.modifiers.new('b','BEVEL'); x.width=.012; x.segments=3; x.limit_method='ANGLE'; x.angle_limit=math.radians(50)
    pieza.location=(-.19,-.23,.36); camara(26,7.4)
# Tres dientes sueltos, con raíz, unidos por brackets y arco. Perfiles del borde (t=0) al cuello (t=1).
PT=[0,.10,.28,.62,1,1.4]
PERFIL={'incisivo':([.90,.97,1,.93,.77,.66],[.055,.09,.15,.215,.235,.22]),'canino':([.60,.84,1,.95,.78,.66],[.09,.15,.22,.27,.265,.25]),'premolar':([.74,.93,1,.95,.80,.70],[.20,.265,.30,.305,.275,.26])}
FRENTE=[.170,.195,.220,.232,.205,.18]   # cuánto sobresale la cara de adelante
def diente(tipo,w,h,raiz_,s):
    # z=0 es el cuello: la corona va hacia arriba y la raíz hacia abajo, igual que en la muela
    e=vacio(); pa,pd=PERFIL[tipo]
    def cuello(X,Y): return .02+.075*np.clip(np.abs(X)/(w*.4),0,1.2)**2*1.0-.045
    def cor(X,Y,Z):
        t=np.clip(1-Z/h,0,1.4); tw=w*.503*np.interp(t,PT,pa); dep=np.interp(t,PT,pd); yy=Y-(dep-np.interp(t,PT,FRENTE)); u=X/(w*.5); q=h-Z
        lat=((np.abs(X/tw)**2.7+np.abs(yy/dep)**2.25)**(1/2.45)-1)*dep; f=(yy<0)*np.clip(1.05-t,0,1)
        if tipo=='incisivo': lat=lat+f*.012*np.exp(-((np.abs(u)-.34)/.13)**2); borde=.09*np.maximum(np.abs(u)-.45,0)**1.6+.025*np.clip(u*s,0,1)+.004*np.cos(u*9.4); k=.05
        elif tipo=='canino': lat=lat-f*.024*np.exp(-(u/.34)**2); borde=.17*np.sqrt(u*u+.02)*(1+.25*np.sign(u*s))-.024; k=.06
        else: lat=lat-f*.022*np.exp(-(u/.38)**2); vy=(yy+.02)/.2; borde=.10*np.sqrt(u*u+.03)-.017+.11*np.exp(-(vy/.30)**2)+.05*np.clip(yy,0,1); k=.08
        return smax(smax(lat,borde-q,k),cuello(X,Y)-Z,.03)
    def rai(X,Y,Z):
        t=np.clip(-Z/raiz_,-.3,1.3); n=w*.503*pa[4]-.012; cx=.07*s*np.clip(t,0,1.3)**2; dep=pd[4]-.012; cy=dep-FRENTE[4]+.012
        rx=n*np.interp(t,[-.3,0,.3,.65,.9,1,1.3],[1,1,.90,.66,.40,.27,.2]); ry=dep*np.interp(t,[-.3,0,.3,.65,.9,1,1.3],[1,1,.95,.72,.42,.27,.2])
        d=(np.sqrt(((X-cx)/rx)**2+((Y-cy*(1-.3*np.clip(t,0,1)))/ry)**2)-1)*np.minimum(rx,ry); return smax(smax(d,(t-.985)*raiz_,.07),Z-.10,.04)
    for fn,mt,z0,z1 in((cor,ESM_ARR,-.12,h+.1),(rai,D_.data.materials[0],-raiz_-.1,.16)):
        o=sdf(fn,mt,(-.42,.42,-.38,.48,z0,z1),.0085); o.parent=e
    return e
def soporte(x,y,z,g):
    # Bracket: base pegada al diente, cuerpo, cuatro aletas con la ranura del arco y la goma turquesa alrededor.
    e=vacio(); n=len(grupo)
    caja(.185,.03,.175,(0,-.196,0),ACERO,.014); caja(.118,.06,.125,(0,-.225,0),ACERO,.012)
    for sx in(-1,1):
        for sz in(-1,1): caja(.052,.030,.058,(sx*.040,-.268,sz*.052),ACERO,.013)
    bpy.ops.mesh.primitive_torus_add(major_radius=.077,minor_radius=.0155,location=(0,-.246,0),rotation=(math.pi/2,0,0),major_segments=64,minor_segments=16); o=bpy.context.object; bpy.ops.object.shade_smooth(); reg(o,TURQ)
    for o in grupo[n:]: o.parent=e
    e.location=(x,y,z); e.rotation_euler=(0,0,g); e.scale=(1.42,)*3; return e
def ortodoncia():
    zb=.40; puntos=[]
    # tipo, ancho, alto, largo de raíz, x, y, z, giro, inclinación
    for tipo,w,h,l,x,y,z,g,i in(('incisivo',.56,.84,1.12,-.60,.05,.02,-13,3),('canino',.58,.92,1.32,.0,-.05,.0,0,0),('premolar',.56,.76,1.10,.59,.06,-.01,14,-3)):
        e=diente(tipo,w,h,l,1 if x>=0 else -1); e.location=(x,y,z); e.rotation_euler=(0,math.radians(i),math.radians(g))
        b=soporte(0,-.035,zb-z,0); b.parent=e; a_=math.radians(g); puntos.append((x+math.sin(a_)*.395,y-math.cos(a_)*.395,zb))
    p0,p1,p2=puntos; ex=lambda p,q,k:tuple(p[i]+(p[i]-q[i])*k for i in range(3))
    izq=ex(p0,p1,.62); der=ex(p2,p1,.62); izq=(izq[0],izq[1]+.12,zb); der=(der[0],der[1]+.12,zb)
    xs=[p[0] for p in(izq,p0,p1,p2,der)]; c=np.polyfit(xs,[p[1] for p in(izq,p0,p1,p2,der)],4)
    tubo([(x,float(np.polyval(c,x)),zb) for x in np.linspace(xs[0],xs[-1],41)],.019,METAL)
    raiz.rotation_euler=(0,0,math.radians(-22)); raiz.location=(0,0,.20); camara(12,7.2)
def chicos():
    # la muela definitiva y, adelante, un diente de leche: más bajo, panzón y de raíces abiertas
    muela((-.42,.35,.12),1,-28)
    e=vacio(); e.location=(.70,-.45,-.46); e.scale=(.70,)*3; e.rotation_euler=(0,math.radians(5),math.radians(14))
    for n_ in('leche_corona','leche_raiz'): c=ob[n_].copy(); S.collection.objects.link(c); c.parent=e; c.hide_render=False; grupo.append(c)
    camara(16,8.8)
def burb(cx,cz,w,h,y,mt,lado,puntos):
    R=.27; B=.085; E=.17   # radio de las esquinas, canto redondeado y medio espesor
    def f(X,Y,Z):
        qx=np.abs(X-cx)-w/2+R; qz=np.abs(Z-cz)-h/2+R; p2=np.hypot(np.maximum(qx,0),np.maximum(qz,0))+np.minimum(np.maximum(qx,qz),0)-R
        t=np.clip((cz-h/2+.16-Z)/.44,0,1); xc=cx+lado*(w/2-.40)+lado*.20*t**1.4; cola=np.maximum(np.abs(X-xc)-.17*(1-t)**.8-.004,np.maximum(Z-(cz-h/2+.16),(cz-h/2-.27)-Z)); p2=smin(p2,cola,.10)
        a_=p2+B; c_=np.abs(Y-y)-E+B; return np.hypot(np.maximum(a_,0),np.maximum(c_,0))+np.minimum(np.maximum(a_,c_),0)-B
    sdf(f,mt,(-1.5,1.5,-.8,.6,-1.3,1.3),.0125)
    for i in range(3): esf(.088,(cx-.27+.27*i,y-E+.005,cz),puntos,(1,.55,1))
def charla():
    burb(-.28,.42,1.5,.86,.12,BLANCO,-1,PETRO); burb(.38,-.42,1.35,.78,-.38,TURQ,1,BLANCO); raiz.rotation_euler=(0,0,math.radians(-20)); camara(10,8.2)
def espejo():
    # El espejo está detrás de la muela y girado para reflejarla de verdad hacia la cámara.
    camara(12,8.6); T_=Vector((-.48,-.10,.42)); C=Vector((.50,.72,.78)); nor=((co.location-C).normalized()+(T_-C).normalized()).normalized()
    e=vacio(); n=len(grupo); r=.56
    cil(r,.085,(0,0,0),METAL,(math.pi/2,0,0),.035); cil(r-.045,.02,(0,-.038,0),ESP,(math.pi/2,0,0),.004)
    tubo([(0,.02,-r+.03),(0,.03,-r-.10),(0,.0,-r-.24),(0,0,-r-.52)],.034,METAL,[1.25,1,.95,1]); cil(.052,.09,(0,0,-r-.50),METAL,(0,0,0),.02); tubo([(0,0,-r-.52),(0,0,-r-.60),(0,0,-r-1.1),(0,0,-r-1.62)],.082,METAL,[.75,1,1,.92])
    for i in range(12): cil(.092,.022,(0,0,-r-.68-.042*i),GOMA2,(0,0,0),.009)
    for o in grupo[n:]: o.parent=e
    base=nor.to_track_quat('-Y','Z'); e.rotation_mode='QUATERNION'
    from mathutils import Quaternion
    e.rotation_quaternion=base@Quaternion((0,1,0),math.radians(-17)); e.location=C
    muela((-.52,-.12,-.10),.86,-28)
def plan():
    caja(1.45,.09,1.95,(0,0,0),PETRO,.09); h2=caja(1.24,.012,1.68,(.012,-.052,-.075),GRIS,.006,(0,math.radians(1.2),0)); caja(1.24,.016,1.68,(0,-.068,-.06),PAPEL,.007)
    caja(.62,.07,.15,(0,-.085,.90),METAL,.03); caja(.34,.09,.16,(0,-.06,.99),METAL,.04); cil(.045,.12,(0,-.06,1.02),PETRO,(math.pi/2,0,0),.006)
    caja(.50,.016,.085,(-.27,-.082,.62),PETRO,.007)
    for i,(z,l) in enumerate(((.33,.66),(-.04,.54),(-.41,.62))):
        cil(.118,.04,(-.40,-.088,z),TURQ if i<2 else CORAL,(math.pi/2,0,0),.014); caja(l,.016,.065,(-.18+l/2,-.082,z+.045),PETRO,.007); caja(l*.66,.016,.045,(-.18+l*.33,-.082,z-.065),GRIS,.006)
        c=tubo([(-.452,-.118,z+.004),(-.415,-.118,z-.040),(-.345,-.118,z+.046)],.0165,BLANCO); c.data.splines[0].order_u=2
    # lapicera apoyada sobre la hoja
    e=vacio(); n=len(grupo); tubo([(0,0,-.50),(0,0,.42)],.048,TURQ); cil(.050,.05,(0,0,-.30),METAL,(0,0,0),.008); cil(.050,.06,(0,0,.42),METAL,(0,0,0),.012)
    bpy.ops.mesh.primitive_cone_add(radius1=.012,radius2=.048,depth=.15,location=(0,0,-.575),vertices=64); bpy.ops.object.shade_smooth(); reg(bpy.context.object,METAL); caja(.022,.022,.36,(0,-.060,.26),METAL,.008)
    for o in grupo[n:]: o.parent=e
    e.location=(.50,-.135,-.42); e.rotation_euler=(0,math.radians(24),0)
    raiz.rotation_euler=(math.radians(-8),math.radians(5),math.radians(-24)); camara(8,8.2)
def busto(piel,pelo,ropa,estilo):
    luces_busto(); S.view_settings.exposure=.35   # los retratos conservan su luz original
    PI=m('piel',piel,.5,sss=.25); PE=m('pelo',pelo,.55); RO=m('ropa',ropa,.75); MA=m('barbijo',(.80,.88,.90),.8); GO=m('gorro',(.13,.50,.47),.75)
    cab=lambda X,Y,Z: smin(elip(X,Y,Z,(0,0,.45),(.40,.43,.45)),elip(X,Y,Z,(0,-.06,.18),(.30,.33,.33)),.18)
    tor=lambda X,Y,Z: smin(elip(X,Y,Z,(0,.06,-1.53),(1.0,.46,1.1)),np.sqrt(X**2+(Y-.05)**2)-.19+.0*Z+10*np.maximum(Z-.2,0)+0*Z,.24)
    V=lambda X,Y,Z: np.maximum(np.abs(X)*.88-(Z+.93)*.42,Y-.0)
    sdf(lambda X,Y,Z: smin(cab(X,Y,Z),np.maximum(tor(X,Y,Z),Z-.1),.05),PI)
    for s in(-1,1): esf(.09,(s*.40,.03,.36),PI,(.5,.8,1.2))
    sdf(lambda X,Y,Z: smax(smax(tor(X,Y,Z)-.035,-V(X,Y,Z),.02),Z+.40-.25*np.clip(Y,0,1),.03),RO)
    sdf(lambda X,Y,Z: smax(smax(cab(X,Y,Z)-.045,Z-(.36-.10*np.abs(X)/.4),.03),smax(Y-.06,-(Z+.13),.03),.03),MA)
    for z in(.10,.18,.26): pass
    for s in(-1,1):
        esf(.05,(s*.155,-.395,.47),OSCURO,(1,.55,1.25)); tubo([(s*.09,-.43,.622),(s*.16,-.425,.638),(s*.235,-.375,.600)],.018,PE)
    if estilo=='melena': 
        sdf(lambda X,Y,Z: smax(smin(cab(X,Y,Z)-.085,elip(X,Y,Z,(0,.20,.05),(.47,.30,.62)),.12),-np.maximum(np.maximum(Y+.10-.5*np.clip(np.abs(X)-.30,0,1),Z-(.74-.25*np.abs(X+.12))),-10),.05),PE)
    if estilo=='corto':
        sdf(lambda X,Y,Z: smax(cab(X,Y,Z)-.06-.05*np.clip(Z-.7,0,1)*2,-np.maximum(Z-(.72+.12*X),Y-.10),.05)+10*np.maximum(.22-Z,0),PE)
    if estilo=='gorro':
        sdf(lambda X,Y,Z: smax(cab(X,Y,Z)-.075,-(Z-(.66-.42*np.clip(Y+.1,0,.6))),.04),GO); sdf(lambda X,Y,Z: smax(cab(X,Y,Z)-.05,np.maximum(np.maximum(-Y+.14,Z-.55),.08-Z),.04),PE)
        for s in(-1,1):
            bpy.ops.mesh.primitive_torus_add(major_radius=.135,minor_radius=.016,location=(s*.165,-.455,.47),rotation=(math.pi/2,0,s*.22),major_segments=64); reg(bpy.context.object,OSCURO); bpy.ops.object.shade_smooth()
        tubo([(-.04,-.475,.49),(0,-.485,.505),(.04,-.475,.49)],.014,OSCURO)
    raiz.location=(0,0,.12); raiz.rotation_euler=(0,0,math.radians({'melena':18,'corto':-16,'gorro':12}[estilo])); camara(3,7,-.25)
def ana(): busto((.78,.50,.36),(.055,.022,.012),(.012,.10,.14),'melena')
def luis(): busto((.62,.36,.24),(.02,.014,.012),(.13,.50,.47),'corto')
def paz(): busto((.82,.56,.43),(.20,.08,.03),(.012,.10,.14),'gorro')
vidrio.default_value=0   # raíces opacas
for o in(E_,D_,P_): o.hide_render=True
r=520 if modo=='prueba' else 1000; S.cycles.samples=40 if modo=='prueba' else 128
S.render.resolution_x=S.render.resolution_y=r
assert not({'ana','luis','paz'}&set(nombres[:-1])) or set(nombres)<={'ana','luis','paz'}, 'Los retratos usan otra luz: hacerlos en una corrida aparte'
for n in nombres:
    raiz.rotation_euler=(0,0,0); raiz.location=(0,0,0); globals()[n](); S.render.filepath=f'{D}/o/{n}'; bpy.ops.render.render(write_still=True); print('CUADRO',n,flush=True)
    for o in grupo: o.hide_render=True
    grupo.clear()
