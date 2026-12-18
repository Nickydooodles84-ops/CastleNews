# Read-only: is the navmesh there? Projects a few points (args: x,y,z ...) or a default upstairs set; also nav bounds volumes and build state.
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); N = unreal.NavigationSystemV1; V = unreal.Vector
pts = [tuple(float(c) for c in a.split(',')) for a in ARGS] or [(0, -1200, 820), (0, -1500, 820), (-400, -1150, 820), (-400, -850, 820), (-400, -700, 820), (0, -700, 820), (0, 0, 20), (0, 1800, -280), (0, -1400, -780)]
ns = unreal.NavigationSystemV1.get_navigation_system(w)
log('navigation being built: %s' % (N.is_navigation_being_built(w) if hasattr(N, 'is_navigation_being_built') else '?'))
for x, y, z in pts:
    p = N.project_point_to_navigation(w, V(x, y, z), None, None, V(60, 60, 300))
    log('(%5.0f %5.0f %4.0f) -> %s' % (x, y, z, ('(%.0f %.0f %.0f)' % (p.x, p.y, p.z)) if p is not None and (p.x or p.y or p.z) else 'NOT ON NAV'))
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.NavMeshBoundsVolume):
        o, e = a.get_actor_bounds(False); log('%s center (%.0f %.0f %.0f) half (%.0f %.0f %.0f)' % (a.get_actor_label(), o.x, o.y, o.z, e.x, e.y, e.z))
