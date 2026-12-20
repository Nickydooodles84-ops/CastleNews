# Chapel rework follow-ups (20 Dec 2026): Throw_Pot_06 out of the re-spaced south side aisle into the back corner; kitchen apple to
# the butcher block's east edge (hero beside the block is within the apple's 70 cm trigger); then lists what the upstairs capsule
# checks overlap. Saves.
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V = unreal.Vector; LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
A = {a.get_actor_label(): a for a in EA.get_all_level_actors()}
p = A['Throw_Pot_06']; l = p.get_actor_location(); p.set_actor_location(V(1045, 555, l.z), False, True); log('Throw_Pot_06 (%.0f,%.0f) -> (1045,555)' % (l.x, l.y))
ap = A['Pickup_Kitchen_Apple_1']; ap.set_actor_location(V(-1165, 420, 90), False, True); log('Pickup_Kitchen_Apple_1 -> (-1165,420,90)')
cap = unreal.get_default_object(load('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter').generated_class()).get_editor_property('capsule_component')
CR = cap.get_editor_property('capsule_radius'); CH = cap.get_editor_property('capsule_half_height')
for n, a in A.items():
    if not str(a.get_folder_path()).startswith(('Pickups/Throne', 'Pickups/Gallery')): continue
    l = a.get_actor_location(); free = 0; seen = set()
    for dx, dy in ((70, 0), (-70, 0), (0, 70), (0, -70)):
        s = V(l.x + dx, l.y + dy, l.z + CH + 40); e = V(l.x + dx, l.y + dy, l.z + CH + 2)
        h = unreal.SystemLibrary.capsule_trace_single(W, s, e, CR, CH, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
        t = h.to_tuple() if h else None
        if t and t[0] and t[9]: seen.add(t[9].get_actor_label())
        else: free += 1
    log('UPSTAIRS %s (%.0f,%.0f,%.0f): hero fits beside it on %d of 4 sides %s' % (n, l.x, l.y, l.z, free, sorted(seen)))
log('level saved %s' % LES.save_current_level())
