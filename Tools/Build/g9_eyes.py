# Zombie eyes: a small glowing green sphere on each eye bone (EyeGlowL/R, unlit M_ZombieEyeGlow), a wispy green trail from
# the same point (EyeWispL/R, NS_ZombieEyeWisp) and one faint green face light (EyeLight). Run after g8_zombie, with L_Greybox_Slice open. Re-runnable.
# The eye bones sit deep inside the box helmet, 3 cm apart; the painted eyes (the ZOMBIE_Eyes panel behind the slit) are 15 cm forward,
# 16 cm up and about 11 cm apart, so the glow and wisps are offset from the bones (found with `t_eyes es 90 130 scan p15_16_5`).
# SK_Zombie's own materials are left alone.
# ARGS: [forward cm] [up cm] [side cm] [glow size cm] [eye emissive] [light lumens] [light radius]  (default 15 16 5 1.4 8 3 60)
A=[float(a) for a in ARGS]+[None]*7; d=lambda i,v: v if A[i] is None else A[i]
FWD=d(0,15.0); UP=d(1,16.0); SIDE=d(2,5.0); SZ=d(3,1.4); EM=d(4,8.0); LM=d(5,3.0); LR=d(6,60.0)
ZD='/Game/Characters/Zombie'; Z=G+'/AI/BP_Zombie_Shambler'; V=unreal.Vector; GREEN=(0.25,4.0,0.6)
# ---- eye material (unlit, emissive only) -------------------------------
mp=ZD+'/Materials/M_ZombieEyeGlow'
m=load(mp) if EAL.does_asset_exist(mp) else new_asset(mp,unreal.Material,unreal.MaterialFactoryNew())
MEL.delete_all_material_expressions(m); P=unreal.MaterialProperty; m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
col=MEL.create_material_expression(m,unreal.MaterialExpressionVectorParameter,-600,200); setprops(col,parameter_name='GlowColor',default_value=unreal.LinearColor(*GREEN,1))
s=MEL.create_material_expression(m,unreal.MaterialExpressionScalarParameter,-600,350); setprops(s,parameter_name='Glow',default_value=EM)
mu=MEL.create_material_expression(m,unreal.MaterialExpressionMultiply,-300,250); MEL.connect_material_expressions(col,'',mu,'A'); MEL.connect_material_expressions(s,'',mu,'B')
MEL.connect_material_property(mu,'',P.MP_EMISSIVE_COLOR)
MEL.recompile_material(m); EAL.save_loaded_asset(m,False)
# undo the first version, which put this material on the eye panel slot
sk=load(ZD+'/Meshes/SK_Zombie'); mats=list(sk.materials); k=[str(x.material_slot_name) for x in mats].index('ZOMBIE_Eyes')
if mats[k].material_interface!=load(ZD+'/Meshes/ZOMBIE_Eyes'):
    mats[k].material_interface=load(ZD+'/Meshes/ZOMBIE_Eyes'); sk.set_editor_property('materials',mats); EAL.save_loaded_asset(sk,False)
log('eye panel slot %d = %s'%(k,sk.materials[k].material_interface.get_name()))
# ---- offset in front of each eye, in eye-bone space (from a placed zombie in its reference pose) ----
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); z=load(Z); zc=z.generated_class()
x=next((a for a in EA.get_all_level_actors() if a.get_class()==zc),None); TMP=x is None   # zombies are spawned at runtime now: measure on a temporary one
if TMP: x=EA.spawn_actor_from_class(zc,unreal.Vector(0,0,5000),unreal.Rotator())
me=x.get_component_by_class(unreal.SkeletalMeshComponent); W=unreal.RelativeTransformSpace.RTS_WORLD
fwd=x.get_actor_forward_vector(); OFF={'L':V(SIDE,FWD,UP),'R':V(-SIDE,FWD,UP)}   # eye bone space: +Y forward, +Z up, -X the zombie's right
wp={s:me.get_socket_transform('CC_Base_%s_Eye'%s,W).transform_location(OFF[s]) for s in 'LR'}
log('glow points %s cm apart, offset %s'%(round((wp['L']-wp['R']).length(),1),[round(v,1) for v in OFF['L'].to_tuple()]))
ht=me.get_socket_transform('CC_Base_Head',W); LOFF=ht.inverse_transform_location((wp['L']+wp['R'])*0.5+fwd*6.0)
if TMP: EA.destroy_actor(x)
# ---- components on BP_Zombie_Shambler ---------------------------------
ns=load(ZD+'/FX/NS_ZombieEyeWisp'); sph=load('/Engine/BasicShapes/Sphere')
for side in 'LR':
    c=comp(z,unreal.NiagaraComponent,'EyeWisp'+side,'Mesh'); setprops(c,asset=ns,relative_location=OFF[side],relative_rotation=unreal.Rotator(),auto_activate=True)
    g=comp(z,unreal.StaticMeshComponent,'EyeGlow'+side,'Mesh'); setprops(g,static_mesh=sph,relative_location=OFF[side],relative_scale3d=V(SZ/100,SZ/100,SZ/100),cast_shadow=False)
    g.set_material(0,m); g.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
l=comp(z,unreal.PointLightComponent,'EyeLight','Mesh'); setprops(l,relative_location=LOFF,intensity_units=unreal.LightUnits.LUMENS,intensity=LM,attenuation_radius=LR,
    light_color=unreal.Color(r=90,g=255,b=110,a=255),cast_shadows=False,source_radius=1.0)
att=lambda c,b:'(Transformation|AttachComponentToComponent :self $%s :Parent (Variables|Character|GetMesh) :SocketName "%s" :LocationRule "KeepRelative" :RotationRule "KeepRelative" :ScaleRule "KeepRelative")'%(c,b)
write(z,'UserConstructionScript','(fn ConstructionScript ()\n  '+'\n  '.join([att(n+s,'CC_Base_%s_Eye'%s) for s in 'LR' for n in ('EyeWisp','EyeGlow')]+[att('EyeLight','CC_Base_Head')])+')')
ok=done(z)
LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
for a in EA.get_all_level_actors():
    if a.get_class()!=zc: continue
    cs=[c for c in a.get_components_by_class(unreal.SceneComponent) if c.get_name().startswith('Eye')]
    log('%s %s'%(a.get_actor_label(),['%s@%s'%(c.get_name(),c.get_attach_socket_name()) for c in cs]))
log('level saved %s, all ok %s'%(LES.save_current_level(),ok))
