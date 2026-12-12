# Phase 3b: hero stealth flags, patrol path, zombie body, controller brain, StateTree
AI=G+'/AI'; M='/Game/Characters/Mannequins/'; SFX=G+'/Audio/SFX_PH_'; HERO='/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'
h=load(HERO)
vars(h,'''
IsHidden bool False
InSafeZone bool False
IsDown bool False
'''); defaults(h); done(h)
Z=AI+'/BP_Zombie_Shambler'; C=AI+'/BP_ShamblerController'; PP=AI+'/BP_PatrolPath'
z=load(Z); c=load(C); pp=load(PP)
comp(pp,unreal.SplineComponent,'Path').set_editor_property('closed_loop',True); done(pp)
# ---- body -------------------------------------------------------------
vars(z,'''
Patrol %s
PatrolSpeed float 40.0
SearchSpeed float 60.0
HuntSpeed float 100.0
SightMin float 150.0
SightMax float 1000.0
DetectSlow float 0.5
DetectFast float 2.5
AlertDecay float 0.25
LoseSightSeconds float 4.0
GiveUpSeconds float 9.0
IdleMin float 1.5
IdleMax float 4.0
AttackRange float 125.0
AttackWindup float 0.45
AttackReach float 165.0
AttackCooldown float 2.5
AttackDamage float 1.0
LungeSpeed float 320.0
StunSeconds float 1.5
AIState int 0
Stunned bool False
Attacking bool False
HitsLanded int 0
NextAttack float 0.0
ThreatLevel int 0
Dormant bool False
DebugText bool False
'''%PP)
for n,s in (('SndUnaware','Zombie_Unaware'),('SndSuspicious','Zombie_Suspicious'),('SndHunting','Zombie_Hunting'),('SndAttack','Zombie_Attack'),('SndStunned','Zombie_Stunned')): var(z,n,'/Script/Engine.SoundBase',load(SFX+s))
for n,s in (('AnimAttack','Anims/Unarmed/Attack/MM_Attack_01'),('AnimStun','Anims/Rifle/HitReact/MM_HitReact_Front_Hvy_01')): var(z,n,'/Script/Engine.AnimSequenceBase',load(M+s))
v=comp(z,unreal.AudioComponent,'Voice'); setprops(v,auto_activate=False,attenuation_settings=load(G+'/Audio/ATT_PH_Zombie'))
b=comp(z,unreal.StaticMeshComponent,'PropBucket','Mesh')
d=comp(z,unreal.TextRenderComponent,'DebugLabel')
errs=funcs(z,'''
=== SetVoice | Snd:/Script/Engine.SoundBase
  (Audio|Components|Audio|SetSound :self $Voice :NewSound Snd)
  (Audio|Components|Audio|Play :self $Voice :StartTime (Math|Random|RandomFloatinRange :Min 0.0 :Max 1.5))
=== SetReach | Amount:float
  (bind an (Utilities|Casting|CastToABP_Shambler :Object (Components|SkeletalMesh|GetAnimInstance :self (Variables|Character|GetMesh)))
    (:then (Class|ABPShambler|SetReachTarget :self an :ReachTarget Amount)))
=== ShowState | NewState:int
  (set AIState NewState)
  (bind mv (Variables|Character|GetCharacterMovement))
  (Class|CharacterMovementComponent|SetMaxWalkSpeed :self mv :MaxWalkSpeed (select (== NewState 2) $HuntSpeed (select (== NewState 1) $SearchSpeed $PatrolSpeed)))
  (call SetVoice :Snd (select (== NewState 2) $SndHunting (select (== NewState 1) $SndSuspicious $SndUnaware)))
  (call SetReach :Amount (select (== NewState 2) 1.0 0.0))
  (Rendering|Components|TextRender|SetText :self $DebugLabel :Value (select (== NewState 2) "HUNTING" (select (== NewState 1) "SUSPICIOUS" "unaware")))
  (Rendering|SetVisibility :self $DebugLabel :bNewVisibility $DebugText)
=== AttackHit
  (bind hero (Game|GetPlayerCharacter :PlayerIndex 0))
  (bind to (- (Transformation|GetActorLocation :self hero) (Transformation|GetActorLocation)))
  (if (and (not $Stunned) (and (< (Math|Vector|VectorLengthXY to) $AttackReach) (> (Math|Vector|DotProduct (Math|Vector|Normalize to) (Transformation|GetActorForwardVector)) 0.3)))
    (set HitsLanded (+ $HitsLanded 1))
    (Game|Damage|ApplyDamage :DamagedActor hero :BaseDamage $AttackDamage :EventInstigator (Pawn|GetController) :DamageCauser self))
=== AttackEnd
  (set Attacking false)
=== TryAttack | | Started:bool
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (if (or $Stunned (or $Attacking (< now $NextAttack)))
    (return false)
    (else
      (set Attacking true)
      (set NextAttack (+ now $AttackCooldown))
      (Animation|Montage|PlaySlotAnimationasDynamicMontage :self (Components|SkeletalMesh|GetAnimInstance :self (Variables|Character|GetMesh)) :Asset $AnimAttack :SlotNodeName "DefaultSlot" :InPlayRate 0.9)
      (Audio|PlaySoundatLocation :Sound $SndAttack :Location (Transformation|GetActorLocation) :AttenuationSettings "/Game/CastleNews/Audio/ATT_PH_Zombie.ATT_PH_Zombie")
      (bind fwd (Transformation|GetActorForwardVector))
      (Character|LaunchCharacter :LaunchVelocity (* fwd $LungeSpeed) :bXYOverride true)
      (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AttackHit" :Time $AttackWindup)
      (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AttackEnd" :Time 1.1)
      (return true)))
=== StunEnd
  (set Stunned false)
  (call ShowState :NewState $AIState)
=== Stun | Push:Vector
  (set Stunned true)
  (set Attacking false)
  (Components|Movement|StopMovementImmediately :self (Variables|Character|GetCharacterMovement))
  (Character|LaunchCharacter :LaunchVelocity Push :bXYOverride true :bZOverride true)
  (Animation|Montage|PlaySlotAnimationasDynamicMontage :self (Components|SkeletalMesh|GetAnimInstance :self (Variables|Character|GetMesh)) :Asset $AnimStun :SlotNodeName "DefaultSlot" :InPlayRate 0.6)
  (call SetVoice :Snd $SndStunned)
  (call SetReach :Amount 0.0)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "StunEnd" :Time $StunSeconds)
=== SetDormant | NewDormant:bool
  (set Dormant NewDormant)
  (Rendering|SetActorHiddenInGame :bNewHidden NewDormant)
  (Collision|SetActorEnableCollision :bNewActorEnableCollision (not NewDormant))
  (if NewDormant
    (Audio|Components|Audio|Stop :self $Voice)
    (else (call ShowState :NewState $AIState)))
''')
defaults(z); cd=unreal.get_default_object(z.generated_class())
me=cd.mesh; setprops(me,skeletal_mesh_asset=load(M+'Meshes/SKM_Manny_Simple'),relative_location=unreal.Vector(0,0,-90),relative_rotation=unreal.Rotator(roll=0,pitch=0,yaw=-90)); me.set_anim_instance_class(load(AI+'/ABP_Shambler').generated_class())
for i in (0,1): me.set_material(i,load(G+'/Placeholder/MI_PH_Shambler'))
cap=cd.capsule_component; setprops(cap,capsule_half_height=90.0,capsule_radius=34.0)
for x in (me,cap): x.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA,unreal.CollisionResponseType.ECR_IGNORE)
setprops(cd,use_controller_rotation_yaw=False,auto_possess_ai=unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED)
mv=cd.character_movement; setprops(mv,orient_rotation_to_movement=True,rotation_rate=unreal.Rotator(roll=0,pitch=0,yaw=150),max_acceleration=400.0,braking_deceleration_walking=600.0,max_walk_speed=40.0,use_rvo_avoidance=True)
setprops(b,static_mesh=load(G+'/Placeholder/SM_PH_Bucket'),relative_scale3d=unreal.Vector(.26,.26,.22)); b.set_material(0,load(G+'/Placeholder/MI_PH_Metal')); b.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
b.set_editor_property('attach_socket_name','head') if 0 else None
setprops(d,relative_location=unreal.Vector(0,0,125),horizontal_alignment=unreal.HorizTextAligment.EHTA_CENTER,world_size=22.0,visible=False)
write(z,'ConstructionScript' if 0 else 'UserConstructionScript','''(fn ConstructionScript ()
  (Transformation|AttachComponentToComponent :self $PropBucket :Parent (Variables|Character|GetMesh) :SocketName "head" :LocationRule "KeepRelative" :RotationRule "KeepRelative" :ScaleRule "KeepRelative"))''')
setprops(b,relative_location=unreal.Vector(16,0,0),relative_rotation=unreal.Rotator(roll=0,pitch=90,yaw=0))
# ---- controller -------------------------------------------------------
vars(c,'''
Z %s
Hero %s
Torch %s
CurState int 0
DesiredState int 0
Alert float 0.0
LastKnown Vector
SeenAt float -99.0
EnteredAt float 0.0
ArrivedAt float -1.0
PatrolIndex int 0
WaitUntil float 0.0
LookSign float 1.0
NextLook float 0.0
Seeing bool False
MoveIssuedAt float 0.0
SuspiciousAt float 0.25
ThinkInterval float 0.2
NoiseAlert float 0.35
NoiseInstantRange float 180.0
TimesSpotted int 0
BreathHeardAt float -99.0
FoundHidden bool False
'''%(Z,HERO,G+'/Player/Torch/BPC_TorchController'))
per=comp(c,unreal.AIPerceptionComponent,'Perception'); st=comp(c,unreal.StateTreeAIComponent,'Brain')
def sense(k,**kw):
    s=unreal.new_object(k,outer=per); a=unreal.AISenseAffiliationFilter(); setprops(a,detect_enemies=True,detect_friendlies=True,detect_neutrals=True); s.set_editor_property('detection_by_affiliation',a); setprops(s,**kw); return s
per.set_editor_property('senses_config',[sense(unreal.AISenseConfig_Sight,sight_radius=1100.0,lose_sight_radius=1200.0,peripheral_vision_angle_degrees=42.0,max_age=3.0),sense(unreal.AISenseConfig_Hearing,hearing_range=1200.0,max_age=3.0)])
per.set_editor_property('dominant_sense',unreal.AISense_Sight)
errs+=funcs(c,'''
=== Now | | T:float
  (return (Utilities|Time|GetGameTimeinSeconds))
=== DistToHero | | D:float
  (return (Math|Vector|VectorLengthXY (- (Transformation|GetActorLocation :self $Hero) (Transformation|GetActorLocation :self $Z))))
=== SightRange | | R:float
  (return (Math|Float|Lerp :A (Class|BPZombieShambler|GetSightMin :self $Z) :B (Class|BPZombieShambler|GetSightMax :self $Z) :Alpha (Class|BPCTorchController|GetTorchVisibility :self $Torch)))
=== CanSeeHero | | Sees:bool
  (if (or (Class|BPThirdPersonCharacter|GetIsHidden :self $Hero) (or (Class|BPThirdPersonCharacter|GetInSafeZone :self $Hero) (Class|BPThirdPersonCharacter|GetIsDown :self $Hero)))
    (return false)
    (else
      (bind dist (call DistToHero))
      (bind inview (Utilities|Array|ContainsItem (AI|Perception|GetCurrentlyPerceivedActors :self $Perception :SenseToUse "/Script/AIModule.AISense_Sight") $Hero))
      (bind close (and (== $CurState 2) (and (< dist 220.0) (Controller|LineOfSightTo :Other $Hero))))
      (return (or close (and inview (< dist (call SightRange)))))))
=== FaceMode | Looking:bool
  (bind mv (Class|Character|GetCharacterMovement :self $Z))
  (Class|CharacterMovementComponent|SetOrientRotationtoMovement :self mv :bOrientRotationToMovement (not Looking))
  (Class|CharacterMovementComponent|SetUseControllerDesiredRotation :self mv :bUseControllerDesiredRotation Looking)
=== GoTo | Dest:Vector Accept:float
  (call FaceMode :Looking false)
  (set MoveIssuedAt (call Now))
  (AI|Navigation|MoveToLocation :Dest Dest :AcceptanceRadius Accept :bAllowPartialPath true)
=== NextPatrolPoint
  (bind path (Class|BPZombieShambler|GetPatrol :self $Z))
  (Utilities|IsValid path
    (:"Is Valid"
      (bind sp (Class|BPPatrolPath|GetPath :self path))
      (set PatrolIndex (Math|Integer|%(Integer) (+ $PatrolIndex 1) (Spline|GetNumberofSplinePoints :self sp)))
      (call GoTo :Dest (Spline|GetLocationatSplinePoint :self sp :PointIndex $PatrolIndex :CoordinateSpace "World") :Accept 40.0)))
=== IsStill | | Still:bool
  (return (and (< (Math|Vector|VectorLengthXY (Transformation|GetVelocity :self $Z)) 5.0) (> (- (call Now) $MoveIssuedAt) 0.8)))
=== LookAround
  (if (> (call Now) $NextLook)
    (set NextLook (+ (call Now) 1.6))
    (set LookSign (- $LookSign))
    (call FaceMode :Looking true)
    (AI|SetFocalPoint :FP (+ (Transformation|GetActorLocation :self $Z) (* (Math|Vector|RotateVectorAroundAxis :InVect (Transformation|GetActorForwardVector :self $Z) :AngleDeg (* $LookSign (Math|Random|RandomFloatinRange :Min 50.0 :Max 100.0)) :Axis (Math|Vector|MakeVector :Z 1.0)) 400.0))))
=== ThinkUnaware
  (if (> $Alert $SuspiciousAt)
    (set DesiredState 1)
    (else
      (if (and (call IsStill) (> (call Now) $WaitUntil))
        (if (< $ArrivedAt 0.0)
          (set ArrivedAt (call Now))
          (set WaitUntil (+ (call Now) (Math|Random|RandomFloatinRange :Min (Class|BPZombieShambler|GetIdleMin :self $Z) :Max (Class|BPZombieShambler|GetIdleMax :self $Z))))
          (else
            (set ArrivedAt -1.0)
            (call NextPatrolPoint)))))))
=== ThinkSuspicious
  (if (>= $Alert 1.0)
    (set DesiredState 2)
    (else
      (if (call IsStill)
        (call LookAround))
      (if (> (- (call Now) $EnteredAt) (Class|BPZombieShambler|GetGiveUpSeconds :self $Z))
        (set Alert 0.0)
        (set DesiredState 0))))
=== ThinkHunting
  (if (> (- (call Now) $SeenAt) (Class|BPZombieShambler|GetLoseSightSeconds :self $Z))
    (set Alert 0.5)
    (set DesiredState 1)
    (else
      (if (and $Seeing (< (call DistToHero) (Class|BPZombieShambler|GetAttackRange :self $Z)))
        (AI|Navigation|StopMovement)
        (call FaceMode :Looking true)
        (AI|SetFocalPoint :FP (Transformation|GetActorLocation :self $Hero))
        (Class|BPZombieShambler|TryAttack :self $Z)
        (else
          (if (not (Class|BPZombieShambler|GetAttacking :self $Z))
            (call GoTo :Dest $LastKnown :Accept 50.0)))))))
=== Think
  (if (or (Class|BPZombieShambler|GetStunned :self $Z) (Class|BPZombieShambler|GetDormant :self $Z))
    (return)
    (else
      (set Seeing (call CanSeeHero))
      (if $Seeing
        (set LastKnown (Transformation|GetActorLocation :self $Hero))
        (set SeenAt (call Now))
        (set Alert (Math|Float|Min(Float) :A 1.0 :B (+ $Alert (* $ThinkInterval (Math|Float|Lerp :A (Class|BPZombieShambler|GetDetectFast :self $Z) :B (Class|BPZombieShambler|GetDetectSlow :self $Z) :Alpha (Math|Float|Clamp(Float) :Value (/ (call DistToHero) (call SightRange)) :Min 0.0 :Max 1.0))))))
        (else
          (if (!= $CurState 2)
            (set Alert (Math|Float|Max(Float) :A 0.0 :B (- $Alert (* $ThinkInterval (Class|BPZombieShambler|GetAlertDecay :self $Z))))))))
      (if (== $CurState 2)
        (call ThinkHunting)
        (else
          (if (== $CurState 1)
            (call ThinkSuspicious)
            (else (call ThinkUnaware)))))))
=== EnterAIState | NewState:int
  (set CurState NewState)
  (set EnteredAt (call Now))
  (Class|BPZombieShambler|ShowState :self $Z :NewState NewState)
  (if (== NewState 2)
    (set TimesSpotted (+ $TimesSpotted 1))
    (Audio|PlaySound2D :Sound "/Game/CastleNews/Audio/SFX_PH_Sting_Spotted.SFX_PH_Sting_Spotted" :VolumeMultiplier 0.6)
    (else
      (if (== NewState 1)
        (call GoTo :Dest $LastKnown :Accept 60.0)
        (else
          (set ArrivedAt -1.0)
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
          (call GoTo :Dest Where :Accept 60.0)
          (else (set DesiredState 1)))))))
=== OnSensed | Actor:/Script/Engine.Actor Stimulus:struct:/Script/AIModule.AIStimulus
  (bind (age exp str loc recv tag ok) (Utilities|Struct|BreakAIStimulus :AIStimulus Stimulus))
  (if (and ok (Utilities|String|Contains :SearchIn (Utilities|String|ToString(Name) tag) :Substring "Noise"))
    (if (not (Class|BPThirdPersonCharacter|GetInSafeZone :self $Hero))
      (call HearNoise :Where loc :Loudness str)))
=== ResetBrain
  (set Alert 0.0)
  (set DesiredState 0)
  (set SeenAt -99.0)
=== EventGraph
(event EventOnPossess (PossessedPawn)
  (bind zz (Utilities|Casting|CastToBP_Zombie_Shambler :Object PossessedPawn)
    (:then
      (set Z zz)
      (Utilities|FlowControl|Delay :Duration 0.3)
      (bind hh (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object (Game|GetPlayerCharacter :PlayerIndex 0))
        (:then
          (set Hero hh)
          (set Torch (Class|BPThirdPersonCharacter|GetTorchController :self hh))
          (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Think" :Time $ThinkInterval :bLooping true :InitialStartDelayVariance 0.2)
          (AI|Logic|StartLogic :self $Brain))))))
''')
log('errs %d'%len(errs))
bind_comp_event(c,'Perception',comp(c,unreal.AIPerceptionComponent,'Perception'),'OnTargetPerceptionUpdated','OnSensed',{'Actor':'Actor','Stimulus':'Stimulus'})
defaults(c); cd.set_editor_property('ai_controller_class',c.generated_class())
# ---- StateTree task + condition --------------------------------------
t=load(AI+'/STT_ShamblerState'); vars(t,'''
StateIndex int 0
Ctrl %s
'''%C)
errs+=funcs(t,'''
=== EventGraph
(event EventEnterState (Transition)
  (bind ct (Utilities|Casting|CastToBP_ShamblerController :Object (Utilities|GetOuterObject :Object self))
    (:then
      (set Ctrl ct)
      (Class|BPShamblerController|EnterAIState :self ct :NewState $StateIndex))
    (:CastFailed (Development|PrintString :InString "STT_ShamblerState: no controller"))))
(event EventTick (DeltaTime)
  (Utilities|IsValid $Ctrl
    (:"Is Valid"
      (if (!= (Class|BPShamblerController|GetDesiredState :self $Ctrl) $StateIndex)
        (StateTree|FinishTask :bSucceeded true)))))
''')
q=bp(AI+'/STC_ShamblerWants','/Script/StateTreeModule.StateTreeConditionBlueprintBase'); vars(q,'StateIndex int 0')
log([str(x.name) for x in BT.list_functions(q)]); 
exec(open('D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/p3_cond.py',encoding='utf8').read())
done(t,q,c,z); log('TOTAL errs %d'%len(errs))
