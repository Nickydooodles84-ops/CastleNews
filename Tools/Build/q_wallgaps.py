# Read-only (editor world): see-through gaps in the brick kit walls. For every placed SM_Wall_4m / _Door_ / _Window_ / _Lancet_ 4m, fires
# rays straight through the wall (local Y -70 -> +70) on a grid (x every STEP cm from 2 to 398, z every STEP cm from 2 to 398), skipping the
# designed openings. A ray that hits nothing is a hole: between bricks, under the wall (floor contact, z 2), at the ends (corners/towers).
# Args: [step] (default 20).
import collections
STEP = int(ARGS[0]) if ARGS else 20
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V = unreal.Vector; SL = unreal.SystemLibrary; TQ = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
OPEN = {'SM_Wall_Door_4m': [(95, 305, -1, 285)], 'SM_Wall_Window_4m': [(155, 245, 75, 285)], 'SM_Wall_Lancet_4m': [(155, 245, 75, 355)], 'SM_Wall_4m': []}
xs = [2] + list(range(STEP, 400, STEP)) + [398]; zs = [2] + list(range(STEP, 400, STEP)) + [398]
tot = 0; walls = 0; holes = collections.defaultdict(list)
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if not isinstance(a, unreal.StaticMeshActor): continue
    m = a.static_mesh_component.static_mesh; n = m.get_name() if m else ''
    if n not in OPEN: continue
    walls += 1; t = a.get_actor_transform()
    for x in xs:
        for z in zs:
            if any(x0 <= x <= x1 and z0 <= z <= z1 for x0, x1, z0, z1 in OPEN[n]): continue
            tot += 1
            if not SL.line_trace_single(w, t.transform_location(V(x, -70, z)), t.transform_location(V(x, 70, z)), TQ, True, [], unreal.DrawDebugTrace.NONE, True):
                holes[a.get_actor_label()].append((x, z))
log('%d brick walls, %d rays, %d walls with holes, %d open rays' % (walls, tot, len(holes), sum(len(v) for v in holes.values())))
for k, v in sorted(holes.items(), key=lambda kv: -len(kv[1]))[:40]:
    zs_ = sorted({z for _, z in v}); xs_ = sorted({x for x, _ in v})
    log('  %-28s %3d holes  x %s  z %s' % (k[:28], len(v), xs_[:12], zs_[:12]))
