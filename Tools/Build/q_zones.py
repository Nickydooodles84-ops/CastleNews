# Query: ambience zone boxes (world centre and extent) in the open level.
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label().startswith('Ambience_'):
        b = a.get_component_by_class(unreal.BoxComponent); log('%s centre %s extent %s' % (a.get_actor_label(), [round(x) for x in b.get_world_location().to_tuple()], [round(x) for x in b.get_scaled_box_extent().to_tuple()]))
