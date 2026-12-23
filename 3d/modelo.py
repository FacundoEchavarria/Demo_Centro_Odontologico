import bpy, numpy as np, sys, math, time
import openvdb
D=sys.argv[sys.argv.index('--')+1]
t0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
VX=.0085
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
def corona(off=0.,surcos=1.):
    ang=np.arctan2(Y,X)
    w=interp(Z,[-.4,-.05,.12,.4,.62,.85,1.1],[.36,.415,.475,.56,.55,.47,.42])
    p=2.75
    r=(np.abs(X/1.06)**p+np.abs(Y/.94)**p)**(1/p)
    # surcos verticales en las caras
    sv=np.clip((Z-.18)/.4,0,1)
    r=r+surcos*sv*(.032*G(X,0,.05,0,.055,1)*(np.abs(Y)>.2)+.02*G(0,Y,0,0,1,.05)*(np.abs(X)>.2))
    lat=r-(w-off)
    h=.60+.235*G(X,Y,-.27,.25,.20,.19)+.215*G(X,Y,.25,.26,.20,.18)+.225*G(X,Y,-.26,-.25,.21,.19)+.20*G(X,Y,.27,-.25,.20,.19)+.03*G(X,Y,.46,0,.1,.18)+.03*G(X,Y,-.47,0,.1,.18)
    gx=.075*np.exp(-((Y-.018*np.sin(9*X))/.035)**2)*(np.abs(X)<.36)
    gy=.06*np.exp(-((X-.03-.03*np.sin(7*Y))/.032)**2)*np.clip(1.15-np.abs(Y)/.5,0,1)
    gd=.028*(np.exp(-((np.abs(Y)-.9*np.abs(X+.28)-.03)/.024)**2)*(np.abs(Y)<.27)*(np.abs(X+.28)<.2)+np.exp(-((np.abs(Y)-.9*np.abs(X-.3)-.03)/.024)**2)*(np.abs(Y)<.27)*(np.abs(X-.3)<.2))
    h=h-surcos*(gx+gy+gd)-off*.9
    return smax(lat,(Z-h)*.8,.11)
def raices(off=0.,largo=1.32):
    t=np.clip(-Z/largo,0,1.2)
    out=None
    for s,l in((-1,1.0),(1,.94)):
        tt=np.clip(-Z/(largo*l),0,1.3)
        cx=s*(.215+.17*np.sin(np.clip(tt,0,1)*2.1))+.05*tt**2
        rx=interp(tt,[0,.25,.6,.85,1,1.3],[.235,.20,.155,.11,.065,.05])-off
        ry=interp(tt,[0,.25,.6,.85,1,1.3],[.37,.335,.25,.165,.075,.05])-off
        k=np.sqrt(((X-cx)/np.maximum(rx,.012))**2+(Y/np.maximum(ry,.012))**2)
        d=(k-1)*np.maximum(np.minimum(rx,ry),.012)
        d=d+.018*np.exp(-(Y/.09)**2)*(tt<1)*np.clip(tt*3,0,1)
        d=smax(d,(tt-.985)*largo*l,.07)
        out=d if out is None else smin(out,d,.05)
    # tronco
    p=2.6; r=(np.abs(X/1.06)**p+np.abs(Y/.94)**p)**(1/p)
    tr=smax(r-(interp(Z,[-.6,-.3,0,.05,.2],[.33,.385,.418,.40,.30])-off),-(Z+.30+.10*np.cos(np.clip(X*5,-3.1,3.1))*1.0),.10)
    out=smin(out,tr,.10)
    return smax(out,Z-.12,.05)
cej=.02+.055*np.cos(2*np.arctan2(Y,X))   # límite ondulado del esmalte
co=corona(); ra=raices()
gr=np.clip((Z-cej+.02)/.34,0,1)**.7
dent_c=smax(corona(off=.012+.095*gr,surcos=.35),-(Z+.12),.05)
dentina=smin(dent_c,ra,.05)
esm=smax(co,-(corona(off=.006+.095*gr,surcos=.35)),.012)
esm=smax(esm,-(Z-cej-.0),.03)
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
    print(nombre,len(v),len(q)); return o
# separar internos
E_=malla(esm,'esmalte'); D_=malla(dentina,'dentina',3); P_=malla(pu,'pulpa',3)
bpy.ops.wm.save_as_mainfile(filepath=D+'/muela.blend')
pr=bpy.context.preferences
bpy.ops.preferences.addon_enable(module='cycles')
c=pr.addons['cycles'].preferences
for k in('OPTIX','CUDA','HIP','ONEAPI'):
    try:
        c.compute_device_type=k; c.refresh_devices(); print('disp',k,[(x.name,x.type) for x in c.devices])
    except Exception as ex: print(k,'no')
print('listo',time.time()-t0)
