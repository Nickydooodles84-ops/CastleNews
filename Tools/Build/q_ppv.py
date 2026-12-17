# Query: post-process volumes' blendables and fog-related settings; fog component visibility.
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a,unreal.PostProcessVolume):
        s=a.settings; wb=s.get_editor_property('weighted_blendables').get_editor_property('array')
        log('%s unbound %s enabled %s blendables %s'%(a.get_actor_label(),a.get_editor_property('unbound'),a.get_editor_property('enabled'),[(b.get_editor_property('weight'),b.get_editor_property('object') and b.get_editor_property('object').get_path_name()) for b in wb]))
    if isinstance(a,(unreal.ExponentialHeightFog,unreal.LocalFogVolume)):
        for c in a.get_components_by_class(unreal.SceneComponent): log('%s %s visible %s hiddenGame %s'%(a.get_actor_label(),c.get_name(),c.get_editor_property('visible'),c.get_editor_property('hidden_in_game')))
