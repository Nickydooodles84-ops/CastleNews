# Read-only: bounds of actors whose label mentions courtyard / yard / corridor / hall (editor world).
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    l = a.get_actor_label()
    if any(k in l.lower() for k in ('courtyard', 'yard_floor', 'corridor', 'hall', 'ground')) and 'Throw' not in l and 'Apple' not in l:
        o, e = a.get_actor_bounds(False)
        log('%-34s center (%5.0f %5.0f %5.0f) half (%4.0f %4.0f %4.0f)' % (l[:34], o.x, o.y, o.z, e.x, e.y, e.z))
