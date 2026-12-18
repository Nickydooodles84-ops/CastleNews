# Zombie behaviour v2 on top of the Phase 3 brain (BP_ShamblerController + ST_Shambler, same three states):
#  - speeds per clip set (walk 27/40, run 170/115 cm/s) so the feet do not slide; run only when the hero is seen within ChaseRange
#  - unaware = idle 3-8 s, shuffle to a random reachable point within 250 cm of HomeLocation, never more than 300 cm away (walks home first)
#  - suspicious = stop, face the noise / sighting for 1.5 s, then shuffle to it; hunting gives up after 4 s unseen or 1500 cm from home
#  - BP_ZombieSpawner: N zombies at random navmesh points in a box, each with its own home, random clip set and the spawner's threat level;
#    Leash > 0 gives its zombies that LeashRadius (and ShuffleRadius 0.6 x Leash) instead of the zombie defaults (300 / 250)
#  - spawners replace the individually placed Shamblers (courtyard 8+4, kitchen 6, chapel 6, cellar 4+4; the throne room stays safe)
# Kept: torch-scaled sight, hide-spot breathing, doors, stun, attack and damage, task waking. Run after g8_zombie and g9_eyes, with L_Greybox_Slice open.
# ARGS: 'nolevel' = only rebuild the Blueprints, leave the level alone.
AI=G+'/AI'; Z=AI+'/BP_Zombie_Shambler'; C=AI+'/BP_ShamblerController'; S=AI+'/BP_ZombieSpawner'; GM=G+'/Core/BP_CastleGameMode'
CL=lambda p: '%s.%s_C'%(p,p.rsplit('/',1)[1])
z=load(Z); c=load(C); errs=[]
# ---- zombie body --------------------------------------------------------
vars(z,'''
WalkSpeedA float 27.0     # clip set 0 (Walk1/Run1) authored ground speeds, cm/s (walks reimported 2026-12-18: g31_zombiewalk)
RunSpeedA float 170.0
WalkSpeedB float 40.0     # clip set 1 (Walk2/Run2)
RunSpeedB float 115.0
WalkSpeed float 27.0
RunSpeed float 170.0
HomeLocation Vector
ChaseRange float 600.0
LeashRadius float 300.0
ShuffleRadius float 250.0
GiveUpDistance float 1500.0
AlertFaceSeconds float 1.5
''')
errs+=funcs(z,'''
=== ApplyVariant
  (if (== $ZombieVariant -1)
    (set ZombieVariant (Math|Random|RandomIntegerinRange :Min 0 :Max 1)))
  (set WalkSpeed (select (== $ZombieVariant 0) $WalkSpeedA $WalkSpeedB))
  (set RunSpeed (select (== $ZombieVariant 0) $RunSpeedA $RunSpeedB))
  (set PatrolSpeed $WalkSpeed)
  (set SearchSpeed $WalkSpeed)
  (set HuntSpeed $RunSpeed)
  (Class|CharacterMovementComponent|SetMaxWalkSpeed :self (Variables|Character|GetCharacterMovement) :MaxWalkSpeed $WalkSpeed)
  (bind an (Utilities|Casting|CastToABP_Zombie :Object (Components|SkeletalMesh|GetAnimInstance :self (Variables|Character|GetMesh)))
    (:then (Class|ABPZombie|SetVariant :self an :Variant $ZombieVariant)))
=== ApplyThreatNow
  (bind gm (Utilities|Casting|CastToBP_CastleGameMode :Object (Game|GetGameMode))
    (:then
      (if (Class|BPCastleGameMode|GetReady :self gm)
        (call SetDormant :NewDormant (> $ThreatLevel (Class|BPCastleGameMode|GetThreatLevel :self gm))))))
=== EventGraph
(event EventBeginPlay
  (set HomeLocation (Transformation|GetActorLocation))
  (call ApplyVariant)
  (call ApplyThreatNow))
''')
defaults(z); zd=unreal.get_default_object(z.generated_class())
for k,v in dict(IdleMin=3.0,IdleMax=8.0,LoseSightSeconds=4.0,AttackRange=120.0,SightMax=900.0,PatrolSpeed=27.0,SearchSpeed=27.0,HuntSpeed=170.0).items(): zd.set_editor_property(k,v)
mv=zd.character_movement; setprops(mv,orient_rotation_to_movement=True,use_controller_desired_rotation=False,rotation_rate=unreal.Rotator(roll=0,pitch=0,yaw=120),braking_deceleration_walking=400.0,max_walk_speed=27.0)
me=zd.mesh; setprops(me,enable_update_rate_optimizations=True,visibility_based_anim_tick_option=unreal.VisibilityBasedAnimTickOption.ONLY_TICK_POSE_WHEN_RENDERED)
me.set_editor_property('generate_overlap_events',False)
log('zombie errs %s'%errs); ok=done(z)
# ---- controller ---------------------------------------------------------
vars(c,'''
FaceUntil float 0.0
MovedToLast bool False
''')
per=comp(c,unreal.AIPerceptionComponent,'Perception')
for s in per.get_editor_property('senses_config'):
    if isinstance(s,unreal.AISenseConfig_Sight): setprops(s,sight_radius=900.0,lose_sight_radius=1100.0,peripheral_vision_angle_degrees=60.0)
    if isinstance(s,unreal.AISenseConfig_Hearing): setprops(s,hearing_range=700.0)
ZG='(Class|BPZombieShambler|Get%s :self $Z)'
import re
cerrs=funcs(c,re.sub(r'ZG\((\w+)\)',lambda m: ZG%m.group(1),'''
=== SetMoveSpeed | Fast:bool
  (Class|CharacterMovementComponent|SetMaxWalkSpeed :self (Class|Character|GetCharacterMovement :self $Z) :MaxWalkSpeed (select Fast ZG(RunSpeed) ZG(WalkSpeed)))
=== DistFromHome | | D:float
  (return (Math|Vector|VectorLengthXY (- (Transformation|GetActorLocation :self $Z) ZG(HomeLocation))))
=== NextPatrolPoint
  (call SetMoveSpeed :Fast false)
  (if (> (call DistFromHome) ZG(LeashRadius))
    (call GoTo :Dest ZG(HomeLocation) :Accept 40.0)
    (else
      (bind (pt ok) (AI|Navigation|GetRandomReachablePointinRadius :Origin ZG(HomeLocation) :Radius ZG(ShuffleRadius)))
      (call GoTo :Dest (select ok pt ZG(HomeLocation)) :Accept 30.0)))
=== FaceThen | Where:Vector
  (set LastKnown Where)
  (AI|Navigation|StopMovement)
  (call FaceMode :Looking true)
  (AI|SetFocalPoint :FP Where)
  (set FaceUntil (+ (call Now) ZG(AlertFaceSeconds)))
  (set MovedToLast false)
=== ThinkSuspicious
  (if (and (>= $Alert 1.0) (and $Seeing (< (call DistToHero) ZG(ChaseRange))))
    (set DesiredState 2)
    (else
      (if (or (> (- (call Now) $EnteredAt) (Class|BPZombieShambler|GetGiveUpSeconds :self $Z)) (> (call DistFromHome) ZG(GiveUpDistance)))
        (set Alert 0.0)
        (set DesiredState 0)
        (else
          (if (> (call Now) $FaceUntil)
            (if (or $Seeing (not $MovedToLast))
              (set MovedToLast true)
              (call SetMoveSpeed :Fast false)
              (call GoTo :Dest $LastKnown :Accept 60.0)
              (else
                (if (call IsStill)
                  (call LookAround)))))))))
=== ThinkHunting
  (if (> (- (call Now) $SeenAt) (Class|BPZombieShambler|GetLoseSightSeconds :self $Z))
    (set Alert 0.5)
    (set DesiredState 1)
    (else
      (if (> (call DistFromHome) ZG(GiveUpDistance))
        (set Alert 0.0)
        (set DesiredState 0)
        (else
          (call SetMoveSpeed :Fast (and (< (- (call Now) $SeenAt) 1.0) (< (call DistToHero) ZG(ChaseRange))))
          (if (and $Seeing (< (call DistToHero) (Class|BPZombieShambler|GetAttackRange :self $Z)))
            (AI|Navigation|StopMovement)
            (call FaceMode :Looking true)
            (AI|SetFocalPoint :FP (Transformation|GetActorLocation :self $Hero))
            (Class|BPZombieShambler|TryAttack :self $Z)
            (else
              (if (not (Class|BPZombieShambler|GetAttacking :self $Z))
                (call GoTo :Dest $LastKnown :Accept 50.0))))))))
=== EnterAIState | NewState:int
  (set CurState NewState)
  (set EnteredAt (call Now))
  (Class|BPZombieShambler|ShowState :self $Z :NewState NewState)
  (if (== NewState 2)
    (set TimesSpotted (+ $TimesSpotted 1))
    (Audio|PlaySound2D :Sound "/Game/CastleNews/Audio/SFX_PH_Sting_Spotted.SFX_PH_Sting_Spotted" :VolumeMultiplier 0.6)
    (else
      (if (== NewState 1)
        (call FaceThen :Where $LastKnown)
        (else
          (set ArrivedAt -1.0)
          (set WaitUntil (+ (call Now) (Math|Random|RandomFloatinRange :Min (Class|BPZombieShambler|GetIdleMin :self $Z) :Max (Class|BPZombieShambler|GetIdleMax :self $Z))))
          (call NextPatrolPoint)))))
=== HearNoise | Where:Vector Loudness:float
  (if (Class|BPZombieShambler|GetDormant :self $Z)
    (return)
    (else
      (bind close (< (Math|Vector|Distance(Vector) Where (Transformation|GetActorLocation :self $Z)) $NoiseInstantRange))
      (set Alert (Math|Float|Min(Float) :A (select close 0.9 0.75) :B (+ $Alert (+ $NoiseAlert (select close 0.3 0.0)))))
      (if (and close (and (Class|BPThirdPersonCharacter|GetIsHidden :self $Hero) (< (call DistToHero) 150.0)))
        (bind prev $BreathHeardAt)
        (set FoundHidden (< (- (call Now) prev) 4.0))
        (set BreathHeardAt (call Now))
        (if $FoundHidden
          (set BreathHeardAt -99.0)
          (set Alert 1.0)
          (Class|BPCInteraction|ExitHide :self (Class|BPThirdPersonCharacter|GetInteraction :self $Hero))))
      (if (!= $CurState 2)
        (set LastKnown Where)
        (if (== $CurState 1)
          (set EnteredAt (call Now))
          (call FaceThen :Where Where)
          (else (set DesiredState 1)))))))
'''))
log('controller errs %s'%cerrs); ok=done(c) and ok and not errs and not cerrs
# ---- spawner -------------------------------------------------------------
sp=bp(S,unreal.Actor) if not EAL.does_asset_exist(S) else load(S)
vars(sp,'''
Count int 6
BoxSize Vector unreal.Vector(500,500,150)
Threat int 0
KeepClear Vector
KeepClearRadius float 0.0
MinSpacing float 180.0
Leash float 0.0
Spawned /Script/Engine.Actor[]
''')
area=comp(sp,unreal.BoxComponent,'Area'); setprops(area,line_thickness=4.0,shape_color=unreal.Color(r=90,g=255,b=110,a=255),hidden_in_game=True)
area.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); area.set_editor_property('generate_overlap_events',False)
serrs=funcs(sp,'''
=== FreeSpot | P:Vector | Ok:bool
  (if (not (Math|Geometry|IsPointinBox :Point P :BoxOrigin (Transformation|GetActorLocation) :BoxExtent $BoxSize))
    (return false))
  (if (< (Math|Vector|VectorLengthXY (- P $KeepClear)) $KeepClearRadius)
    (return false))
  (for a (Actor|GetAllActorsOfClass :ActorClass "ZC")
    (if (< (Math|Vector|Distance(Vector) (+ P (Math|Vector|MakeVector :Z 96.0)) (Transformation|GetActorLocation :self a)) $MinSpacing)
      (return false)))
  (return true)
=== SpawnOne | | Ok:bool
  (bind r (Math|Vector|VectorLength $BoxSize))
  (for t (range 40)
    (bind (p found) (AI|Navigation|GetRandomLocationinNavigableRadius :Origin (Transformation|GetActorLocation) :Radius r))
    (if (and found (call FreeSpot :P p))
      (bind a (Game|SpawnActorfromClass :Class "ZC" :SpawnTransform (Math|Transform|MakeTransform :Location (+ p (Math|Vector|MakeVector :Z 96.0)) :Rotation (Math|Rotator|MakeRotator :Yaw (Math|Random|RandomFloatinRange :Min 0.0 :Max 360.0))) :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
      (bind zed (Utilities|Casting|CastToBP_Zombie_Shambler :Object a)
        (:then
          (Class|BPZombieShambler|SetThreatLevel :self zed :ThreatLevel $Threat)
          (Class|BPZombieShambler|ApplyThreatNow :self zed)
          (if (> $Leash 0.0)
            (Class|BPZombieShambler|SetLeashRadius :self zed :LeashRadius $Leash)
            (Class|BPZombieShambler|SetShuffleRadius :self zed :ShuffleRadius (* $Leash 0.6)))
          (Utilities|Array|Add :TargetArray $Spawned :NewItem zed)
          (return true)))))
  (return false)
=== EventGraph
(event EventBeginPlay
  (for i (range $Count)
    (call SpawnOne)))
'''.replace('ZC',CL(Z)))
write(sp,'UserConstructionScript','''(fn ConstructionScript ()
  (Components|Box|SetBoxExtent :self $Area :InBoxExtent $BoxSize :bUpdateOverlaps false))''')
log('spawner errs %s'%serrs); BEL.compile_blueprint(sp); sd=unreal.get_default_object(sp.generated_class())
for k,v in dict(Count=6,BoxSize=unreal.Vector(500,500,150),MinSpacing=180.0).items(): sd.set_editor_property(k,v)   # new variables' defaults do not stick on their own
ok=done(sp) and ok and not serrs
# ---- hero noise: loudness keeps its old meaning (1.0 = heard 1200 cm; walk 0.25 = 300 cm, run 1.0 = 1200 cm, doors, shoves,
# landing and hiding unchanged). Zombie hearing is now 700 and Unreal scales both the hearing range and MaxRange by loudness,
# so EmitNoise reports Loudness x 1200/700 with MaxRange 700.
hm=load(G+"/Player/BPC_HeroMovement")
NV=dict(NoiseWalk=0.25,NoiseRun=1.0,NoiseRange=700.0,NoiseScale=1200.0/700.0)
vars(hm,"""
NoiseScale float 1200.0/700.0   # loudness 1.0 is heard 1200 cm away with the zombies' 700 cm hearing
NoiseRange float 700.0          # the zombies' hearing range
""")
herrs=funcs(hm,"""
=== EmitNoise | Loudness:float
  (set LastNoise Loudness)
  (if (> Loudness 0.0)
    (bind loc (Transformation|GetActorLocation :self $Hero))
    (bind loud (* Loudness $NoiseScale))
    (bind rad (* loud $NoiseRange))
    (AI|Perception|ReportNoiseEvent :NoiseLocation loc :Loudness loud :Instigator $Hero :MaxRange $NoiseRange :Tag \"Noise\")
    (if $DebugNoise
      (Rendering|Debug|DrawDebugSphere :Center loc :Radius rad :Segments 24 :LineColor \"(R=1.0,G=0.6,B=0.1,A=1.0)\" :Duration 0.6 :Thickness 2.0)))
""")
log("hero noise errs %s"%herrs); BEL.compile_blueprint(hm); hd=unreal.get_default_object(hm.generated_class())
for k,v in NV.items(): hd.set_editor_property(k,v)
ok=done(hm) and ok and not herrs
hb=load("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"); ht=comp(hb,hm.generated_class(),"HeroMovement")   # the hero keeps its own copy of these values
for k,v in NV.items(): ht.set_editor_property(k,v)
ok=done(hb) and ok
# ---- sneak key: Left Ctrl only (C is IA_TorchLower; an earlier run of this script mapped it to sneak too) ----
mapkeys(remove=[('IA_Sneak','C')])
# ---- level: remove the placed Shamblers, add spawners --------------------
if 'nolevel' not in ARGS:
    EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); V=unreal.Vector
    zc=z.generated_class(); sc=sp.generated_class()
    old=[a for a in EA.get_all_level_actors() if a.get_class() in (zc,sc)]; log('removing %s'%[a.get_actor_label() for a in old]); EA.destroy_actors(old)
    #        label                 centre                 box half-size          count threat keep clear (respawn door)    radius
    SP=[('Spawner_Courtyard_A',V(0,100,60),       V(920,850,160),  8, 0, V(0,-1000,0),    550),
        ('Spawner_Courtyard_B',V(0,100,60),       V(920,850,160),  4, 1, V(0,-1000,0),    550),
        ('Spawner_Kitchen',    V(-1645,0,60),     V(560,570,160),  6, 0, V(-1000,0,0),    450),
        ('Spawner_Chapel',     V(1610,-150,60),   V(560,740,160),  6, 0, V(1000,0,0),     450),
        ('Spawner_Cellar_A',   V(0,1420,-240),    V(920,720,140),  4, 1, V(0,1000,-300),  450),
        ('Spawner_Cellar_B',   V(0,1420,-240),    V(920,720,140),  4, 2, V(0,1000,-300),  450)]
    for lab,ctr,box,n,th,kc,kr in SP:
        a=EA.spawn_actor_from_class(sc,ctr,unreal.Rotator()); a.set_actor_label(lab,False); a.set_folder_path('Gameplay/Zombies')
        for k,v in dict(Count=n,BoxSize=box,Threat=th,KeepClear=kc,KeepClearRadius=float(kr),MinSpacing=180.0).items(): a.set_editor_property(k,v)
        log('%s: %d zombies, threat %d, box %s'%(lab,n,th,[round(x) for x in box.to_tuple()]))
    log('level saved %s'%LES.save_current_level())
log('all ok %s'%ok)
