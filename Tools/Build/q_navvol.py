# Read-only: NavMeshBoundsVolume extents in the open level.
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.NavMeshBoundsVolume):
        o, e = a.get_actor_bounds(False); log('%s min %s max %s' % (a.get_actor_label(), [round(v) for v in (o - e).to_tuple()], [round(v) for v in (o + e).to_tuple()]))
