# Query: every Niagara component in the level (and Cascade particle components), grouped by asset, with owner class/label and scale.
# Also each Blueprint class that carries one (component templates). Used for the voxel-fire swap (g41).
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); by = {}
for a in EA.get_all_level_actors():
    for c in a.get_components_by_class(unreal.NiagaraComponent):
        s = c.get_asset(); k = s.get_path_name() if s else 'None'
        by.setdefault(k, []).append('%s (%s) %s scale %s' % (a.get_actor_label(), a.get_class().get_name(), c.get_name(), [round(x, 2) for x in c.get_editor_property('relative_scale3d').to_tuple()]))
    for c in a.get_components_by_class(unreal.ParticleSystemComponent):
        t = c.get_editor_property('template'); by.setdefault('CASCADE ' + (t.get_path_name() if t else 'None'), []).append(a.get_actor_label())
for k, v in sorted(by.items()):
    log('== %s  x%d' % (k, len(v)))
    for x in v: log('   ' + x)
level = unreal.EditorLevelLibrary.get_editor_world().get_name(); log('level ' + level)
