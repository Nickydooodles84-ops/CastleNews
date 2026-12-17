# Dungeon gameplay and atmosphere (greybox update 16 Dec 2). Run after g15_level, with L_Greybox_Slice open, then g15_seal, then g2_nav.
# ARGS (none = all): bp    = BP_ZombieSpawner gets Leash (the spawner part of g10_zombie_ai, which now has it too)
#                    level = Spawner_Dungeon (5 zombies, leash 200 cm, main hall only: the three cells are closed rooms), three wall torches
#                            (BP_Sconce: NS_TorchFlame + its point light), ambience/storm zones for the dungeon, tunnel + tower foot, stair tower
#                            and gallery, the courtyard zone's top lowered under the gallery floor, courtyard spawners keep clear of the
#                            tower's yard door (where the hero now comes out), and Nav_Underground (navmesh bounds for the tower and dungeon).
# Re-running g10_zombie_ai without 'nolevel' deletes Spawner_Dungeon: run 'g15_dungeon level' after it. Re-running p7_level or g13_weather level
# resets zone boxes and rain values: run 'g15_dungeon level' after them.
DO = set(ARGS) or {'bp', 'level'}
V = unreal.Vector; R = lambda y: unreal.Rotator(roll=0, pitch=0, yaw=y)
if 'bp' in DO:
    src = open('D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/g10_zombie_ai.py', encoding='utf8').read()
    part = src[src.index('# ---- spawner'):src.index('# ---- hero noise')]
    g = dict(globals()); g.update(AI=G + '/AI', Z=G + '/AI/BP_Zombie_Shambler', S=G + '/AI/BP_ZombieSpawner', CL=lambda p: '%s.%s_C' % (p, p.rsplit('/', 1)[1]), ok=True)
    exec(compile(part, 'g10_spawner', 'exec'), g)
    log('spawner rebuilt ok=%s errs=%s' % (g['ok'], g['serrs']))
    sd = unreal.get_default_object(load(G + '/AI/BP_ZombieSpawner').generated_class()); sd.set_editor_property('Leash', 0.0); g = None
if 'level' in DO:
    EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name() == 'L_Greybox_Slice'
    have = {a.get_actor_label(): a for a in EA.get_all_level_actors()}
    def put(n, c, loc, yaw=0, folder=None):
        a = have.get(n)
        if not a:
            a = EA.spawn_actor_from_class(c, loc, R(yaw)); a.set_actor_label(n, False); have[n] = a
            if folder: a.set_folder_path(folder)
        a.set_actor_location_and_rotation(loc, R(yaw), False, True); return a
    # ---- zombies: main hall x -600..600, y -1000..-1800 (the cells behind y -1800 are closed). Away from the tunnel door (600,-1200).
    a = put('Spawner_Dungeon', load(G + '/AI/BP_ZombieSpawner').generated_class(), V(0, -1400, -740), folder='Gameplay/Zombies')
    for k, v in dict(Count=5, BoxSize=V(540, 360, 140), Threat=0, KeepClear=V(600, -1200, -800), KeepClearRadius=260.0, MinSpacing=180.0, Leash=200.0).items(): a.set_editor_property(k, v)
    log('Spawner_Dungeon count %d leash %d' % (a.get_editor_property('Count'), a.get_editor_property('Leash')))
    # the hero now enters the courtyard from the NE stair tower's yard door, not the old throne door at (0,-1000)
    for n in ('Spawner_Courtyard_A', 'Spawner_Courtyard_B'): have[n].set_editor_property('KeepClear', V(790, -790, 0)); log('%s keep clear (790,-790) r %d' % (n, have[n].get_editor_property('KeepClearRadius')))
    # ---- three wall torches, 165 cm up, facing into the room (yaw = wall normal), like g6_torch's
    sc = load(G + '/Interact/BP_Sconce').generated_class(); sub = lambda a, n: [c for c in a.get_components_by_class(unreal.SceneComponent) if c.get_name() == n][0]
    for n, loc, yaw in (('Dungeon_W', (-575, -1500, -635), 0), ('Dungeon_E', (575, -1650, -635), 180), ('Dungeon_S', (-250, -1025, -635), -90)):
        a = put('Sconce_' + n, sc, V(*loc), yaw, 'Gameplay/Sconce'); sub(a, 'Glint').set_relative_location(V(34, 0, 78), False, True)
        l = a.get_component_by_class(unreal.PointLightComponent); log('Sconce_%s %s light %s lm r %d' % (n, loc, l.intensity, l.attenuation_radius))
    # ---- sound + storm zones (variables first: setting them re-runs construction, which resets the box). Boxes do not overlap.
    zc = load(G + '/Core/BP_AmbienceZone').generated_class(); S = lambda n: load(G + '/Audio/' + n); PH = lambda n: load(G + '/Audio/SFX_PH_' + n)
    #  label        actor loc               box offset z, extent                loop                 vol  surf one-shots                                min max  shot  rain  cutoff
    Z = [('Dungeon',  (0, -1600, -800),     400, (580, 580, 400),     S('SFX_Amb_Dungeon'),   .65, 0, [PH('Drip'), PH('Drip'), PH('Drip'), PH('Distant_Groan')], 3, 9, .6, .03, 300.0),
         ('Tunnel',   (970, -1000, -800),   250, (370, 340, 250),     S('SFX_Amb_Dungeon'),   .4, 0, [PH('Drip')],                                  5, 12, .5, .06, 350.0),
         ('StairTower', (985, -1000, -300), 775, (355, 340, 775),     S('SFX_Amb_RoomTone'),  .3, 0, [],                                             0, 0, 0, .3, 800.0),
         ('Gallery',  (15, -800, 800),      200, (615, 190, 200),     S('SFX_Amb_RoomTone'),  .3, 0, [],                                             0, 0, 0, .45, 1500.0)]
    for n, loc, up, ext, loop, vol, surf, shots, lo, hi, sv, rain, cut in Z:
        a = put('Ambience_' + n, zc, V(*loc), 0, 'Atmosphere/Audio')
        for k, v in dict(LoopSound=loop, LoopVolume=vol, Surface=surf, OneShots=shots, ShotMin=float(lo), ShotMax=float(hi), ShotVolume=sv, RainLevel=rain, RainCutoff=cut).items(): a.set_editor_property(k, v)
        b = a.get_component_by_class(unreal.BoxComponent); b.set_editor_property('relative_location', V(0, 0, up)); b.set_editor_property('box_extent', V(*ext))
        log('Ambience_%s z %d..%d rain %.2f cutoff %d loop %s' % (n, loc[2] + up - ext[2], loc[2] + up + ext[2], rain, cut, loop.get_name()))
    # the courtyard zone reached z 820, into the gallery floor (800): stop it at 780
    b = have['Ambience_Courtyard'].get_component_by_class(unreal.BoxComponent); b.set_editor_property('relative_location', V(0, 0, 220)); b.set_editor_property('box_extent', V(940, 940, 560))
    b = have['Ambience_Throne'].get_component_by_class(unreal.BoxComponent); log('Ambience_Throne box z %d ext %s' % (b.get_world_location().z, b.get_scaled_box_extent().to_tuple()))
    # ---- navmesh bounds for the stair tower and the dungeon, as a copy of Nav_NoThroneRoom (spawned volumes get no brush).
    # Up to 400 like the rest, so the throne room and gallery (z 800) stay zombie-free; the sealed undercroft (z 0) gets unreachable islands.
    n = have.get('Nav_Underground')
    if not n: n = EA.duplicate_actor(have['Nav_NoThroneRoom']); n.set_actor_label('Nav_Underground', False)
    n.set_actor_location(V(365, -1445, -225), False, True); n.set_actor_scale3d(V(10.15, 8.05, 6.25)); o, e = n.get_actor_bounds(False)
    log('Nav_Underground %s..%s' % ([round(x) for x in (o - e).to_tuple()], [round(x) for x in (o + e).to_tuple()]))
    log('saved %s' % LES.save_current_level())
