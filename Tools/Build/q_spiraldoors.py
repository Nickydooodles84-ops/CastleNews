# Read-only (editor world): the spiral stair tower's openings. For each floor (dungeon -800, courtyard 0, gallery 800) traces outward
# from r 200 to r 450 around the tower centre (1000, -1000) every 3 degrees at heights 30..270 above the floor, ignoring Door_* actors,
# and prints the angle ranges open at every height (walkable doorway) and the ones open at only some heights (slits).
import math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V = unreal.Vector; SL = unreal.SystemLibrary; TQ = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
ign = [a for a in acts if a.get_actor_label().startswith('Door_')]
tower = [a for a in acts if a.get_actor_label() == 'Stair_Tower_Spiral'][0]; C = tower.get_actor_location(); C = (C.x, C.y)
HS = (30, 90, 150, 210, 250, 270)
def ranges(angs):
    out = []; 
    for a in angs:
        if out and a - out[-1][1] <= 3: out[-1][1] = a
        else: out.append([a, a])
    return ', '.join('%d-%d' % (a, b) for a, b in out) or 'none'
for f in (-800, 0, 800):
    full = []; part = []; first = {}
    for k in range(0, 360, 3):
        r = math.radians(k); o = [h for h in HS if not SL.line_trace_single(w, V(C[0] + 200 * math.cos(r), C[1] + 200 * math.sin(r), f + h), V(C[0] + 450 * math.cos(r), C[1] + 450 * math.sin(r), f + h), TQ, True, ign, unreal.DrawDebugTrace.NONE, True)]
        if len(o) == len(HS): full.append(k)
        elif o: part.append(k)
    log('floor z %4d: open at all heights 30-270 at angles %s' % (f, ranges(full)))
    log('             open at some heights: %s' % ranges(part))
