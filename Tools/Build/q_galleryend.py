# Read-only: is the gallery's north side sealed at its east end (Gallery_Wall_End, x 600..~980 at y -600) up to the NE tower?
# Rays across y -750 -> -450 every 20 cm in x at several heights; prints the first actor hit, or OPEN.
SL = unreal.SystemLibrary; V = unreal.Vector; w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); TQ = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
for z in (830, 900, 1000, 1100, 1180):
    row = []
    for x in range(560, 1141, 20):
        h = SL.line_trace_single(w, V(x, -750, z), V(x, -450, z), TQ, False, [], unreal.DrawDebugTrace.NONE, True)
        t = h.to_tuple() if h else None
        row.append('%d:%s' % (x, ((t[9].get_actor_label() if t[9] else '?') + '@%d' % round(t[4].y)) if t else 'OPEN'))
    log('z %d  %s' % (z, ' '.join(row)))
