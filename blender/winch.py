import bpy, math, random, sys
from mathutils import Vector, Matrix
random.seed(4); W,H,SMP=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); OUT=sys.argv[4]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def obj(name,me,mat=None,smooth=True,bevel=0,seg=3,sub=0):
    o=bpy.data.objects.new(name,me); col.objects.link(o)
    if mat: me.materials.append(mat)
    if smooth and hasattr(me,'polygons'):
        for p in me.polygons: p.use_smooth=True
    if bevel:
        m=o.modifiers.new('b','BEVEL'); m.width=bevel; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=math.radians(32); m.harden_normals=False
    if sub: m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=sub
    return o
def mesh(name,v,f): me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update(); return me
def lathe(name,prof,n=128,mod=None):
    v=[];f=[];m=len(prof)
    for i in range(n):
        a=2*math.pi*i/n
        for r,z in prof:
            rr=r+(mod(a,r,z) if mod else 0); v.append((rr*math.cos(a),rr*math.sin(a),z))
    for i in range(n):
        for j in range(m-1): a=i*m+j; b=((i+1)%n)*m+j; f.append((a,b,b+1,a+1))
    return mesh(name,v,f)
def cube(name,sx,sy,sz,mat,loc=(0,0,0),bevel=.002,seg=3,rot=(0,0,0)):
    x,y,z=sx/2,sy/2,sz/2; me=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); o=obj(name,me,mat,True,bevel,seg); o.location=loc; o.rotation_euler=rot; return o
def curve(name,pts,r,mat,res=12,cyc=False,uvs=True):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6; cu.resolution_u=res; cu.use_fill_caps=True
    s=cu.splines.new('NURBS'); s.points.add(len(pts)-1); s.order_u=4; s.use_endpoint_u=not cyc; s.use_cyclic_u=cyc
    for p,q in zip(s.points,pts): p.co=(*q,1)
    o=bpy.data.objects.new(name,cu); col.objects.link(o); cu.materials.append(mat); return o
# ---------- matières ----------
def mat(name): m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); return m,nt,b
def N(nt,t,**k):
    n=nt.nodes.new(t)
    for a,v in k.items():
        if a in n.inputs: n.inputs[a].default_value=v
        else: setattr(n,a,v)
    return n
def L(nt,a,b): nt.links.new(a,b)
def ramp(nt,stops):
    r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for x,(p,c) in zip(e,stops): x.position=p; x.color=(*c,1)
    return r
def bump(nt,b,h,st,d=.001,prev=None):
    n=N(nt,'ShaderNodeBump'); n.inputs['Strength'].default_value=st; n.inputs['Distance'].default_value=d; L(nt,h,n.inputs['Height'])
    if prev: L(nt,prev.outputs[0],n.inputs['Normal'])
    L(nt,n.outputs[0],b.inputs['Normal']); return n
def steel(name,rough=.16,brush=True,tint=(.80,.81,.82)):
    m,nt,b=mat(name); b.inputs['Metallic'].default_value=1; b.inputs['Base Color'].default_value=(*tint,1); tc=N(nt,'ShaderNodeTexCoord'); mp=N(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(3,3,420) if brush else (60,60,60); L(nt,tc.outputs['Object'],mp.inputs['Vector']); no=N(nt,'ShaderNodeTexNoise',Scale=3.,Detail=6.); L(nt,mp.outputs[0],no.inputs['Vector'])
    big=N(nt,'ShaderNodeTexNoise',Scale=26.,Detail=8.); L(nt,tc.outputs['Object'],big.inputs['Vector']); mr=N(nt,'ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.35; mr.inputs['From Max'].default_value=.75; mr.inputs['To Min'].default_value=rough*.6; mr.inputs['To Max'].default_value=rough*2.; L(nt,big.outputs[0],mr.inputs['Value']); L(nt,mr.outputs[0],b.inputs['Roughness']); bump(nt,b,no.outputs[0],.10 if brush else .04,.0004); return m
M_drum=steel('drum',.2); M_pol=steel('poli',.07,False); 
M_blk,nt,b=mat('nylon'); b.inputs['Base Color'].default_value=(.012,.013,.014,1); b.inputs['Roughness'].default_value=.42; tc=N(nt,'ShaderNodeTexCoord'); n=N(nt,'ShaderNodeTexNoise',Scale=900.,Detail=3.); L(nt,tc.outputs['Object'],n.inputs['Vector']); bump(nt,b,n.outputs[0],.12,.0004)
M_grip,nt,b=mat('grip'); b.inputs['Base Color'].default_value=(.018,.018,.02,1); b.inputs['Roughness'].default_value=.55; tc=N(nt,'ShaderNodeTexCoord'); n=N(nt,'ShaderNodeTexVoronoi',Scale=420.); L(nt,tc.outputs['Object'],n.inputs['Vector']); bump(nt,b,n.outputs[0],.35,.0006)
# gelcoat : brillant, légèrement jauni, poussière et sel
def gel(name,skid=False):
    m,nt,b=mat(name); tc=N(nt,'ShaderNodeTexCoord'); n=N(nt,'ShaderNodeTexNoise',Scale=5.,Detail=9.,Roughness=.62); L(nt,tc.outputs['Object'],n.inputs['Vector']); r=ramp(nt,[(.3,(.70,.69,.655)),(.62,(.83,.825,.80))]); L(nt,n.outputs[0],r.inputs[0]); L(nt,r.outputs[0],b.inputs['Base Color']); mr=N(nt,'ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=.42 if skid else .3; mr.inputs['To Max'].default_value=.6 if skid else .14; L(nt,n.outputs[0],mr.inputs['Value']); L(nt,mr.outputs[0],b.inputs['Roughness']); b.inputs['Coat Weight'].default_value=.0 if skid else .55; b.inputs['Coat Roughness'].default_value=.09
    if skid:
        mp=N(nt,'ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.pi/4); mp.inputs['Scale'].default_value=(150,150,150); L(nt,tc.outputs['Object'],mp.inputs['Vector']); sx=N(nt,'ShaderNodeSeparateXYZ'); L(nt,mp.outputs[0],sx.inputs[0]); out=[]
        for a in (0,1):
            f=N(nt,'ShaderNodeMath',operation='PINGPONG'); f.inputs[1].default_value=.5; L(nt,sx.outputs[a],f.inputs[0]); s=N(nt,'ShaderNodeMapRange'); s.interpolation_type='SMOOTHSTEP'; s.inputs['From Min'].default_value=.07; s.inputs['From Max'].default_value=.2; L(nt,f.outputs[0],s.inputs['Value']); out.append(s)
        mu=N(nt,'ShaderNodeMath',operation='MULTIPLY'); L(nt,out[0].outputs[0],mu.inputs[0]); L(nt,out[1].outputs[0],mu.inputs[1]); bump(nt,b,mu.outputs[0],.9,.0016)
    else:
        n2=N(nt,'ShaderNodeTexNoise',Scale=55.,Detail=2.); L(nt,tc.outputs['Object'],n2.inputs['Vector']); bump(nt,b,n2.outputs[0],.025,.002)
    return m
M_gel=gel('gelcoat'); M_skid=gel('antiderapant',True)
# teck argenté, veinage le long des lattes, variation par latte
M_teak,nt,b=mat('teck'); tc=N(nt,'ShaderNodeTexCoord'); oi=N(nt,'ShaderNodeObjectInfo'); ad=N(nt,'ShaderNodeVectorMath',operation='ADD'); cr=N(nt,'ShaderNodeCombineXYZ'); mu=N(nt,'ShaderNodeMath',operation='MULTIPLY'); mu.inputs[1].default_value=37.; L(nt,oi.outputs['Random'],mu.inputs[0]); [L(nt,mu.outputs[0],cr.inputs[i]) for i in range(3)]; L(nt,tc.outputs['Object'],ad.inputs[0]); L(nt,cr.outputs[0],ad.inputs[1]); mp=N(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(95,3.4,95); L(nt,ad.outputs[0],mp.inputs['Vector']); n=N(nt,'ShaderNodeTexNoise',Scale=1.,Detail=10.,Roughness=.68,Distortion=.35); L(nt,mp.outputs[0],n.inputs['Vector']); r=ramp(nt,[(.28,(.125,.066,.033)),(.47,(.30,.178,.092)),(.62,(.41,.262,.150)),(.8,(.50,.355,.225))]); L(nt,n.outputs[0],r.inputs[0]); hs=N(nt,'ShaderNodeHueSaturation'); L(nt,r.outputs[0],hs.inputs['Color']); mr=N(nt,'ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.72; mr.inputs['To Max'].default_value=1.18; L(nt,oi.outputs['Random'],mr.inputs['Value']); L(nt,mr.outputs[0],hs.inputs['Value']); hs.inputs['Saturation'].default_value=.82; L(nt,hs.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.62; mp2=N(nt,'ShaderNodeMapping'); mp2.inputs['Scale'].default_value=(520,9,520); L(nt,ad.outputs[0],mp2.inputs['Vector']); n3=N(nt,'ShaderNodeTexNoise',Scale=1.,Detail=5.); L(nt,mp2.outputs[0],n3.inputs['Vector']); bump(nt,b,n3.outputs[0],.42,.0009)
M_caulk,nt,b=mat('joint'); b.inputs['Base Color'].default_value=(.014,.014,.015,1); b.inputs['Roughness'].default_value=.6
# cordage tressé : âme rouge, traceur blanc
def ropem(name,base,flk,ulen):
    m,nt,b=mat(name); uv=N(nt,'ShaderNodeTexCoord'); sx=N(nt,'ShaderNodeSeparateXYZ'); L(nt,uv.outputs['UV'],sx.inputs[0]); nst=16.; res=[]
    for sg in (1,-1):
        a=N(nt,'ShaderNodeMath',operation='MULTIPLY'); a.inputs[1].default_value=ulen; L(nt,sx.outputs[0],a.inputs[0]); c=N(nt,'ShaderNodeMath',operation='MULTIPLY'); c.inputs[1].default_value=nst*sg; L(nt,sx.outputs[1],c.inputs[0]); d=N(nt,'ShaderNodeMath',operation='ADD'); L(nt,a.outputs[0],d.inputs[0]); L(nt,c.outputs[0],d.inputs[1]); p=N(nt,'ShaderNodeMath',operation='PINGPONG'); p.inputs[1].default_value=.5; L(nt,d.outputs[0],p.inputs[0]); res.append((d,p))
    mx=N(nt,'ShaderNodeMath',operation='MULTIPLY'); L(nt,res[0][1].outputs[0],mx.inputs[0]); L(nt,res[1][1].outputs[0],mx.inputs[1]); mg=N(nt,'ShaderNodeMath',operation='POWER'); mg.inputs[1].default_value=.5; L(nt,mx.outputs[0],mg.inputs[0]); bump(nt,b,mg.outputs[0],1.,.0022)
    md=N(nt,'ShaderNodeMath',operation='FLOORED_MODULO'); md.inputs[1].default_value=8.; L(nt,res[0][0].outputs[0],md.inputs[0]); lt=N(nt,'ShaderNodeMath',operation='LESS_THAN'); lt.inputs[1].default_value=1.; L(nt,md.outputs[0],lt.inputs[0]); mc=N(nt,'ShaderNodeMix',data_type='RGBA'); mc.inputs[6].default_value=(*base,1); mc.inputs[7].default_value=(*flk,1); L(nt,lt.outputs[0],mc.inputs[0]); dk=N(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); dk.inputs[0].default_value=1.; rr=ramp(nt,[(0.,(.25,.25,.25)),(.5,(1,1,1))]); L(nt,mg.outputs[0],rr.inputs[0]); L(nt,mc.outputs[2],dk.inputs[6]); L(nt,rr.outputs[0],dk.inputs[7]); L(nt,dk.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.78; b.inputs['Sheen Weight'].default_value=.35; return m
# ---------- hiloire, pont latéral, banc ----------
def prism(name,prof,y0,y1,mt,bv,sg=5):
    n=len(prof); v=[(x,y0,z) for x,z in prof]+[(x,y1,z) for x,z in prof]; f=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))]; me=mesh(name,v,f); o=obj(name,me,mt,True,bv,sg); return o
prism('hiloire',[(-.155,-.30),(.17,-.42),(.145,0),(-.125,0)],-1.6,3.2,M_gel,.03,8)
cube('skid',.17,2.7,.0022,M_skid,(.0,-.0+1.75,.0012),.0008)
cube('pontlat',.62,6,.02,M_gel,(-.50,1,-.235),.004); cube('skid2',.42,5.6,.003,M_skid,(-.43,1,-.2235),.001); prism('liston',[(-.86,-.25),(-.78,-.25),(-.785,-.17),(-.85,-.17)],-2,6,M_teak,.012,4)
for i in range(9):                                                             # banc en lattes
    x=.215+i*.052; cube('latte%d'%i,.0465,4.6,.018,M_teak,(x,1.0,-.395),.0016,2)
cube('fondbanc',.54,4.6,.012,M_caulk,(.42,1.0,-.3965),.0); cube('chant',.02,4.6,.09,M_gel,(.69,1.0,-.43),.006); cube('sole',1.4,4.6,.02,M_teak,(1.4,1.,-.80),.0)
# ---------- winch self-tailing ----------
rib=lambda a,r,z: (.0013*max(0,math.cos(a*30))**3 if .045<z<.108 and r<.066 else 0)
obj('embase',lathe('embase',[(0,0),(.094,0),(.0965,.003),(.0965,.0085),(.093,.0125),(.080,.016),(.0765,.021),(.0745,.028),(0,.028)]),M_pol)
obj('tambour',lathe('tambour',[(.03,.029),(.079,.029),(.0815,.0315),(.081,.035),(.074,.0405),(.066,.047),(.0625,.056),(.0615,.070),(.0618,.088),(.064,.100),(.0695,.109),(.0765,.114),(.0785,.117),(.077,.1195),(.05,.120)],240,rib),M_drum)
def jaw(z,s): return lathe('mach',[(.045,z),(.0835,z),(.0862,z+s*.0022),(.0855,z+s*.0052),(.066,z+s*.0098),(.045,z+s*.0105)],240,lambda a,r,zz:(.0011*max(0,math.cos(a*36))**2 if .05<r<.075 else 0))
obj('mb',jaw(.1215,1),M_drum); obj('mh',jaw(.1475,-1),M_drum)
obj('chapeau',lathe('chapeau',[(.045,.1475),(.0835,.1475),(.0852,.150),(.0846,.1555),(.078,.1615),(.060,.1655),(.034,.1672),(.0325,.1655),(.0325,.160),(0,.160)],200),M_pol)
obj('empreinte',lathe('emp',[(.0325,.1605),(.0315,.1618),(.0155,.1622),(.0146,.161),(.0146,.120),(0,.12)],16*8,lambda a,r,z:(.0028*math.cos(a*8) if r<.02 else 0)),M_pol)
for i in range(6): a=i/6*2*math.pi+.25; o=obj('vis',lathe('v',[(0,.0125+.002),(.0032,.0145),(.0052,.0135),(.0056,.0115)],32),M_pol); o.location=(.0868*math.cos(a),.0868*math.sin(a),0)
arm=cube('bras',.0125,.052,.0075,M_pol,(-.0375,-.072,.1345),.0022,4,(0,0,math.radians(-28)))
# manivelle
hd=bpy.data.objects.new('mani',None); col.objects.link(hd); hd.location=(0,0,.166); hd.rotation_euler=(0,0,math.radians(152)); 
def par(o): o.parent=hd; return o
pts=[(0,.0,.034,.023),(.03,.0005,.032,.022),(.08,.004,.026,.018),(.16,.010,.0235,.0155),(.215,.013,.026,.0155),(.245,.0135,.032,.016)]; v=[];f=[];K=20
for x,z,w,h in pts:
    for k in range(K): a=2*math.pi*k/K; c,s=math.cos(a),math.sin(a); e=.45; v.append((x,w/2*math.copysign(abs(c)**e,c),z+.004+h/2*math.copysign(abs(s)**e,s)))
for i in range(len(pts)-1):
    for k in range(K): a=i*K+k; b2=i*K+(k+1)%K; f.append((a,b2,b2+K,a+K))
f+=[tuple(range(K))[::-1],tuple(range((len(pts)-1)*K,len(pts)*K))]; par(obj('bras_m',mesh('bm',v,f),M_drum,True,.0012,2,2))
par(obj('moyeu',lathe('moy',[(0,-.01),(.0235,-.01),(.0245,-.008),(.0245,.017),(.022,.020),(0,.0205)],96),M_pol)); o=par(obj('levier',lathe('lev',[(0,.02),(.0135,.02),(.0145,.0225),(.0135,.0268),(0,.028)],64),M_blk))
g=par(obj('poignee',lathe('poi',[(0,.021),(.0205,.021),(.0225,.024),(.0215,.030),(.0178,.040),(.0165,.058),(.0172,.078),(.0190,.096),(.0208,.110),(.0205,.120),(.0165,.127),(.008,.1305),(0,.131)],96,lambda a,r,z:(.0006*math.cos(a*14) if .036<z<.104 else 0)),M_grip)); g.location=(.243,0,.0)
b1=par(obj('bague',lathe('bag',[(0,.0125),(.0195,.0125),(.0205,.0145),(.0205,.0195),(.0190,.0215),(0,.0215)],96),M_pol)); b1.location=(.243,0,0)
# ---------- écoute : arrivée tendue, trois tours, self-tailer, retour lové ----------
R=.0062; P=[]; a_in=math.radians(196); r0=.0625+R
lead=Vector((-.40,2.6,-.12)); st=Vector((r0*math.cos(a_in),r0*math.sin(a_in),.053))
for k in range(14): t=k/14; P.append(tuple(lead.lerp(st,t)))
n=3.35; ST=170
for k in range(ST+1): t=k/ST; a=a_in-(-1)*(-1)*0+ (2*math.pi*n*t); P.append(((r0+.0006)*math.cos(a),(r0+.0006)*math.sin(a),.053+t*n*.0133))
a_e=a_in+2*math.pi*n
for k in range(1,60): t=k/59; a=a_e+t*2*math.pi*.72; rr=r0+.0006+(.0715-r0)*min(1,t*4); zz=.053+n*.0133+(.1345-.053-n*.0133)*min(1,t*2.6); P.append((rr*math.cos(a),rr*math.sin(a),zz))
a=a_e+2*math.pi*.72; q=Vector((.0715*math.cos(a),.0715*math.sin(a),.1345)); tg=Vector((-math.sin(a),math.cos(a),0)); 
E=[q+tg*.05+Vector((0,0,-.003)),q+tg*.10+Vector((0,0,-.02)),Vector((.155,-.20,.03)),Vector((.21,-.24,-.12)),Vector((.25,-.22,-.30)),Vector((.30,-.14,-.374))]
P+= [tuple(e) for e in E]; cx,cy=.40,.12
for k in range(150): t=k/149; a=math.radians(235)+t*2*math.pi*4.6; rr=.098+.012*math.sin(a*1.37+1)+.010*math.sin(a*.6); P.append((cx+rr*1.25*math.cos(a),cy+rr*math.sin(a),-.3795+.0105*math.floor(t*4.6)*.75+.004*(1+math.sin(a*2.3))))
def plen(P): return sum((Vector(P[i+1])-Vector(P[i])).length for i in range(len(P)-1))
M_rope=ropem('ecoute',(.52,.028,.02),(.78,.75,.70),plen(P)/.0135); curve('ecoute',P,R,M_rope,4)
M_blue=ropem('bosse',(.03,.12,.36),(.75,.75,.74),5.5/.010); curve('bosse',[(-.60,-1.4,-.14),(-.60,1.4,-.14),(-.62,2.6,-.14),(-.66,4.1,-.14)],.0045,M_blue,8)
# filières et chandeliers
for y in (.55,2.45,4.3): o=obj('chand',lathe('ch',[(0,-.225),(.035,-.225),(.035,-.219),(.0155,-.212),(.0135,-.195),(.0125,-.19),(.0125,.375),(.0135,.378),(.012,.385),(0,.387)],64),M_pol); o.location=(-.71,y,0)
for z in (.365,.08): curve('fil',[(-.71,-2,z),(-.71,1,z-.004),(-.71,3,z),(-.71,6,z)],.0028,M_pol,4)
# ---------- mer ----------
me=bpy.data.meshes.new('mer'); sea=bpy.data.objects.new('mer',me); col.objects.link(sea); oc=sea.modifiers.new('o','OCEAN'); oc.geometry_mode='GENERATE'; oc.repeat_x=oc.repeat_y=7; oc.resolution=oc.viewport_resolution=13; oc.spatial_size=46; oc.wave_scale=.75; oc.wind_velocity=8.5; oc.choppiness=1.15; oc.wave_scale_min=.02; oc.wave_alignment=.35; oc.wave_direction=.6; oc.random_seed=3; oc.time=2.2; sea.location=(-150,-20,-1.55); sea.rotation_euler=(0,0,0)
M_sea,nt,b=mat('mer'); b.inputs['Base Color'].default_value=(.004,.030,.042,1); b.inputs['Roughness'].default_value=.045; b.inputs['IOR'].default_value=1.333; tc=N(nt,'ShaderNodeTexCoord'); n=N(nt,'ShaderNodeTexNoise',Scale=7.,Detail=9.,Roughness=.6); L(nt,tc.outputs['Object'],n.inputs['Vector']); bump(nt,b,n.outputs[0],.35,.035); me.materials.append(M_sea)
# ---------- lumière, caméra ----------
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; sk=N(nt,'ShaderNodeTexSky'); ty=[i.identifier for i in sk.bl_rna.properties['sky_type'].enum_items]; print('ciels',ty); sk.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in ty else ty[-1]; sk.sun_elevation=math.radians(27); sk.sun_rotation=math.radians(62); sk.sun_size=math.radians(.9); sk.sun_intensity=.55; bgn=next(n for n in nt.nodes if n.type=='BACKGROUND'); L(nt,sk.outputs[0],bgn.inputs[0]); bgn.inputs[1].default_value=.11
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); col.objects.link(cam); sc.camera=cam; cam.location=(.40,-.62,.50); tgt=Vector((-.05,.17,.035)); cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler(); cd.lens=30; cd.dof.use_dof=True; cd.dof.focus_distance=(Vector((0,0,.12))-cam.location).length; cd.dof.aperture_fstop=5.6
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SMP; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.03; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.cycles.max_bounces=7; sc.cycles.sample_clamp_indirect=6; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=float(sys.argv[5]) if len(sys.argv)>5 else 0; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=92; sc.render.filepath=OUT
bpy.ops.render.render(write_still=True)
