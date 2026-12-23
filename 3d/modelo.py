import bpy, numpy as np, sys, math, time
import openvdb
D=sys.argv[sys.argv.index('--')+1]
t0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
VX=.0072
xs=np.arange(-.85,.85,VX,dtype=np.float32); ys=np.arange(-.8,.8,VX,dtype=np.float32); zs=np.arange(-1.55,1.15,VX,dtype=np.float32)
X,Y,Z=np.meshgrid(xs,ys,zs,indexing='ij')
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def interp(z,p,v):
    # suave (Catmull/PCHIP simple por muestreo fino y filtro)
    zz=np.linspace(p[0],p[-1],600); vv=np.interp(zz,p,v); k=np.hanning(61);k/=k.sum()
    vv=np.convolve(np.pad(vv,30,mode='edge'),k,'valid'); return np.interp(z,zz,vv).astype(np.float32)
G=lambda x,y,cx,cy,sx,sy: np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)
# Muela inferior: cinco cúspides (tres del lado de la mejilla, dos del lado de la lengua).
# Cada cúspide es un lóbulo; los surcos aparecen solos donde dos lóbulos se encuentran.
CUSP=[(-.30,-.25,.835),(.07,-.285,.815),(.37,-.13,.765),(-.26,.255,.875),(.20,.265,.855)]
def oclusal(surcos=1.,mapa=False):
    x,y=X[...,0],Y[...,0]; hs=[]
    for i,(cx,cy,H) in enumerate(CUSP):
        l=math.hypot(cx-.02,cy); ux,uy=(.02-cx)/l,-cy/l
        u=(x-cx)*ux+(y-cy)*uy; v=-(x-cx)*uy+(y-cy)*ux
        # cresta que baja hacia el centro, con dos surcos finos a los costados
        q=np.sqrt((u*.66)**2+(v*.86)**2+.075**2)-.075
        fino=.024*surcos*np.exp(-((np.abs(v)-.075-.16*np.clip(u,0,1)+.012*np.sin(22*u+i))/.022)**2)*np.clip(u/.10,0,1)*np.clip((.34-u)/.12,0,1)
        hs.append(H-q-fino)
    # rebordes de los extremos
    for cx,H in((-.47,.715),(.48,.69)): hs.append(H-(np.sqrt(((x-cx)*1.0)**2+(y*.42)**2+.06**2)-.06))
    hs=np.stack(hs); k=.022+.03*(1-surcos); m=hs.max(0); h=m+k*np.log(np.exp((hs-m)/k).sum(0))-k*.4
    o=np.sort(hs,0); d=o[-1]-o[-2]; centro=np.clip((.50-np.hypot(x,y*1.15))/.16,0,1)
    fis=np.exp(-(d/.026)**2)*centro
    if mapa: return fis
    h=h-surcos*(.062*fis+.03*np.exp(-(d/.09)**2)*centro)
    return h[...,None]
def contorno(off=0.,surcos=1.,cuello=.418):
    y=Y+.035*np.clip(Z-.25,0,1)
    w=interp(Z,[-.4,-.08,.08,.24,.42,.60,.80,1.1],[.36,cuello-.012,cuello+.035,.515,.555,.545,.49,.40])
    p=2.45; r=(np.abs(X/1.07)**p+np.abs(y/.93)**p)**(1/p)
    sv=np.clip((Z-.20)/.35,0,1); sv=sv*sv*(3-2*sv)
    fr=y<0
    sur=.036*np.exp(-((X+.125)/.05)**2)*fr+.026*np.exp(-((X-.245)/.045)**2)*fr+.036*np.exp(-((X+.03)/.055)**2)*(~fr)
    return r+surcos*sv*sur*np.clip((np.abs(y)-.15)/.12,0,1)-(w-off)
def corona(off=0.,surcos=1.,cuello=.418):
    return smax(contorno(off,surcos,cuello),(Z-(oclusal(surcos)-off*.9))*.8,.13)
def raices(off=0.,largo=1.32):
    out=None
    for s,l in((-1,1.0),(1,.94)):
        tt=np.clip(-Z/(largo*l),0,1.3)
        cx=s*(.215+.17*np.sin(np.clip(tt,0,1)*2.1))+.05*tt**2
        rx=interp(tt,[0,.25,.6,.85,1,1.3],[.225,.195,.145,.10,.058,.045])-off
        ry=interp(tt,[0,.25,.6,.85,1,1.3],[.37,.335,.245,.155,.07,.045])-off
        k=np.sqrt(((X-cx)/np.maximum(rx,.012))**2+(Y/np.maximum(ry,.012))**2)
        d=(k-1)*np.maximum(np.minimum(rx,ry),.012)
        d=d+.024*np.exp(-(Y/.085)**2)*(tt<1)*np.clip(tt*3,0,1)
        d=smax(d,(tt-.985)*largo*l,.07)
        out=d if out is None else smin(out,d,.05)
    p=2.45; r=(np.abs(X/1.07)**p+np.abs(Y/.93)**p)**(1/p)
    tr=smax(r-(interp(Z,[-.6,-.3,0,.1,.2],[.335,.378,.402,.425,.44])-off),-(Z+.30+.10*np.cos(np.clip(X*5,-3.1,3.1))*1.0),.10)
    out=smin(out,tr,.09)
    return smax(out,Z-.12,.05)
cej=.02+.055*np.cos(2*np.arctan2(Y,X))   # límite ondulado del esmalte
co=corona(); ra=raices(); SURCO=oclusal(1.,True)
gr=np.clip((Z-cej+.02)/.50,0,1); gr=gr*gr*(3-2*gr)
dent_c=smax(corona(off=.012+.095*gr,surcos=.35),-(Z+.12),.05)
dentina=smin(dent_c,ra,.05)
esm=smax(co,-(corona(off=.024+.080*gr,surcos=.35)),.012)
esm=smax(esm,-(Z-cej-.0),.016)
# corona maciza para el implante y para la pieza del arreglo: igual arriba, angosta en la base
maciza=smax(corona(cuello=.418)+.115*np.clip((.22-Z)/.22,0,1)**1.6,-(Z-.0),.035)
# pulpa: cámara con cuernos y conductos
def pulpa():
    hc=.30+.13*G(X,Y,-.17,.15,.07,.07)+.12*G(X,Y,.16,.15,.07,.07)+.13*G(X,Y,-.17,-.15,.07,.07)+.12*G(X,Y,.17,-.15,.07,.07)
    p=2.4;r=(np.abs(X/1.1)**p+np.abs(Y/.9)**p)**(1/p)
    cam=smax(smax(r-.245,(Z-hc)*.8,.05),-(Z+.10),.08)
    out=cam
    for s,l in((-1,1.0),(1,.94)):
        for sy in(-1,1):
            tt=np.clip(-Z/(1.32*l),-.1,1.2);tc=np.clip(tt,0,1)
            cx=s*(.20+.185*np.sin(tc*2.1))+.05*tc**2
            cy=sy*(.115*(1-tc**1.6))
            rad=.052*(1-tc)**.7+.012
            d=np.sqrt((X-cx)**2+(Y-cy)**2)-rad
            d=np.maximum(d,(tt-.97)*1.3);d=np.maximum(d,(Z-.02))
            out=smin(out,d,.045)
    return out
pu=pulpa()
def leche():
    # más bajo y panzón, cuello marcado y raíces finas y abiertas
    x,y=X[...,0],Y[...,0]; hs=[]
    for cx,cy,H in((-.21,-.18,.615),(.19,-.19,.60),(-.19,.18,.65),(.18,.18,.63)):
        l=math.hypot(cx,cy); u=-((x-cx)*cx+(y-cy)*cy)/l; v=((x-cx)*cy-(y-cy)*cx)/l
        hs.append(H-(np.sqrt((u*.52)**2+(v*.72)**2+.09**2)-.09))
    hs=np.stack(hs); m=hs.max(0); h=(m+.03*np.log(np.exp((hs-m)/.03).sum(0)))[...,None]
    w=interp(Z,[-.4,-.06,.04,.18,.34,.52,.8],[.30,.33,.40,.475,.465,.415,.35]); p=2.3
    cor=smax((np.abs(X/1.10)**p+np.abs(Y/.90)**p)**(1/p)-w,(Z-h)*.85,.13)
    out=None
    for s in(-1,1):
        tt=np.clip(-Z/1.02,0,1.3); cx=s*(.17+.34*np.sin(np.clip(tt,0,1)*1.75)-.05*tt**3)
        rx=interp(tt,[0,.25,.6,1,1.3],[.17,.125,.092,.045,.03]); ry=interp(tt,[0,.25,.6,1,1.3],[.27,.235,.165,.06,.03])
        d=(np.sqrt(((X-cx)/rx)**2+(Y/ry)**2)-1)*np.minimum(rx,ry)*.85; d=smax(d,(tt-.985)*1.02,.05); out=d if out is None else smin(out,d,.05)
    r=(np.abs(X/1.10)**p+np.abs(Y/.90)**p)**(1/p)
    out=smin(out,smax(r-.335,np.abs(Z+.05)-.10,.08),.08); out=smax(out,Z-.10,.04)
    c=.0+.03*np.cos(2*np.arctan2(Y,X)); return smax(cor,-(Z-c),.03),out
def malla(arr,nombre,suave=2):
    for _ in range(suave):
        for ax in range(3): arr=(np.roll(arr,1,ax)+2*arr+np.roll(arr,-1,ax))*.25
    arr=np.clip(arr/VX,-3,3).astype(np.float32)
    g=openvdb.FloatGrid(3.0); g.copyFromArray(arr); 
    g.transform=openvdb.createLinearTransform(VX)
    v,tri,q=g.convertToPolygons(0.0)
    v=v+np.array([xs[0],ys[0],zs[0]])
    me=bpy.data.meshes.new(nombre); q=q[:,::-1]; caras=q.tolist()+tri[:,::-1].tolist()
    me.from_pydata(v.tolist(),[],caras); me.validate(); me.update()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(nombre,me); bpy.context.scene.collection.objects.link(o)
    if nombre in('esmalte','corona'):
        # atributo "surco": marca el fondo de los surcos para darles un tono tostado
        ix=((v[:,0]-xs[0])/VX).round().astype(int).clip(0,len(xs)-1); iy=((v[:,1]-ys[0])/VX).round().astype(int).clip(0,len(ys)-1)
        val=SURCO[ix,iy]*np.clip((v[:,2]-.42)/.06,0,1); me.attributes.new('surco','FLOAT','POINT').data.foreach_set('value',val.astype(np.float32))
    print(nombre,len(v),len(q)); return o
# separar internos
E_=malla(esm,'esmalte'); D_=malla(dentina,'dentina',3); P_=malla(pu,'pulpa',3); malla(maciza,'corona')
lc,lr=leche(); malla(lc,'leche_corona'); malla(lr,'leche_raiz',3)
bpy.ops.wm.save_as_mainfile(filepath=D+'/muela.blend')
pr=bpy.context.preferences
bpy.ops.preferences.addon_enable(module='cycles')
c=pr.addons['cycles'].preferences
for k in('OPTIX','CUDA','HIP','ONEAPI'):
    try:
        c.compute_device_type=k; c.refresh_devices(); print('disp',k,[(x.name,x.type) for x in c.devices])
    except Exception as ex: print(k,'no')
print('listo',time.time()-t0)
