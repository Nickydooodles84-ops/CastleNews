# More throwables in the courtyard (user, 2026-12-18). Reuses BP_Throwable as it is (pick up, aim, throw, lure noise from g18_lure);
# only each placed actor's look and settings differ, like the throne-room table items (g14_throwtable).
# New looks: bottle (breaks like a pot), rock and turnip (do not break: thud and stay where they land). How far zombies hear an item is
# its LureRange when it breaks and half that when it only lands, so: pot/bone/bottle 1500 (smash), rock 1800 (heard 900), turnip 900
# (heard 450, a soft lure). The throw speed is the hero's (BPC_Interaction ThrowSpeed), the same for every item.
# Placed beside cover (crates, the cart, the well, the arcade pillars, walls) rather than on the door-to-door lines. Their meshes do
# not affect navigation, so the nav mesh needs no rebuild. Outliner folder Props/Throwables. Re-running updates actors by label.
# ARGS: none. Saves the level.
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name() == 'L_Greybox_Slice'
V = unreal.Vector; PH = G + '/Placeholder/'; AU = G + '/Audio/'
TH = load(G + '/Interact/BP_Throwable').generated_class(); have = {a.get_actor_label(): a for a in EA.get_all_level_actors()}
#        mesh, material, scale, breaks, lure range, land sound, prompt
KIND = {'Pot':    ('SM_PH_Cylinder', 'MI_PH_Pot', (.24, .24, .3), True, 1500.0, 'SFX_PH_Step_Wood1', 'Pick up pot'),
        'Bone':   ('SM_PH_Cylinder', 'MI_PH_Bone', (.09, .09, .42), True, 1500.0, 'SFX_PH_Step_Wood1', 'Pick up bone'),
        'Bottle': ('SM_PH_Cylinder', 'MI_PH_Metal', (.09, .09, .3), True, 1500.0, 'SFX_PH_Step_Wood1', 'Pick up bottle'),
        'Rock':   ('SM_PH_Sphere', 'MI_PH_MenuStone', (.16, .14, .11), False, 1800.0, 'SFX_PH_Step_Stone2', 'Pick up rock'),
        'Turnip': ('SM_PH_Sphere', 'MI_PH_Bone', (.14, .14, .16), False, 900.0, 'SFX_PH_Step_Dirt1', 'Pick up turnip')}
#        label suffix, kind, x, y, yaw, where
ITEMS = [('Bottle_01', 'Bottle', -790, -640, 0, 'west side of crate 2, by the NW tower'),
         ('Rock_01', 'Rock', -610, -790, 30, 'beside crate 2, wall side'),
         ('Pot_01', 'Pot', -245, -695, 0, 'behind the west arcade pillar'),
         ('Bone_01', 'Bone', 245, -695, 70, 'behind the east arcade pillar'),
         ('Turnip_01', 'Turnip', 765, -425, 0, 'against crate 0'),
         ('Rock_02', 'Rock', 680, -580, 110, 'nook between crates 0 and 1'),
         ('Rock_03', 'Rock', -940, -215, 0, 'west wall by the courtyard cupboard'),
         ('Turnip_02', 'Turnip', -765, 470, 0, 'west of the cart'),
         ('Bottle_02', 'Bottle', -520, 825, 0, 'behind the cart, south wall'),
         ('Pot_02', 'Pot', 550, 550, 0, 'at the foot of the well, far side'),
         ('Turnip_03', 'Turnip', 610, 860, 0, 'behind crate 3, south wall'),
         ('Bottle_03', 'Bottle', 700, 880, 0, 'behind crate 3, south wall')]
for n, k, x, y, yaw, where in ITEMS:
    m, mat, sc, breaks, lure, land, prompt = KIND[k]; label = 'Throw_Yard_' + n; z = sc[2] * 50 + 1
    a = have.get(label) or EA.spawn_actor_from_class(TH, V(x, y, z)); a.set_actor_label(label); a.set_folder_path('Props/Throwables')
    a.set_actor_location_and_rotation(V(x, y, z), unreal.Rotator(roll=0, pitch=0, yaw=yaw), False, True)
    for p, v in (('Breaks', breaks), ('LureRange', lure), ('Lightable', False), ('Prompt', prompt), ('BreakSound', load(AU + 'SFX_PH_Pot_Break')), ('LandSound', load(AU + land))):
        a.set_editor_property(p, v)
    # the mesh after the variables: setting variables re-runs the construction script
    c = [q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Mesh'][0]
    c.set_static_mesh(load(PH + m)); c.set_relative_scale3d(V(*sc)); c.set_relative_location(V(0, 0, 0), False, True); c.set_material(0, load(PH + mat))
    c.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS); c.set_editor_property('can_ever_affect_navigation', False)
    g = [q for q in a.get_components_by_class(unreal.SceneComponent) if q.get_name() == 'Glint'][0]; g.set_relative_location(V(0, 0, sc[2] * 50 + 12), False, True); g.set_relative_scale3d(V(.035, .035, .035))
    log('%-20s %-6s (%d, %d, %d) breaks %s lure %d  %s' % (label, k, x, y, z, breaks, lure, where))
# nothing may sit inside level geometry: a physics box overlap at each item (its mesh's size plus 3 cm, lifted 2 cm off the floor)
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); OT = [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2]
for n, k, x, y, yaw, where in ITEMS:
    sc = KIND[k][2]; mine = have.get('Throw_Yard_' + n) or [o for o in EA.get_all_level_actors() if o.get_actor_label() == 'Throw_Yard_' + n][0]
    hits = unreal.SystemLibrary.box_overlap_actors(W, V(x, y, sc[2] * 50 + 3), V(sc[0] * 50 + 3, sc[1] * 50 + 3, sc[2] * 50), OT, None, [mine])
    hits = hits[1] if isinstance(hits, tuple) else hits; hits = [h.get_actor_label() for h in list(hits or []) if h.get_class().get_name() != 'BP_Throwable_C' and not isinstance(h, unreal.Volume) and 'Ambience' not in h.get_class().get_name() and not h.get_actor_label().startswith('Cam_')]   # trigger zones, not solid
    if hits: log('OVERLAP %s with %s' % (mine.get_actor_label(), hits))
log('level saved %s' % LES.save_current_level())
