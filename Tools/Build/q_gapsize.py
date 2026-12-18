# Read-only: fine profile of see-through gaps in one placed wall (args: label [x] [z]): open spans along z at local x, and along x at local z
# (1 cm steps), and a 4 cm grid count over the whole wall excluding openings.
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V = unreal.Vector; SL = unreal.SystemLibrary; TQ = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
lab = ARGS[0] if ARGS else 'SM_Wall_4m_000'; X = int(ARGS[1]) if len(ARGS) > 1 else 40; Z = int(ARGS[2]) if len(ARGS) > 2 else 150
a = [x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label() == lab][0]; t = a.get_actor_transform()
op = lambda x, z: not SL.line_trace_single(w, t.transform_location(V(x, -70, z)), t.transform_location(V(x, 70, z)), TQ, True, [], unreal.DrawDebugTrace.NONE, True)
def spans(vals, f):
    out = []; cur = None
    for v in vals:
        if f(v): cur = [v, v] if cur is None else [cur[0], v]
        elif cur: out.append(tuple(cur)); cur = None
    if cur: out.append(tuple(cur))
    return out
log('%s (%s) open spans along z at x=%d: %s' % (lab, a.static_mesh_component.static_mesh.get_name(), X, spans(range(-2, 402), lambda z: op(X, z))))
log('open spans along x at z=%d: %s' % (Z, spans(range(-2, 402), lambda x: op(x, Z))))
n = o = 0
for x in range(1, 400, 4):
    for z in range(1, 400, 4):
        n += 1; o += op(x, z)
log('4 cm grid: %d of %d rays open (%.1f%%)' % (o, n, 100.0 * o / n))
