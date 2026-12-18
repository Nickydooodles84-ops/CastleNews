# Read-only (editor world): how far it is from a wall end to the next solid thing along the wall's own line (the seam to a tower or wall),
# at several heights and across the wall's thickness. ARGS: wall labels; their 'end' (x 400) side unless label:start.
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V = unreal.Vector; SL = unreal.SystemLibrary; TQ = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
acts = {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
for arg in ARGS:
    lab, _, side = arg.partition(':'); a = acts[lab]; t = a.get_actor_transform(); st = side == 'start'
    x0, dx = (0.0, -1.0) if st else (400.0, 1.0)
    rows = []
    for z in (20, 120, 200, 280, 380):
        row = []
        for y in (-20, 0, 20):
            A = t.transform_location(V(x0 + dx * 1, y, z)); B = t.transform_location(V(x0 + dx * 300, y, z))
            h = SL.line_trace_single(w, A, B, TQ, True, [a], unreal.DrawDebugTrace.NONE, True)
            row.append('%3.0f %s' % ((h.to_tuple()[4] - A).length() + 1, (h.to_tuple()[9].get_actor_label()[:18] if h.to_tuple()[9] else '?')) if h else ' >300 none')
        rows.append('z%3d: %s' % (z, ' | '.join(row)))
    p = t.transform_location(V(x0, 0, 0))
    log('%s %s at (%.0f %.0f %.0f), gap to next solid along the wall line (y -20/0/+20 in the wall):' % (lab, 'start' if st else 'end', p.x, p.y, p.z))
    for r in rows: log('   ' + r)
