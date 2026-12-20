# Query (read-only, 20 Dec 2026): props and gameplay actors per room (for pickup placement), with bounds tops.
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ROOMS = {'Courtyard': (-1000, 1000, -1000, 1000, -50, 400), 'Throne': (-600, 600, -2200, -1000, 780, 1200), 'Gallery': (-600, 800, -1000, -600, 780, 1200),
         'Kitchen': (-2200, -1000, -600, 600, -50, 400), 'Chapel': (1000, 2200, -600, 600, -50, 400), 'Cellar': (-600, 600, 1000, 2200, -350, -50),
         'Dungeon': (-700, 1400, -2250, -640, -850, -400)}
SKIP = ('Wall', 'Floor', 'Crenel', 'Roof', 'Ceil', 'Lancet', 'Beam', 'Earth', 'Trim', 'Clerestory', 'Gallery_Arcade', 'Window', 'Stair', 'Buttress')
for a in EA.get_all_level_actors():
    l = a.get_actor_location(); lab = a.get_actor_label()
    if any(s in lab for s in SKIP) and isinstance(a, unreal.StaticMeshActor): continue
    if isinstance(a, (unreal.Light, unreal.TargetPoint)) or 'Ambience' in lab or 'Nav' in lab or 'Cam_' in lab: continue
    for r, (x0, x1, y0, y1, z0, z1) in ROOMS.items():
        if x0 <= l.x <= x1 and y0 <= l.y <= y1 and z0 <= l.z <= z1:
            o, e = a.get_actor_bounds(True)
            m = a.static_mesh_component.static_mesh.get_name() if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh else a.get_class().get_name()
            log('%s %s [%s] at (%.0f,%.0f,%.0f) box x%.0f..%.0f y%.0f..%.0f top %.0f' % (r, lab, m, l.x, l.y, l.z, o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z + e.z))
