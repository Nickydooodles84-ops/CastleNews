# Health pickups (user, 2026-12-18): BP_Pickup_Apple heals the hero by HealAmount (25) through BPC_HeroHealth.HealHero (g25_health).
# Taken on overlap, but not at full health: while the hero stands in it at full health it checks again every 0.3 s, so it is taken as soon as
# they are hurt. Not taken while the hero is down. Bobs and turns slowly (Tick), has a gold glint and a faint red glow so it reads in the dark,
# plays SFX_PH_Pickup, then hides and is removed. Placeholder look: red sphere + wooden stalk.
# Swap the mesh: in the class defaults (or per placed apple) set AppleMesh, AppleScale and tick UseAppleMesh; the construction script puts it on Mesh and hides
# the placeholder stalk. Give the real mesh its own material; Mesh keeps MI_PH_Apple only while AppleMesh is empty.
# ARGS: bp, place, persist (default all). persist: eaten apples stay eaten after a death (see below). place puts the 8 apples (Gameplay/Pickups) on the surface found by a trace down at each spot, then saves.
DO = set(ARGS) or {"bp", "place", "persist"}
P = G + '/Interact/BP_Pickup_Apple'; HERO = '/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'; V = unreal.Vector
ATT = G + '/Audio/ATT_PH_Small.ATT_PH_Small'
CO = G + '/Core/'; GI = CO + 'BP_CastleGameInstance'; SV = CO + 'BP_CastleSave'; GM = CO + 'BP_CastleGameMode'; C = lambda p: p + '.' + p.rsplit('/', 1)[1] + '_C'
if 'bp' in DO:
    gi = load(GI); vars(gi, 'EatenApples string ""'); defaults(gi); done(gi)   # the eaten list lives in the game instance: it survives the level reload on death
    sph = ph_mesh('SM_PH_Sphere', '/Engine/BasicShapes/Sphere'); cyl = ph_mesh('SM_PH_Cylinder', '/Engine/BasicShapes/Cylinder')
    mp = G + '/Placeholder/MI_PH_Apple'
    apple = load(mp) if EAL.does_asset_exist(mp) else ph_mat('MI_PH_Apple', (.42, .025, .02, 1), .35, .35)
    b = bp(P, '/Script/Engine.Actor')
    comp(b, unreal.SceneComponent, 'Root')
    tr = comp(b, unreal.SphereComponent, 'Trigger', 'Root'); setprops(tr, sphere_radius=70.0, relative_location=V(0, 0, 10)); tr.set_collision_profile_name('Trigger')
    bob = comp(b, unreal.SceneComponent, 'Bob', 'Root'); setprops(bob, relative_location=V(0, 0, 8))
    m = comp(b, unreal.StaticMeshComponent, 'Mesh', 'Bob'); setprops(m, static_mesh=sph, relative_scale3d=V(.11, .11, .10), cast_shadow=True); m.set_material(0, apple)
    s = comp(b, unreal.StaticMeshComponent, 'Stalk', 'Bob'); setprops(s, static_mesh=cyl, relative_location=V(0, 0, 6.5), relative_rotation=unreal.Rotator(12, 0, 0), relative_scale3d=V(.012, .012, .04), cast_shadow=False); s.set_material(0, load(G + '/Placeholder/MI_PH_Wood'))
    gl = comp(b, unreal.StaticMeshComponent, 'Glint', 'Bob'); setprops(gl, static_mesh=sph, relative_location=V(3.2, -2.6, 2.6), relative_scale3d=V(.016, .016, .016), cast_shadow=False); gl.set_material(0, load(G + '/Placeholder/MI_PH_Glint'))
    for c in (m, s, gl): c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_editor_property('can_ever_affect_navigation', False)
    lt = comp(b, unreal.PointLightComponent, 'Glow', 'Root')
    setprops(lt, relative_location=V(0, 0, 25), intensity_units=unreal.LightUnits.LUMENS, intensity=3.0, attenuation_radius=140.0, light_color=unreal.Color(r=255, g=120, b=90, a=255), cast_shadows=False)
    vars(b, '''HealAmount float 25.0
AppleMesh /Script/Engine.StaticMesh
AppleScale float 1.0
UseAppleMesh bool False
PickupSound /Script/Engine.SoundBase load(G + '/Audio/SFX_PH_Pickup')
BobHeight float 2.5
SpinSpeed float 45.0
Taken bool False
PickupId string ""''')
    errs = funcs(b, '''
=== TryPick | Who:%(H)s
  (bind hh (Class|BPThirdPersonCharacter|GetHealth :self Who))
  (bind hp (Class|BPCHeroHealth|GetHealth :self hh))
  (if (and (not $Taken) (and (not (Class|BPThirdPersonCharacter|GetIsDown :self Who)) (and (> hp 0.0) (< hp (Class|BPCHeroHealth|GetMaxHealth :self hh)))))
    (set Taken true)
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "Recheck")
    (Class|BPCHeroHealth|HealHero :self hh :Amount $HealAmount)
    (Audio|PlaySoundatLocation :Sound $PickupSound :Location (Transformation|GetActorLocation) :AttenuationSettings "%(ATT)s")
    (Rendering|SetActorHiddenInGame :bNewHidden true)
    (Collision|SetActorEnableCollision :bNewActorEnableCollision false)
    (Actor|SetLifeSpan :InLifespan 0.5)
    (bind inst (Utilities|Casting|CastToBP_CastleGameInstance :Object (Game|GetGameInstance))
      (:then (Class|BPCastleGameInstance|SetEatenApples :self inst :EatenApples (Utilities|String|Append :A (Class|BPCastleGameInstance|GetEatenApples :self inst) :B (Utilities|String|Append :A $PickupId :B "|")))))
    (else
      (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Recheck" :Time 0.3 :bLooping true)))
=== Recheck
  (bind who (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object (Game|GetPlayerCharacter :PlayerIndex 0))
    (:then
      (if (Collision|IsOverlappingActor :self self :Other who)
        (call TryPick :Who who)
        (else
          (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "Recheck")))))
=== EventGraph
(event Collision|EventActorBeginOverlap (OtherActor)
  (bind who (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object OtherActor)
    (:then (call TryPick :Who who))))
(event EventTick (DeltaSeconds)
  (bind t (+ (Utilities|Time|GetGameTimeinSeconds) (* 0.013 (.x (Transformation|GetActorLocation)))))
  (Transformation|SetRelativeLocationAndRotation :self $Bob :NewLocation (Math|Vector|MakeVector 0.0 0.0 (+ 8.0 (* $BobHeight (Math|Trig|Sin(Radians) (* t 2.0))))) :NewRotation (Math|Rotator|MakeRotator :Yaw (* t $SpinSpeed))))
''' % dict(H=HERO, ATT=ATT))
    write(b, 'UserConstructionScript', '''(fn ConstructionScript ()
  (if $UseAppleMesh
    (Components|StaticMesh|SetStaticMesh :self $Mesh :NewMesh $AppleMesh)
    (Transformation|SetRelativeScale3D :self $Mesh :NewScale3D (Math|Vector|MakeVector $AppleScale $AppleScale $AppleScale))
    (Rendering|SetVisibility :self $Stalk :bNewVisibility false)))''')
    defaults(b); log('errors: %s' % errs); done(b)
SPOTS = [  # label, x, y, z guess (surface top), what it sits on
    ('Apple_Kitchen_Table', -1525, 160, 90, 'east edge of the kitchen table'),
    ('Apple_Kitchen_Barrel', -1980, 492, 110, 'barrel K1 by the north-east kitchen corner'),
    ('Apple_Yard_Crate0', 668, -500, 100, 'crate 0, south-east of the courtyard (crate 2 is boxed in by an arcade pillar)'),
    ('Apple_Yard_Crate3', 615, 715, 100, 'crate 3, north-east of the courtyard'),
    ('Apple_Cellar_Barrels', -392, 1484, -189, 'front barrel of the west barrel stack'),
    ('Apple_Cellar_Corner', 432, 2032, -189, 'barrel 3 in the north-east cellar corner'),
    ('Apple_Gallery_Corner', -545, -660, 800, 'gallery west end, corner by the window wall'),
    ('Apple_Dungeon_Corner', -548, -1742, -800, 'dungeon floor, west wall by the cell bars'),
]
if 'place' in DO:
    EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert W.get_name() == 'L_Greybox_Slice'
    for a in EA.get_all_level_actors():
        if a.get_actor_label().startswith('Apple_'): EA.destroy_actor(a)
    cl = load(P).generated_class()
    for n, x, y, z, what in SPOTS:
        h = unreal.SystemLibrary.line_trace_single(W, V(x, y, z + 60), V(x, y, z - 80), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
        hit = h.to_tuple() if h else None; top = hit[5].z if hit and hit[0] else z
        a = EA.spawn_actor_from_class(cl, V(x, y, top), unreal.Rotator(0, 0, 0)); a.set_actor_label(n); a.set_folder_path('Gameplay/Pickups'); a.set_editor_property('PickupId', n)
        o, e = a.get_actor_bounds(True)
        near = [q.get_actor_label() for q in unreal.SystemLibrary.box_overlap_actors(W, V(x, y, top + 9), V(7, 7, 6), [], None, [a]) if not q.get_actor_label().startswith(('Ambience', 'Cam_', 'Hide_', 'Checkpoint', 'Nav', 'Spawner'))]
        log('%-22s (%5d, %5d, %5d)  surface %s (guess %d)  %s  touching: %s' % (n, x, y, top, hit[9].get_actor_label() if hit and hit[0] and hit[9] else 'none', z, what, near))
    log('saved %s' % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
# persist (user, 2026-12-18: eaten apples stay eaten after death). TryPick appends its PickupId + "|" to BP_CastleGameInstance.EatenApples,
# which survives the death reload (OpenLevel). BP_CastleGameMode: StartRun calls SyncApples after LoadIfAsked (removes eaten apples);
# SaveAt also writes the list into BP_CastleSave.EatenApples (so Continue keeps them); ApplySave adds the saved list to the instance's;
# LoadIfAsked clears it on a New Game (StartFresh). SaveAt / ApplySave / LoadIfAsked are rebuilt from p5_core's source with those lines added,
# StartRun from p6_body's: re-run this after either of them.
if 'persist' in DO:
    sv = load(SV); vars(sv, 'EatenApples string ""'); defaults(sv); done(sv)
    gm = load(GM); PC = '(Game|GetPlayerController :PlayerIndex 0)'; D = 'D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/'
    p5 = open(D + 'p5_core.py', encoding='utf8').read(); p6 = open(D + 'p6_body.py', encoding='utf8').read()
    cut = lambda s, a, b: s[s.index(a):s.index(b, s.index(a))]
    save = cut(p5, '=== SaveAt', '=== SyncItems'); load_ = cut(p5, '=== ApplySave', '=== StartRun'); run = cut(p6, '=== StartRun', "''')")
    def sub(s, old, new):
        assert s.count(old) == 1, old; return s.replace(old, new)
    save = sub(save, '      (SaveGame|SaveGametoSlot', '      (Class|BPCastleSave|SetEatenApples :self obj :EatenApples (call EatenList))\n      (SaveGame|SaveGametoSlot')
    load_ = sub(load_, '      (set Loaded true)\n', '      (set Loaded true)\n      (call AddEaten :List (Class|BPCastleSave|GetEatenApples :self obj))\n')
    load_ = sub(load_, '        (Class|BPCastleGameInstance|SetStartFresh :self inst :StartFresh false)\n', '        (Class|BPCastleGameInstance|SetStartFresh :self inst :StartFresh false)\n        (Class|BPCastleGameInstance|SetEatenApples :self inst :EatenApples "")\n')
    run = sub(run, '  (call LoadIfAsked)\n', '  (call LoadIfAsked)\n  (call SyncApples)\n')
    extra = '''
=== EatenList | | List:string
  (bind inst (Utilities|Casting|CastToBP_CastleGameInstance :Object (Game|GetGameInstance))
    (:then (return (Class|BPCastleGameInstance|GetEatenApples :self inst))))
=== AddEaten | List:string
  (bind inst (Utilities|Casting|CastToBP_CastleGameInstance :Object (Game|GetGameInstance))
    (:then (Class|BPCastleGameInstance|SetEatenApples :self inst :EatenApples (Utilities|String|Append :A (Class|BPCastleGameInstance|GetEatenApples :self inst) :B List))))
=== SyncApples
  (bind eaten (call EatenList))
  (for a (Actor|GetAllActorsOfClass :ActorClass "%(AC)s")
    (bind ap (Utilities|Casting|CastToBP_Pickup_Apple :Object a)
      (:then
        (if (Utilities|String|Contains :SearchIn eaten :Substring (Utilities|String|Append :A (Class|BPPickupApple|GetPickupId :self ap) :B "|"))
          (Actor|DestroyActor :self ap)))))
''' % dict(AC=C(P))
    errs = funcs(gm, (extra + save + load_ + run).replace('PC_', PC).replace('%(SVC)s', C(SV)))
    log('game mode errors: %s' % errs); done(gm)
