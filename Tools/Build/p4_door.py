# Doors: hinge swings away from whoever opens it. Doors never cut the navmesh; hunting zombies lean on a closed door and it gives way.
I=G+'/Interact/'; Z=G+'/AI/BP_Zombie_Shambler'; ZC=Z+'.BP_Zombie_Shambler_C'; SFX=lambda n: G+'/Audio/SFX_PH_%s.SFX_PH_%s'%(n,n); ATT=G+'/Audio/ATT_PH_Prop.ATT_PH_Prop'
d=load(I+'BP_Door'); V=unreal.Vector
hg=comp(d,unreal.SceneComponent,'Hinge','Root'); setprops(hg,relative_location=V(-90,0,0))
for n,loc,sc,mat in (('Panel',V(90,0,149),V(1.78,.12,2.97),'MI_PH_Wood'),('Bolt',V(160,0,110),V(.12,.22,.12),'MI_PH_Metal')):
    p=comp(d,unreal.StaticMeshComponent,n,'Hinge'); setprops(p,static_mesh=load(G+'/Placeholder/SM_PH_Cube'),relative_location=loc,relative_scale3d=sc,can_ever_affect_navigation=False); p.set_material(0,load(G+'/Placeholder/'+mat))
    if n=='Bolt': p.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
# iron bars across the door, on both faces, only while it is locked
BARS=('BarLow','BarHigh','Padlock')
for n,loc,sc in (('BarLow',V(90,0,85),V(1.95,.24,.13)),('BarHigh',V(90,0,190),V(1.95,.24,.13)),('Padlock',V(90,0,137),V(.26,.3,.3))):
    p=comp(d,unreal.StaticMeshComponent,n,'Hinge'); setprops(p,static_mesh=load(G+'/Placeholder/SM_PH_Cube'),relative_location=loc,relative_scale3d=sc,can_ever_affect_navigation=False,visible=False); p.set_material(0,ph_mat('MI_PH_Iron',(.34,.35,.38,1),.45)); p.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
cdp=unreal.get_default_object(d.generated_class())
BEL.compile_blueprint(d); BT_inv(d); vars(d,'NoiseRangeDoor float 1200.0\nUnlockedOnce bool False')
e=funcs(d,'''
=== SwingFrom | Where:Vector
  (bind side (Math|Vector|DotProduct (- Where (Transformation|GetActorLocation)) (Math|Vector|GetForwardVector :InRot (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw (+ 90.0 (.yaw (Transformation|GetActorRotation)))))))
  (set IsOpen true)
  (set TargetYaw (select (> side 0.0) (- $OpenYaw) $OpenYaw))
  (call StartSwing)
=== StartSwing
  (Audio|PlaySoundatLocation :Sound "%(open)s" :Location (Transformation|GetActorLocation) :AttenuationSettings "%(att)s")
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Swing" :Time 0.016 :bLooping true)
=== Swing
  (set CurYaw (Math|Interpolation|FInterptoConstant :Current $CurYaw :Target $TargetYaw :DeltaTime (Utilities|Time|GetWorldDeltaSeconds) :InterpSpeed $DoorSpeed))
  (Transformation|SetRelativeRotation :self $Hinge :NewRotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw $CurYaw))
  (if (< (Math|Float|Absolute(Float) (- $CurYaw $TargetYaw)) 0.1)
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "Swing"))
=== CloseDoor
  (set IsOpen false)
  (set TargetYaw 0.0)
  (call StartSwing)
=== ShowBars
  (Rendering|SetVisibility :self $BarLow :bNewVisibility $Locked)
  (Rendering|SetVisibility :self $BarHigh :bNewVisibility $Locked)
  (Rendering|SetVisibility :self $Padlock :bNewVisibility $Locked)
=== Unlock
  (set Locked false)
  (call ShowBars)
=== CheckZombie | Zed:%(Z)s
  (if (and (and (== (Class|BPZombieShambler|GetAIState :self Zed) 2) (not (Class|BPZombieShambler|GetStunned :self Zed))) (< (Math|Vector|VectorLengthXY (- (Transformation|GetActorLocation :self Zed) (Transformation|GetActorLocation))) 130.0))
    (set ZombieWait (+ $ZombieWait 0.4))
    (if (> $ZombieWait $ZombieOpenSeconds)
      (set ZombieWait 0.0)
      (call SwingFrom :Where (Transformation|GetActorLocation :self Zed))))
=== ZombieCheck
  (if (and (not $IsOpen) (and (not $Locked) (not $ZombieProof)))
    (for a (Actor|GetAllActorsOfClass :ActorClass "%(ZC)s")
      (bind zed (Utilities|Casting|CastToBP_Zombie_Shambler :Object a)
        (:then (call CheckZombie :Zed zed)))))
=== EventGraph
(event EventBeginPlay
  (call ShowBars)
  (Transformation|AttachComponentToComponent :self $Glint :Parent $Hinge :LocationRule "KeepWorld" :RotationRule "KeepWorld" :ScaleRule "KeepWorld")
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ZombieCheck" :Time 0.4 :bLooping true))
'''%dict(open=SFX('Door_Open'),att=ATT,Z=Z,ZC=ZC))
try: write(d,'Interact','''(fn Interact (Who)
  (bind wl (Transformation|GetActorLocation :self Who))
  (if $Locked
    (Audio|PlaySoundatLocation :Sound "%s" :Location (Transformation|GetActorLocation) :AttenuationSettings "%s")
    (Class|BPCHeroMovement|EmitNoise :self (Class|BPThirdPersonCharacter|GetHeroMovement :self Who) :Loudness 0.2)
    (return false)
    (else
      (Class|BPCHeroMovement|EmitNoise :self (Class|BPThirdPersonCharacter|GetHeroMovement :self Who) :Loudness $DoorNoise)
      (if $IsOpen
        (call CloseDoor)
        (else (call SwingFrom :Where wl)))
      (return true))))'''%(SFX('Door_Locked'),ATT))
except Exception as x: e.append(str(x))
for x in e: log('ERR '+x)
gl=None
defaults(d); done(d)
