# Read-only: what an upward Visibility trace hits from a few courtyard / indoor points (editor world).
w = unreal.EditorLevelLibrary.get_editor_world()
for x, y, z in ((450, -250, 220), (0, 0, 220), (-400, 400, 220), (-1300, 0, 220), (0, -1450, 1020)):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, z), unreal.Vector(x, y, z + 3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    if h:
        t = h.to_tuple(); a = t[9] if len(t) > 9 else None; c = t[10] if len(t) > 10 else None
        log('(%d %d %d) hit %s / %s at z %.0f' % (x, y, z, a.get_actor_label() if a else a, c.get_name() if c else c, t[4].z))
    else: log('(%d %d %d) open sky' % (x, y, z))
