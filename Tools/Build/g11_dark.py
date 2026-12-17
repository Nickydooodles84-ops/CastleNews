# Darker night (user's request, 2026-12-16): no glowing zombie eyes, pitch black outside, shorter light reach everywhere, matte zombie helmet.
# ARGS: [radius scale] [exposure EV100 or auto] [bounce] (defaults 0.6, 1.5, 0.25; the scale applies to each light's original reach below, so re-running does not compound). Open L_Greybox_Slice first.
# Undoes g9_eyes (do not run it again) and the visible part of g7_sky (moon light, sky sphere) and g3_shafts (moonlit window shafts: no moon now).
S=float(ARGS[0]) if ARGS else 0.6; EV=ARGS[1] if len(ARGS)>1 else "1.5"; B=float(ARGS[2]) if len(ARGS)>2 else 0.25
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); P=unreal.MaterialProperty
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name()=='L_Greybox_Slice'
have={a.get_actor_label():a for a in EA.get_all_level_actors()}
SDS=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); L=unreal.SubobjectDataBlueprintFunctionLibrary
def handles(b):
    hs=SDS.k2_gather_subobject_data_for_blueprint(b); return hs,{str(L.get_variable_name(L.get_data(h))):h for h in hs}
# ---- 1. zombie eyes: remove the glow dots, wisps and face light ----------
z=load(G+'/AI/BP_Zombie_Shambler')
inf=BT._get_node_info; cg=BT.get_graph(z,'UserConstructionScript')   # it only attached the eye parts to their bones: keep just the entry node
for n in BT.find_nodes(cg):
    if 'FunctionEntry' not in n.get_class().get_name() and 'Entry' not in inf(n).type_id: BT.delete_node(n)
log('construction script nodes left %s'%[inf(n).type_id for n in BT.find_nodes(cg)])
hs,by=handles(z); gone=[]
for n in ('EyeGlowL','EyeGlowR','EyeWispL','EyeWispR','EyeLight'):
    if n in by:
        SDS.delete_subobject(hs[0],by[n],z); gone.append(n)
BT_inv(z); log('zombie eye parts removed %s, left %s'%(gone,[n for n in handles(z)[1] if n.startswith('Eye')]))
done(z)
# ---- 2. pitch black outside: moon, sky sphere, window shafts off --------
def off(a):
    for c in a.get_components_by_class(unreal.SceneComponent): c.set_editor_property('visible',False)
    a.set_editor_property('hidden',True)
    for c in a.get_components_by_class(unreal.LightComponentBase): c.set_editor_property('affects_world',False)
for n in ['DirectionalLight','SkyLight','SkySphere_Night']+[k for k in have if k.startswith('Shaft_')]:
    if n in have: off(have[n]); log('off %s'%n)
# ---- 3. shorter light reach: (original cm) x S, and less Lumen bounce (indirect lighting intensity B) ----
def reach(c,orig,what):
    c.set_editor_property('attenuation_radius',float(round(orig*S))); c.set_editor_property('indirect_lighting_intensity',B)
    log('%s r %d -> %d, bounce %.2f'%(what,orig,round(orig*S),B))
hb=load('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'); reach(comp(hb,unreal.PointLightComponent,'TorchLight'),1300,'TorchLight (hero)'); done(hb)
for path,cn,orig in ((G+'/Interact/BP_Sconce','SconceLight',300),(G+'/Interact/BP_Fireplace','FireLight',700),(G+'/Core/BP_Checkpoint','CandleLight',260)):
    b=load(path); reach(comp(b,unreal.PointLightComponent,cn),orig,b.get_name()); done(b)
# placed instances that override the Blueprint value (Fire_Kitchen was 800) and plain level lights
for k,a in sorted(have.items()):
    for c in a.get_components_by_class(unreal.PointLightComponent):
        r=c.get_editor_property('attenuation_radius')
        if k=='Fire_Kitchen' and c.get_name()=='FireLight': reach(c,800,k)
        elif k.startswith('PL_Brazier_'): reach(c,1400,k)
        elif k.startswith(('Fire_','Sconce_','Checkpoint_')):
            want={'FireLight':700,'SconceLight':300,'CandleLight':260}.get(c.get_name())
            if want and abs(r-round(want*S))>1: reach(c,want,k)
        c.set_editor_property('indirect_lighting_intensity',B)
# ---- exposure: locked (min = max), so the camera no longer brightens the dark or dims the torchlight ----
pp=have['PPV_NightExposure']; s=pp.settings
if EV=='auto': setprops(s,override_auto_exposure_min_brightness=True,auto_exposure_min_brightness=1.0,override_auto_exposure_max_brightness=True,auto_exposure_max_brightness=3.0)
else: setprops(s,override_auto_exposure_min_brightness=True,auto_exposure_min_brightness=float(EV),override_auto_exposure_max_brightness=True,auto_exposure_max_brightness=float(EV))
pp.settings=s; s=pp.settings; log('exposure EV100 %.2f-%.2f'%(s.auto_exposure_min_brightness,s.auto_exposure_max_brightness))
# ---- 4. zombie helmet: matte -------------------------------------------
# The imported material takes metallic from B and roughness from G of one packed texture. Tune with the HelmetMetal, HelmetRoughMin and
# HelmetSpecular parameters in the material; re-running leaves an already converted material alone.
m=load('/Game/Characters/Zombie/Meshes/Helmet'); orm=MEL.get_material_property_input_node(m,P.MP_ROUGHNESS)
def sp(n,v,y):
    e=MEL.create_material_expression(m,unreal.MaterialExpressionScalarParameter,-500,y); setprops(e,parameter_name=n,default_value=v); return e
if isinstance(orm,unreal.MaterialExpressionLinearInterpolate): log('helmet already matte')
else:
    mu=MEL.create_material_expression(m,unreal.MaterialExpressionMultiply,-200,300)
    MEL.connect_material_expressions(orm,'B',mu,'A'); MEL.connect_material_expressions(sp('HelmetMetal',0.1,350),'',mu,'B'); MEL.connect_material_property(mu,'',P.MP_METALLIC)
    lp=MEL.create_material_expression(m,unreal.MaterialExpressionLinearInterpolate,-200,450)
    MEL.connect_material_expressions(sp('HelmetRoughMin',0.7,450),'',lp,'A'); lp.set_editor_property('const_b',1.0); MEL.connect_material_expressions(orm,'G',lp,'Alpha')
    MEL.connect_material_property(lp,'',P.MP_ROUGHNESS)
    MEL.connect_material_property(sp('HelmetSpecular',0.25,600),'',P.MP_SPECULAR)
    MEL.recompile_material(m); log('helmet: metallic x0.1, roughness 0.7-1.0, specular 0.25; saved %s'%EAL.save_loaded_asset(m,False))
log('level saved %s'%unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
