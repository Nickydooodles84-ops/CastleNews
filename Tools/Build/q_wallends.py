# Read-only (editor world): light leaks at the joints where brick kit walls meet (ends, corners, towers). At every wall end, rays run
# diagonally through the joint between the four air quadrants around it (80 cm along the wall x 80 cm off it), swept sideways -8..+8 cm in
# 1 cm steps and at z 15, 60, 120, 200, 280, 360. A ray counts as a leak only if it hits nothing in BOTH directions (rays that start inside
# a mesh miss its back faces). Ends sharing a spot are tested once.
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V = unreal.Vector; SL = unreal.SystemLibrary; TQ = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
K = ('SM_Wall_4m', 'SM_Wall_Door_4m', 'SM_Wall_Window_4m', 'SM_Wall_Lancet_4m')
ZS = (15, 60, 120, 200, 280, 360)
hit = lambda a, b: bool(SL.line_trace_single(w, a, b, TQ, True, [], unreal.DrawDebugTrace.NONE, True))
seen = set(); rows = []; ends = 0; rays = 0
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if not isinstance(a, unreal.StaticMeshActor): continue
    m = a.static_mesh_component.static_mesh
    if not m or m.get_name() not in K: continue
    t = a.get_actor_transform(); d = t.transform_direction(V(1, 0, 0)); n = t.transform_direction(V(0, 1, 0))
    for side, lx in (('start', 0), ('end', 400)):
        p = t.transform_location(V(lx, 0, 0)); key = (round(p.x / 10), round(p.y / 10), round(p.z / 10))
        if key in seen: continue
        seen.add(key); ends += 1; leaks = []
        for z in ZS:
            for (s1, s2) in ((1, 1), (1, -1)):
                diag = d * s1 + n * s2; perp = d * s1 - n * s2; perp = perp * (1.0 / perp.length())
                for o in range(-8, 9):
                    A = p + diag * 80 + perp * o + V(0, 0, z); B = p - diag * 80 + perp * o + V(0, 0, z); rays += 1
                    if not hit(A, B) and not hit(B, A): leaks.append((z, s2, o))
        if leaks: rows.append((len(leaks), a.get_actor_label(), side, p, sorted({z for z, _, _ in leaks})))
log('%d joints, %d rays, %d joints leak' % (ends, rays, len(rows)))
for c, l, s, p, zz in sorted(rows, reverse=True)[:40]:
    log('  %-28s %-5s at (%5.0f %5.0f %5.0f): %3d open rays, at z %s' % (l[:28], s, p.x, p.y, p.z, c, zz))
