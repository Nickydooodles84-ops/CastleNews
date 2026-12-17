# A table of throwables in the throne room, some of which can be lit (user's request, 2026-12-16). ARGS: any of bp, level (default both).
#   bp:    BP_Throwable gets Lightable / Breaks / burning: a flame (NS_TorchFlame), a warm shadowed light and a crackle loop on its mesh.
#          Holding an unlit lightable item, press E (Use) with the torch lit or within FireReach of a fireplace/brazier to light it;
#          the prompt shows "E   Light it". It burns BurnTime s (dimming over the last 4 s), held or thrown, then is spent.
#          A lit pot of oil (Breaks) shatters on impact and leaves its fire burning where it broke; rag bundles do not break and keep
#          burning where they land. Unlit lightables thrown are just thrown. Overrides BPC_Interaction.TryInteract/TakeThrowable
#          (from p4_body comp) and BPC_HeroUI.UseTick (from g5_controls): re-run this after either.
#   level: Prop_ThrowTable (kitchen table mesh) beside the player start, with two pots, a bone, a goblet, an oil pot and two rag
#          bundles on it (Throw_Table_*).
DO = set(ARGS) or {'bp', 'level'}
I = G + '/Interact/'; PH = G + '/Placeholder/'; AU = G + '/Audio/'; HERO = '/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'
CL = lambda p: '%s.%s_C' % (p, p.rsplit('/', 1)[1]); ATT = AU + 'ATT_PH_Prop.ATT_PH_Prop'
SND = lambda n: '%s%s.%s' % (AU, n, n)
V = unreal.Vector
if 'bp' in DO:
    th = load(I + 'BP_Throwable')
    vars(th, '''
Lightable bool False
Breaks bool True
Lit bool False
Spent bool False
BurnTime float 25.0
BurnLeft float 0.0
FireLumens float 90.0
FireRadius float 420.0
FireScale float 0.6
FireOffset float 12.0
LandSound /Script/Engine.SoundBase
'''); defaults(th)
    unreal.get_default_object(th.generated_class()).set_editor_property('LandSound', load(AU + 'SFX_PH_Step_Wood1'))
    fx = comp(th, unreal.NiagaraComponent, 'Fire', 'Mesh'); fx.set_asset(load(G + '/Player/Torch/NS_TorchFlame'))
    setprops(fx, auto_activate=False, absolute_scale=True, absolute_rotation=True)
    fl = comp(th, unreal.PointLightComponent, 'FireLight', 'Mesh')
    setprops(fl, visible=False, intensity_units=unreal.LightUnits.LUMENS, intensity=0.0, attenuation_radius=420.0, cast_shadows=True,
             light_color=unreal.Color(r=255, g=140, b=61, a=255), indirect_lighting_intensity=0.25, absolute_scale=True)
    fs = comp(th, unreal.AudioComponent, 'FireSound', 'Mesh'); fs.set_editor_property('sound', load(AU + 'SFX_Torch_Loop'))
    setprops(fs, auto_activate=False, attenuation_settings=load(AU + 'ATT_PH_Prop'), absolute_scale=True)
    errs = funcs(th, '''
=== Ignite
  (if (and $Lightable (and (not $Lit) (not $Spent)))
    (set Lit true)
    (set BurnLeft $BurnTime)
    (bind top (+ (Transformation|GetWorldLocation :self $Mesh) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z $FireOffset)))
    (Transformation|SetWorldLocation :self $Fire :NewLocation top :bTeleport true)
    (Transformation|SetWorldScale3D :self $Fire :NewScale (Math|Vector|MakeVector :X $FireScale :Y $FireScale :Z $FireScale))
    (Transformation|SetWorldLocation :self $FireLight :NewLocation (+ top (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 15.0)) :bTeleport true)
    (Components|Activation|Activate :self $Fire :bReset true)
    (Rendering|Components|Light|SetIntensity :self $FireLight :NewIntensity $FireLumens)
    (Rendering|Lighting|SetAttenuationRadius :self $FireLight :NewRadius $FireRadius)
    (Rendering|SetVisibility :self $FireLight :bNewVisibility true)
    (Audio|Components|Audio|FadeIn :self $FireSound :FadeInDuration 0.5 :FadeVolumeLevel 1.0)
    (Audio|PlaySoundatLocation :Sound "WHOOSH" :Location top :AttenuationSettings "ATT")
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "BurnTick" :Time 0.2 :bLooping true))
=== BurnTick
  (set BurnLeft (- $BurnLeft 0.2))
  (Rendering|Components|Light|SetIntensity :self $FireLight :NewIntensity (* (* $FireLumens (Math|Random|RandomFloatinRange :Min 0.8 :Max 1.1)) (Math|Float|Clamp(Float) (/ $BurnLeft 4.0) 0.0 1.0)))
  (if (< $BurnLeft 0.0)
    (call Extinguish))
=== Extinguish
  (set Lit false)
  (set Spent true)
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "BurnTick")
  (Components|Activation|Deactivate :self $Fire)
  (Rendering|SetVisibility :self $FireLight :bNewVisibility false)
  (Audio|Components|Audio|FadeOut :self $FireSound :FadeOutDuration 1.0 :FadeVolumeLevel 0.0)
=== Impact
  (if $Thrown
    (set Thrown false)
    (bind loc (Transformation|GetWorldLocation :self $Mesh))
    (AI|Perception|ReportNoiseEvent :NoiseLocation loc :Loudness $NoiseLoudness :Instigator (Game|GetPlayerCharacter :PlayerIndex 0) :MaxRange $NoiseRange :Tag "Noise")
    (if $Breaks
      (Audio|PlaySoundatLocation :Sound $BreakSound :Location loc :AttenuationSettings "ATT")
      (Physics|SetSimulatePhysics :self $Mesh :bSimulate false)
      (Collision|SetCollisionEnabled :self $Mesh :NewType "NoCollision")
      (Rendering|SetVisibility :self $Mesh :bNewVisibility false)
      (if $Lit
        ; the burning oil runs down to whatever is below the break (a pot that hits a wall or pillar mid-air)
        (bind hit (Collision|LineTraceByChannel :Start (+ loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 5.0)) :End (- loc (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 600.0))))
        (bind (blk ini tim dst hl imp) (Collision|BreakHitResult :Hit hit))
        (bind floor (select blk imp loc))
        (Transformation|SetWorldLocation :self $Fire :NewLocation (+ floor (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 3.0)) :bTeleport true)
        (Transformation|SetWorldScale3D :self $Fire :NewScale (Math|Vector|MakeVector :X (* $FireScale 1.4) :Y (* $FireScale 1.4) :Z (* $FireScale 1.4)))
        (Transformation|SetWorldLocation :self $FireLight :NewLocation (+ floor (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 40.0)) :bTeleport true)
        (Transformation|SetWorldLocation :self $FireSound :NewLocation floor :bTeleport true))
      (else
        (Audio|PlaySoundatLocation :Sound $LandSound :Location loc :AttenuationSettings "ATT"))))
'''.replace('WHOOSH', SND('SFX_Torch_Whoosh1')).replace('ATT', ATT))
    for e in errs: log('ERR ' + e)
    done(th)
    # ---- the hero: light what you hold from the torch or a nearby fire
    c = load(G + '/Player/BPC_Interaction')
    vars(c, 'FireReach float 260.0\nFireNear bool False'); defaults(c)
    TC = '(Class|BPThirdPersonCharacter|GetTorchController :self $Hero)'
    errs = funcs(c, '''
=== NearFire | | Near:bool
  (set FireNear false)
  (for f (Actor|GetAllActorsOfClass :ActorClass "FPC")
    (if (< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self f) (Transformation|GetActorLocation :self $Hero)) $FireReach)
      (set FireNear true)))
  (return $FireNear)
=== CanIgniteHeld | | Can:bool
  ; Blueprint 'and' evaluates both sides: only touch Held once we know there is one
  (if (not $HasHeld)
    (return false))
  (if (not (Class|BPThrowable|GetLightable :self $Held))
    (return false))
  (if (or (Class|BPThrowable|GetLit :self $Held) (Class|BPThrowable|GetSpent :self $Held))
    (return false))
  (if (> (Class|BPCTorchController|GetTorchVisibility :self TC_) 0.0)
    (return true))
  (return (call NearFire))
=== TryInteract
  (if $Hiding
    (call ExitHide)
    (else
      (if (call CanIgniteHeld)
        (Class|BPThrowable|Ignite :self $Held)
        (else
          (if (and $HasFocus (not (Class|BPThirdPersonCharacter|GetIsDown :self $Hero)))
            (Class|BPIInteractable|Interact(Message) :self $Focus :Who $Hero)
            (call Scan))))))
=== TakeThrowable | T:TH_ | Ok:bool
  (if $HasHeld
    (return false)
    (else
      (set HasHeld true)
      (set Held T)
      (Transformation|AttachActorToComponent :self T :Parent (Class|Character|GetMesh :self $Hero) :SocketName "CC_Base_R_Hand" :LocationRule "SnapToTarget" :RotationRule "KeepWorld" :ScaleRule "KeepWorld")
      (Audio|PlaySound2D :Sound "PICK")
      (if (and (Class|BPThrowable|GetLightable :self T) (not (Class|BPThrowable|GetSpent :self T)))
        (Class|BPCTorchController|Tell :self TC_ :T "Light it from your torch or a fire (E), then throw it (hold left mouse)."))
      (return true)))
'''.replace('FPC', CL(I + 'BP_Fireplace')).replace('TC_', TC).replace('TH_', I + 'BP_Throwable').replace('PICK', SND('SFX_PH_Pickup')))
    for e in errs: log('ERR ' + e)
    done(c)
    u = load(G + '/Player/BPC_HeroUI')
    errs = funcs(u, '''
=== UseTick
  (bind ch (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object (Components|GetOwner))
    (:then
      (if (Class|BPCInteraction|GetHiding :self IC_)
        (Class|WBPPrompts|ShowUse :self $PromptW :T "E   Come out")
        (else
          (if (Class|BPCInteraction|CanIgniteHeld :self IC_)
            (Class|WBPPrompts|ShowUse :self $PromptW :T "E   Light it")
            (else
              (if (Class|BPCInteraction|GetHasFocus :self IC_)
                (Class|WBPPrompts|ShowUse :self $PromptW :T (Utilities|String|Append :A "E   " :B (Class|BPInteractBase|GetPrompt :self (Class|BPCInteraction|GetFocus :self IC_))))
                (else (Class|WBPPrompts|ShowUse :self $PromptW :T "")))))))))
'''.replace('IC_', '(Class|BPThirdPersonCharacter|GetInteraction :self ch)'))
    for e in errs: log('ERR ' + e)
    done(u)
# ---- level ----------------------------------------------------------------
if 'level' in DO:
    EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name() == 'L_Greybox_Slice', 'open L_Greybox_Slice first'
    have = {a.get_actor_label(): a for a in EA.get_all_level_actors()}
    TX, TY, TYAW = 190.0, -1235.0, 0.0   # right of the player start (-300,-1200), clear of the door path and the brazier at (450,-1250)
    t = have.get('Prop_ThrowTable')
    if not t:
        t = EA.spawn_actor_from_class(unreal.StaticMeshActor, V(TX, TY, 0)); t.set_actor_label('Prop_ThrowTable'); t.set_folder_path('Greybox/Props')
    sm = load(G + '/Greybox/Props/SM_Prop_Kitchen_Table'); t.static_mesh_component.set_static_mesh(sm)
    t.set_actor_location_and_rotation(V(TX, TY, 0), unreal.Rotator(roll=0, pitch=0, yaw=TYAW), False, True); t.set_actor_scale3d(V(0.75, 0.6, 0.9))
    o, e = t.get_actor_bounds(False); top = o.z + e.z; long_x = e.x >= e.y
    log('table at %s half size %s top %.0f' % ([round(v) for v in o.to_tuple()], [round(v) for v in e.to_tuple()], top))
    L = (e.x if long_x else e.y) - 25.0
    # label, mesh, material, scale, lightable, breaks, fire offset, fire scale, prompt, position along the table (-1..1), side (-1..1)
    ITEMS = [('Pot_A', 'SM_PH_Cylinder', 'MI_PH_Pot', (.2, .2, .26), False, True, 0, 0, 'Pick up pot', -0.9, -0.3),
             ('Bone', 'SM_PH_Cylinder', 'MI_PH_Bone', (.08, .08, .38), False, True, 0, 0, 'Pick up bone', -0.55, 0.35),
             ('Rags_A', 'SM_PH_Sphere', 'MI_PH_Cloth', (.24, .2, .14), True, False, 6, .45, 'Pick up oily rags', -0.2, -0.25),
             ('OilPot', 'SM_PH_Cylinder', 'MI_PH_Iron', (.18, .18, .24), True, True, 13, .55, 'Pick up oil pot', 0.15, 0.3),
             ('Goblet', 'SM_PH_Cylinder', 'MI_PH_Gold', (.1, .1, .18), False, False, 0, 0, 'Pick up goblet', 0.45, -0.3),
             ('Rags_B', 'SM_PH_Sphere', 'MI_PH_Cloth', (.22, .2, .13), True, False, 6, .45, 'Pick up oily rags', 0.8, 0.2)]
    TH = load(I + 'BP_Throwable').generated_class()
    for n, m, mat, sc, lightable, breaks, foff, fsc, prompt, u, s in ITEMS:
        along, side = u * L, s * ((e.y if long_x else e.x) - 15.0)
        x, y = (TX + along, TY + side) if long_x else (TX + side, TY + along)
        z = top + sc[2] * 50.0 + 0.5
        label = 'Throw_Table_' + n; a = have.get(label)
        if not a:
            a = EA.spawn_actor_from_class(TH, V(x, y, z)); a.set_actor_label(label); a.set_folder_path('Gameplay/Throwable')
        a.set_actor_location(V(x, y, z), False, True)
        for k, v in (('Lightable', lightable), ('Breaks', breaks), ('FireOffset', float(foff) if foff else 12.0), ('FireScale', float(fsc) if fsc else 0.6), ('Prompt', prompt)):
            a.set_editor_property(k, v)
        # set the mesh after the variables: setting variables re-runs the construction script
        c = [x for x in a.get_components_by_class(unreal.StaticMeshComponent) if x.get_name() == 'Mesh'][0]
        c.set_static_mesh(load(PH + m)); c.set_relative_scale3d(V(*sc)); c.set_relative_location(V(0, 0, 0), False, True); c.set_material(0, load(PH + mat))
        c.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
        g = [x for x in a.get_components_by_class(unreal.SceneComponent) if x.get_name() == 'Glint'][0]; g.set_relative_location(V(0, 0, sc[2] * 50 + 12), False, True); g.set_relative_scale3d(V(.035, .035, .035))
        log('%s at %s lightable %s breaks %s' % (label, [round(v) for v in (x, y, z)], lightable, breaks))
    log('level saved %s' % LES.save_current_level())
