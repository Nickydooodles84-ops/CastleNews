# Query: every light in L_Greybox_Slice and every light component in a Blueprint, with intensity, radius and whether it is on; plus exposure.
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def desc(c):
    s='%s %.2f %s'%(type(c).__name__,c.get_editor_property('intensity'),str(c.get_editor_property('intensity_units')).split('.')[-1] if hasattr(c,'attenuation_radius') else 'lux')
    if hasattr(c,'attenuation_radius'): s+=' r=%d'%c.get_editor_property('attenuation_radius')
    if isinstance(c,unreal.SpotLightComponent): s+=' cone=%.0f'%c.get_editor_property('outer_cone_angle')
    return s+' vis=%s world=%s shadows=%s mob=%s'%(c.get_editor_property('visible'),c.get_editor_property('affects_world'),c.get_editor_property('cast_shadows'),str(c.get_editor_property('mobility')).split('.')[-1])
for a in EA.get_all_level_actors():
    for c in a.get_components_by_class(unreal.LightComponentBase):
        log('LVL %s [%s] %s/%s: %s hidden=%s'%(a.get_actor_label(),a.get_class().get_name(),a.get_folder_path(),c.get_name(),desc(c),a.is_hidden_ed()))
    if isinstance(a,unreal.PostProcessVolume):
        s=a.settings; log('PPV %s unbound=%s method=%s min=%s max=%s bias=%s'%(a.get_actor_label(),a.get_editor_property('unbound'),
            s.get_editor_property('auto_exposure_method') if s.get_editor_property('override_auto_exposure_method') else '-',
            s.get_editor_property('auto_exposure_min_brightness') if s.get_editor_property('override_auto_exposure_min_brightness') else '-',
            s.get_editor_property('auto_exposure_max_brightness') if s.get_editor_property('override_auto_exposure_max_brightness') else '-',
            s.get_editor_property('auto_exposure_bias') if s.get_editor_property('override_auto_exposure_bias') else '-'))
    if a.get_actor_label().startswith('SkySphere'): log('SKY %s hidden=%s'%(a.get_actor_label(),a.is_hidden_ed()))
AR=unreal.AssetRegistryHelpers.get_asset_registry()
for root in ('/Game/CastleNews','/Game/ThirdPerson','/Game/Characters'):
    for d in AR.get_assets_by_path(root,True):
        if str(d.asset_class_path.asset_name)!='Blueprint': continue
        b=d.get_asset(); gc=b.generated_class()
        if not gc: continue
        s=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); L=unreal.SubobjectDataBlueprintFunctionLibrary
        for h in s.k2_gather_subobject_data_for_blueprint(b):
            o=L.get_object_for_blueprint(L.get_data(h),b)
            if isinstance(o,unreal.LightComponentBase): log('BP %s/%s: %s'%(b.get_name(),o.get_name(),desc(o)))
