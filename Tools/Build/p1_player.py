# Phase 1: sneak/walk/run, noise events, over-the-shoulder camera
HERO='/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'
h=load(HERO)
if 'fresh' in globals().get('ARGS',[]): EAL.delete_asset(G+'/Player/BPC_HeroMovement')
m=bp(G+'/Player/BPC_HeroMovement','/Script/Engine.ActorComponent')
vars(m,'''
Hero %s
SneakSpeed float 45.0
SpeedMult float 1.0
NoiseSneak float 0.0
NoiseWalk float 0.25
NoiseRun float 1.0
NoiseLand float 0.5
NoiseRange float 1200.0
StrideCm float 70.0
StrideAccum float 0.0
Sneaking bool False
RunHeld bool False
DebugNoise bool False
LastNoise float 0.0
MoveInterval float 0.1
HideDistance float 70.0
BodyHidden bool False
'''%HERO)
errs=funcs(m,'''
=== UpdateSpeed
  (bind base (select $Sneaking $SneakSpeed (select $RunHeld (Class|BPThirdPersonCharacter|GetRunSpeed :self $Hero) (Class|BPThirdPersonCharacter|GetWalkSpeed :self $Hero))))
  (Class|CharacterMovementComponent|SetMaxWalkSpeed :self (Class|Character|GetCharacterMovement :self $Hero) :MaxWalkSpeed (* base $SpeedMult))
=== StartRun
  (set RunHeld true)
  (set Sneaking false)
  (call UpdateSpeed)
=== StopRun
  (set RunHeld false)
  (call UpdateSpeed)
=== StartSneak
  (set Sneaking true)
  (call UpdateSpeed)
=== StopSneak
  (set Sneaking false)
  (call UpdateSpeed)
=== ToggleSneak
  (set Sneaking (not $Sneaking))
  (call UpdateSpeed)
=== SetSpeedMult | NewMult:float
  (set SpeedMult NewMult)
  (call UpdateSpeed)
=== EmitNoise | Loudness:float
  (set LastNoise Loudness)
  (if (> Loudness 0.0)
    (bind loc (Transformation|GetActorLocation :self $Hero))
    (bind rad (* Loudness $NoiseRange))
    (AI|Perception|ReportNoiseEvent :NoiseLocation loc :Loudness Loudness :Instigator $Hero :MaxRange $NoiseRange :Tag "Noise")
    (if $DebugNoise
      (Rendering|Debug|DrawDebugSphere :Center loc :Radius rad :Segments 24 :LineColor "(R=1.0,G=0.6,B=0.1,A=1.0)" :Duration 0.6 :Thickness 2.0)))
=== StepLoudness | | Loudness:float
  (bind spd (Math|Vector|VectorLengthXY (Transformation|GetVelocity :self $Hero)))
  (return (select $Sneaking $NoiseSneak (select (> spd (* 1.2 (Class|BPThirdPersonCharacter|GetWalkSpeed :self $Hero))) $NoiseRun $NoiseWalk)))
=== HideWhenClose
  (bind near (< (Math|Vector|Distance(Vector) (Camera|GetCameraLocation :self (Game|GetPlayerCameraManager :PlayerIndex 0)) (Transformation|GetActorLocation :self $Hero)) $HideDistance))
  (if (!= near $BodyHidden)
    (set BodyHidden near)
    (Rendering|SetOwnerNoSee :self (Class|Character|GetMesh :self $Hero) :bNewOwnerNoSee near)
    (Rendering|SetOwnerNoSee :self (Class|BPThirdPersonCharacter|GetTorch :self $Hero) :bNewOwnerNoSee near))
=== MoveTick
  (call HideWhenClose)
  (bind spd (Math|Vector|VectorLengthXY (Transformation|GetVelocity :self $Hero)))
  (if (and (> spd 10.0) (not (Movement|IsFalling :self (Class|Character|GetCharacterMovement :self $Hero))))
    (set StrideAccum (+ $StrideAccum (* spd $MoveInterval)))
    (if (>= $StrideAccum $StrideCm)
      (set StrideAccum 0.0)
      (call EmitNoise :Loudness (call StepLoudness))))
=== LandNoise
  (call EmitNoise :Loudness $NoiseLand)
=== EventGraph
(event EventBeginPlay
  (bind ch (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object (Components|GetOwner))
    (:then
      (set Hero ch)
      (call UpdateSpeed)
      (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "MoveTick" :Time $MoveInterval :bLooping true))))
''')
defaults(m); log('errs %d'%len(errs)); done(m)
if not errs:
    comp(h,m.generated_class(),'HeroMovement')
    BEL.compile_blueprint(h)
    mapkeys(add=[],remove=[])
    ia('IA_Sneak'); ia('IA_SneakToggle','press')
    mapkeys(add=[('IA_Sneak','LeftControl'),('IA_SneakToggle','Gamepad_LeftThumbstick'),('IA_Run','Gamepad_LeftShoulder')],remove=[('IA_Run','Gamepad_LeftThumbstick')])
    bind_input(h,'IA_Run','HeroMovement','BPCHeroMovement',{'Started':'StartRun','Completed':'StopRun'})
    bind_input(h,'IA_Sneak','HeroMovement','BPCHeroMovement',{'Started':'StartSneak','Completed':'StopSneak'})
    bind_input(h,'IA_SneakToggle','HeroMovement','BPCHeroMovement',{'Started':'ToggleSneak'})
    write(h,'EventGraph','(event EventOnLanded (Hit)\n (Class|BPCHeroMovement|LandNoise :self $HeroMovement))')
    g=BT.get_graph(h,'EventGraph')
    for n in BT.find_nodes(g):   # orphans left by the old direct speed wiring
        i=BT._get_node_info(n)
        if i.type_id in('|SetMaxWalkSpeed','|GetCharacterMovement','|GetRunSpeed','|GetWalkSpeed') and not any(p.connected_pins for p in list(i.input_pins)+list(i.output_pins) if p.type_id=='Exec'): BT.delete_node(n)
    arm=comp(h,unreal.SpringArmComponent,'CameraBoom'); cam=comp(h,unreal.CameraComponent,'FollowCamera')
    for k,v in dict(target_arm_length=165.0,socket_offset=unreal.Vector(0,42,0),target_offset=unreal.Vector(0,0,38),enable_camera_lag=True,camera_lag_speed=14.0,camera_lag_max_distance=40.0,probe_size=14.0).items(): arm.set_editor_property(k,v)
    cam.set_editor_property('field_of_view',82.0)
    done(h)
    for n in BT.find_nodes(g):
        i=BT._get_node_info(n)
        if 'IA_' in i.type_id or 'Landed' in i.type_id: log('%s -> %s'%(i.type_id,[(p.name,[BT._get_node_info(c.node).type_id for c in p.connected_pins]) for p in i.output_pins if p.connected_pins]))
bs=load('/Game/Characters/Hero/Animations/BS_Hero_Locomotion')
ss=list(bs.get_editor_property('sample_data'))
for s in ss: log('%s %s %s'%(s.get_editor_property('animation').get_name(),s.get_editor_property('sample_value').x,s.get_editor_property('rate_scale')))
log(str(bs.get_editor_property('blend_parameters')[0].export_text()))
