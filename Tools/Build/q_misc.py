# Read-only: zombie sight/lose values, hero torch light and flame, the hero's anim blueprint, perception sight config, UDW actor and its dispatchers.
zd = unreal.get_default_object(load(G + '/AI/BP_Zombie_Shambler').generated_class())
log('ZOMBIE ' + ' '.join('%s=%s' % (k, zd.get_editor_property(k)) for k in ('SightMin', 'SightMax', 'LoseSightSeconds', 'AttackRange')))
cd = unreal.get_default_object(load(G + '/AI/BP_ShamblerController').generated_class())
for c in load(G + '/AI/BP_ShamblerController').generated_class().get_default_object().get_components_by_class(unreal.AIPerceptionComponent) if False else []: pass
hb = load('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'); h = unreal.get_default_object(hb.generated_class())
SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
for hd in SDS.k2_gather_subobject_data_for_blueprint(hb):
    o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(hd))
    if o is None: continue
    n = o.get_name()
    if isinstance(o, unreal.PointLightComponent) or 'Torch' in n or 'Flame' in n:
        x = {k: str(o.get_editor_property(k))[:70] for k in ('intensity', 'attenuation_radius', 'intensity_units', 'relative_location') if hasattr(o, k) or True for _ in [0] if _try(o, k)} if False else {}
        s = n + ' ' + o.get_class().get_name()
        for k in ('intensity', 'attenuation_radius', 'intensity_units', 'relative_location', 'relative_scale3d', 'asset', 'attach_socket_name'):
            try: s += ' %s=%s' % (k, str(o.get_editor_property(k))[:80])
            except Exception: pass
        log('HERO ' + s)
    if isinstance(o, unreal.SkeletalMeshComponent): log('MESH %s anim_class=%s mesh=%s' % (n, o.get_editor_property('anim_class'), o.get_editor_property('skeletal_mesh_asset') if hasattr(o, 'skeletal_mesh_asset') else ''))
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EA.get_all_level_actors():
    cn = a.get_class().get_name()
    if 'Ultra_Dynamic' in cn or 'UDW' in cn or 'UDS' in cn or 'Weather' in cn: log('LEVEL %s %s %s' % (a.get_actor_label(), cn, a.get_class().get_path_name()))
