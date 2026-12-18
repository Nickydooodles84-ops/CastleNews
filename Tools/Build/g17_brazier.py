# BP_Brazier: one drag-and-drop throne room brazier (bowl, fire, light, crackle, torch relight). Child of BP_Fireplace, so the
# torch relight, the "Light torch" prompt and lighting throwables within FireReach all work on it. Values copied from the throne
# room set (Prop_Brazier_xx + FX_Brazier_xx + PL_Brazier_xx after g11_dark). Safe to re-run. ARG 'test' spawns one, logs it, deletes it.
I=G+'/Interact/'; V=unreal.Vector
b=bp(I+'BP_Brazier',I+'BP_Fireplace'); BEL.compile_blueprint(b)
setprops(comp(b,unreal.StaticMeshComponent,'Bowl'),visible=True,static_mesh=load(G+'/Greybox/Props/SM_Prop_Brazier_00'))
bw=comp(b,unreal.StaticMeshComponent,'Bowl'); bw.set_collision_profile_name('BlockAll'); bw.set_editor_property('can_ever_affect_navigation',True)
setprops(comp(b,unreal.NiagaraComponent,'Fire'),visible=True,auto_activate=True,relative_location=V(0,0,118),relative_scale3d=V(2.2,2.2,1.6))
setprops(comp(b,unreal.NiagaraComponent,'Embers'),visible=False,auto_activate=False)   # the throne room braziers have none
setprops(comp(b,unreal.PointLightComponent,'FireLight'),visible=True,relative_location=V(0,0,150),intensity_units=unreal.LightUnits.LUMENS,intensity=1500.0,attenuation_radius=840.0,light_color=unreal.Color(r=255,g=140,b=61,a=255),cast_shadows=True,source_radius=15.0)
setprops(comp(b,unreal.StaticMeshComponent,'Glint'),relative_location=V(0,0,160))
done(b)
if 'test' in ARGS:
    EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); a=EA.spawn_actor_from_class(b.generated_class(),V(0,0,-5000))
    for c in a.get_components_by_class(unreal.SceneComponent):
        s='%s vis=%s rel=%s'%(c.get_name(),c.get_editor_property('visible'),[round(x) for x in c.get_editor_property('relative_location').to_tuple()])
        if isinstance(c,unreal.PointLightComponent): s+=' int=%.0f rad=%.0f src=%.0f'%(c.intensity,c.attenuation_radius,c.source_radius)
        if isinstance(c,unreal.NiagaraComponent): s+=' auto=%s scale=%s'%(c.get_editor_property('auto_activate'),c.get_editor_property('relative_scale3d').to_tuple())
        if isinstance(c,unreal.StaticMeshComponent): s+=' mesh=%s coll=%s'%(c.static_mesh.get_name() if c.static_mesh else None,c.get_collision_profile_name())
        log('  '+s)
    log('is a BP_Fireplace: %s, prompt "%s"'%(unreal.MathLibrary.class_is_child_of(a.get_class(),load(I+'BP_Fireplace').generated_class()),a.get_editor_property('Prompt')))
    EA.destroy_actor(a)
    # BP_Fireplace itself must be unchanged (chapel, cellar and kitchen use its defaults)
    p=EA.spawn_actor_from_class(load(I+'BP_Fireplace').generated_class(),V(0,0,-5000)); l=p.get_component_by_class(unreal.PointLightComponent)
    log('BP_Fireplace: light %.0f lm radius %.0f, bowl visible %s'%(l.intensity,l.attenuation_radius,[c for c in p.get_components_by_class(unreal.StaticMeshComponent) if c.get_name()=='Bowl'][0].get_editor_property('visible'))); EA.destroy_actor(p)
