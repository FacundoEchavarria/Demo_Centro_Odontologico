# Objetos 3D de las cartas. Uso: blender -b muela.blend --python objetos.py -- CARPETA prueba|final nombre1,nombre2
# Después: blender -b --python a_webp.py -- CARPETA/o ../cuadros/objetos
import bpy, sys, math, numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; D=a[0]; modo=a[1]; nombres=a[2].split(',')
antes,desp=open(D+'/escena.py',encoding='utf8').read().split("N=90\n")
exec(antes)
render=desp.split("S.render.engine='CYCLES'")[1].split("if modo==")[0]
exec("S.render.engine='CYCLES'"+render.replace("'PNG' if modo=='prueba' else 'WEBP'","'WEBP'"))
S.world.node_tree.nodes['Background'].inputs[1].default_value=.7
def m(n,col,r=.35,metal=0,sss=0,coat=0,trans=0):
    x,t,b=mat(n); b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal
    b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.1,.05,.03); b.inputs['Coat Weight'].default_value=coat; b.inputs['Transmission Weight'].default_value=trans; return x
PETRO=m('petro',(.012,.09,.125),.42,coat=.2); TURQ=m('turq',(.16,.66,.60),.32,coat=.3); BLANCO=m('blanco',(.86,.88,.88),.45); CORAL=m('coral',(.85,.16,.10),.35,coat=.3)
METAL=m('metal',(.62,.66,.69),.2,metal=1); ESP=m('espejo',(.88,.93,.95),.03,metal=1); GOMA=m('goma',(.80,.30,.30),.3,sss=.4,coat=.5); OSCURO=m('oscuro',(.012,.016,.02),.25,coat=.5)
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

def limpieza():
    muela((-.25,.1,-.05),.92,-28); 
    e=bpy.data.objects.new('cep',None); S.collection.objects.link(e); e.parent=raiz; grupo.append(e); n=len(grupo)
    tubo([(0,0,-1.5),(0,0,-.9),(0,.05,-.3),(0,0,.2),(0,0,.55)],.085,TURQ,[1.15,1.35,1,.55,.6]); caja(.2,.10,.52,(0,0,.78),TURQ,.05)
    for i in range(3):
        for j in range(7): cil(.026,.2,(-.055+.055*i,-.14,.58+.066*j),BLANCO if (j%3) else PETRO,(math.pi/2,0,0),.008)
    for o in grupo[n:]: o.parent=e
    e.location=(.72,-.55,-.1); e.rotation_euler=(math.radians(6),math.radians(-24),math.radians(-62)); camara(16,8.4)
def arreglo():
    t=muela((0,0,-.05),1,-35); esm=[c for c in t.children if c.data is E_.data][0]
    pieza=esm.copy(); pieza.data=esm.data.copy(); S.collection.objects.link(pieza); grupo.append(pieza); esm.data=esm.data.copy()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.40,location=(0,0,0),segments=64,ring_count=32); b=bpy.context.object; b.parent=t; b.location=(-.30,-.34,.72); b.hide_render=True; grupo.append(b)
    for o,op in((esm,'DIFFERENCE'),(pieza,'INTERSECT')): x=o.modifiers.new('c','BOOLEAN'); x.object=b; x.operation=op; x.solver='EXACT'
    pieza.data.materials.clear(); pieza.data.materials.append(TURQ)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(pieza.evaluated_get(dg)); pieza.modifiers.clear(); pieza.data=me; pieza.location=(-.16,-.20,.34); camara(26,7.4)
def arcada(A,B,anchos,arriba,z0):
    # Reparte los dientes a lo largo de una elipse. arriba=1: superior; -1: inferior.
    gs=np.radians(np.linspace(0,90,2000)); xs,ys=A*np.sin(gs),-B*np.cos(gs); L=np.concatenate([[0],np.cumsum(np.hypot(np.diff(xs),np.diff(ys)))])
    def en(l,r=0):
        g=float(np.interp(abs(l),L,gs))*(1 if l>=0 else -1); n=Vector((math.sin(g)/A,-math.cos(g)/B)).normalized(); return A*math.sin(g)+n.x*r,-B*math.cos(g)+n.y*r,math.atan2(n.x,-n.y)
    dientes=[]; l=0
    for k,(w,h) in enumerate(anchos):
        for s in(-1,1): dientes.append((s*(l+w/2),w,h,k,s))
        l+=w
    for c,w,h,k,s in dientes:
        x,y,g=en(c)
        def d(X,Y,Z):
            t=np.clip(Z/h,0,1.4); tw=w*.505*np.interp(t,[0,.22,.6,1,1.4],[.90,1,.95,.80,.62]); dep=np.interp(t,[0,.5,1,1.4],[.075,.15,.19,.17] if k<2 else [.12,.2,.22,.19])
            yy=Y-.05*(1-t)*-1-.02; lat=((np.abs(X/tw)**2.9+np.abs(yy/dep)**2.3)**(1/2.6)-1)*dep
            punta={2:.34,3:.22,4:.18}.get(k,.0)*np.abs(X)+ (.10*np.clip(X*s,0,1) if k<2 else 0)
            return smax(smax(lat,punta-Z,.09),Z-h*1.35,.05)
        o=sdf(d,E_.data.materials[0],(-.34,.34,-.34,.34,-.08,1.15),.012); o.location=(x,y,z0); o.rotation_euler=(0,0,g)
        if arriba<0: o.scale=(1,1,-1)
        zb=z0+arriba*h*.47; r=.150 if k<2 else .205
        for dr,mt,sx,sy,sz in((0,METAL,.17,.05,.16),(.045,METAL,.10,.06,.13)): X_,Y_,G=en(c,r+dr); caja(sx*.86,sy,sz*.86,(X_,Y_,zb),mt,.013,(0,0,G))
        for sx in(-1,1):
            for sz in(-1,1): X_,Y_,G=en(c+sx*.041,r+.085); caja(.047,.035,.047,(X_,Y_,zb+sz*.045),METAL,.013,(0,0,G))
        X_,Y_,G=en(c,r+.072); bpy.ops.mesh.primitive_torus_add(major_radius=.064,minor_radius=.014,location=(X_,Y_,zb),rotation=(math.pi/2,0,G),major_segments=48,minor_segments=12); reg(bpy.context.object,TURQ); bpy.ops.object.shade_smooth()
    hb=.47*sum(h for _,h in anchos)/len(anchos)
    tubo([(*en(q,.235 if abs(q)<sum(w for w,_ in anchos[:2]) else .28)[:2],z0+arriba*hb) for q in np.linspace(-l*.99,l*.99,41)],.014,METAL)
    # Encía: sigue la arcada y baja en punta entre diente y diente.
    cs=np.array(sorted((c,w,h) for c,w,h,_,_ in dientes)); bordes=np.array([c-w/2 for c,w,h in cs]+[l])
    def enc(X,Y,Z):
        g=np.arctan2(X/A,-Y/B); lg=np.interp(np.abs(g),gs,L)*np.sign(g); rad=np.hypot(X/A,Y/B)
        esc=np.hypot(A*np.sin(g),B*np.cos(g)); dr=(rad-1)*esc
        ix=np.clip(np.searchsorted(bordes,lg)-1,0,len(cs)-1); c,w,h=cs[ix,0],cs[ix,1],cs[ix,2]; u=np.clip(np.abs(lg-c)/(w/2),0,1)
        bajo=h*(1.02-.27*u**2.6); lomo=.04*np.cos(u*np.pi/2)*np.clip((h+.22-Z)/.25,0,1)
        esp=.215+lomo-.05*np.clip((bajo+.12-Z)/.12,0,1)
        return smax(smax(smax(np.abs(dr)-esp,bajo-Z,.06),Z-.98,.2),np.maximum(np.abs(lg)-l-.03,Y-.25),.12)
    o=sdf(enc,GOMA,(-1.75,1.75,-1.85,.4,.2,1.4),.018); o.location=(0,0,z0); o.scale=(1,1,arriba)
def ortodoncia():
    arcada(1.36,1.42,[(.43,.62),(.335,.56),(.37,.62),(.33,.52),(.33,.50)],1,.0)
    arcada(1.29,1.30,[(.27,.52),(.29,.52),(.335,.58),(.33,.50),(.33,.48)],-1,.045)
    raiz.rotation_euler=(math.radians(3),0,math.radians(-17)); camara(4,8.5,0)
def chicos():
    muela((-.42,.35,.12),1,-28); muela((.72,-.45,-.62),.5,18); camara(16,8.8)
def burb(cx,cz,w,h,y,mt,lado,puntos):
    f=lambda X,Y,Z:(lambda qx,qy,qz: np.sqrt(np.maximum(qx,0)**2+np.maximum(qy,0)**2+np.maximum(qz,0)**2)+np.minimum(np.maximum(np.maximum(qx,qy),qz),0)-.13)(np.abs(X-cx)-w/2+.13,np.abs(Y-y)-.17+.13,np.abs(Z-cz)-h/2+.13)
    def g(X,Y,Z):
        t=np.clip((cz-h/2+.1-Z)/.42,0,1); cola=np.sqrt((X-(cx+lado*(w/2-.33)+lado*t*.16))**2+(Y-y)**2)-.15*(1-t); cola=np.maximum(cola,np.maximum(Z-(cz-h/2+.15),(cz-h/2-.30)-Z)); return smin(f(X,Y,Z),cola,.06)
    sdf(g,mt,(-1.5,1.5,-.8,.6,-1.3,1.3))
    for i in range(3): esf(.085,(cx-.26+.26*i,y-.17,cz),puntos,(1,.5,1))
def charla():
    burb(-.28,.42,1.5,.86,.12,BLANCO,-1,PETRO); burb(.38,-.42,1.35,.78,-.38,TURQ,1,BLANCO); raiz.rotation_euler=(0,0,math.radians(-20)); camara(10,8.2)
def espejo():
    e=bpy.data.objects.new('e',None); S.collection.objects.link(e); e.parent=raiz; n=len(grupo)
    cil(.42,.07,(0,0,.78),METAL,(math.pi/2,0,0),.03); cil(.375,.02,(0,-.036,.78),ESP,(math.pi/2,0,0),.004); tubo([(0,0,.38),(0,.03,.2),(0,0,.0),(0,0,-.3)],.035,METAL); tubo([(0,0,-.25),(0,0,-.8),(0,0,-1.5)],.075,METAL)
    for i in range(9): cil(.084,.03,(0,0,-.55-.06*i),PETRO,(0,0,0),.01)
    for o in grupo[n:]: o.parent=e
    e.rotation_euler=(math.radians(-6),math.radians(24),math.radians(22)); e.location=(.42,-.55,.05)
    muela((-.45,.45,-.08),.88,-28); camara(12,8.6)
def plan():
    caja(1.45,.09,1.95,(0,0,0),PETRO,.08); caja(1.24,.03,1.66,(0,-.06,-.06),BLANCO,.03); caja(.56,.12,.2,(0,-.07,.93),METAL,.05); 
    for i,(z,l) in enumerate(((.44,.62),(.06,.5),(-.32,.58))):
        cil(.115,.04,(-.40,-.085,z),TURQ if i<2 else CORAL,(math.pi/2,0,0),.012); caja(l,.022,.075,(-.18+l/2,-.08,z+.05),PETRO,.01); caja(l*.66,.022,.05,(-.18+l*.33,-.08,z-.07),METAL,.008)
        tubo([(-.455,-.115,z),(-.415,-.115,z-.042),(-.34,-.115,z+.048)],.015,BLANCO)
    raiz.rotation_euler=(math.radians(-8),math.radians(5),math.radians(-24)); camara(8,8.2)
def busto(piel,pelo,ropa,estilo):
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
for o in(E_,D_,P_): o.hide_render=True
r=520 if modo=='prueba' else 1000; S.cycles.samples=40 if modo=='prueba' else 128
S.render.resolution_x=S.render.resolution_y=r; S.render.image_settings.quality=84
for n in nombres:
    raiz.rotation_euler=(0,0,0); raiz.location=(0,0,0); globals()[n](); S.render.filepath=f'{D}/o/{n}'; bpy.ops.render.render(write_still=True); print('CUADRO',n,flush=True)
    for o in grupo: o.hide_render=True
    grupo.clear()
