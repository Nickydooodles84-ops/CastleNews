# Phase 4b: logic for interaction, hiding, shove, throwing, doors. Run p4_shell.py first.
I=G+'/Interact/'; HERO='/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'; C=lambda p: p+'.'+p.rsplit('/',1)[1]+'_C'; SFX=lambda n: G+'/Audio/SFX_PH_%s.SFX_PH_%s'%(n,n); ATT=G+'/Audio/ATT_PH_Prop.ATT_PH_Prop'
Z=G+'/AI/BP_Zombie_Shambler'; c=load(G+'/Player/BPC_Interaction'); h=load(HERO); errs=[]
def snd(n,loc='(Transformation|GetActorLocation)',vol=1.0): return '(Audio|PlaySoundatLocation :Sound "%s" :Location %s :VolumeMultiplier %s :AttenuationSettings "%s")'%(SFX(n),loc,vol,ATT)
# ---------------- hide spot components
hs=load(I+'BP_HideSpot'); V=unreal.Vector; R=lambda p=0,y=0,r=0: unreal.Rotator(roll=r,pitch=p,yaw=y)
cam=comp(hs,unreal.CameraComponent,'HideCam','Root'); setprops(cam,relative_location=V(48,0,150),field_of_view=88.0)
hp=comp(hs,unreal.SceneComponent,'HidePoint','Root'); setprops(hp,relative_location=V(0,0,92)); ep=comp(hs,unreal.SceneComponent,'ExitPoint','Root'); setprops(ep,relative_location=V(115,0,92))
for n,y in (('SlatL',-19),('SlatR',19)):
    s=comp(hs,unreal.StaticMeshComponent,n,'Root'); setprops(s,static_mesh=load(G+'/Placeholder/SM_PH_Cube'),relative_location=V(66,y,150),relative_scale3d=V(.01,.28,.9),visible=False,cast_shadow=False); s.set_material(0,load(G+'/Placeholder/MI_PH_Black')); s.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
BEL.compile_blueprint(hs); BT_inv(hs)
# ---------------- throwable physics template
th=load(I+'BP_Throwable')
# ---------------- component on the hero
vars(c,'''
Hero %s
Reach float 170.0
GlintRange float 320.0
Focus %s
Cand %s
HasFocus bool False
HasCand bool False
BestScore float 0.0
Hiding bool False
Spot %s
PrevView /Script/Engine.Actor
SnuffedByHide bool False
BreathLoudness float 0.13
BreathEvery float 2.5
Held %s
HasHeld bool False
Aiming bool False
ThrowSpeed float 850.0
ThrowUp float 260.0
ShoveRange float 175.0
ShoveCone float 0.45
ShovePush float 430.0
ShoveCooldown float 2.0
NextShove float 0.0
ShovesLanded int 0
CarriedItems string ""
'''%(HERO,I+'BP_InteractBase',I+'BP_InteractBase',I+'BP_HideSpot',I+'BP_Throwable')); defaults(c)
PC='(Game|GetPlayerController :PlayerIndex 0)'; HM='(Class|BPThirdPersonCharacter|GetHeroMovement :self $Hero)'; TC='(Class|BPThirdPersonCharacter|GetTorchController :self $Hero)'
errs+=funcs(c,'''
=== ViewForward | | F:Vector
  (bind rot (Pawn|GetControlRotation :self %(PC)s))
  (return (Math|Vector|GetForwardVector :InRot (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw (.yaw rot))))
=== Clear | It:%(IB)s Goal:Vector | Ok:bool
  (bind (res hit) (Collision|LineTraceByChannel :Start (Transformation|GetActorLocation :self $Hero) :End Goal :TraceChannel "TraceTypeQuery1" :bIgnoreSelf true))
  (bind (block init time dist2 loc imp nrm inrm mat hitactor) (Collision|BreakHitResult :Hit res))
  (return (or (not hit) (== hitactor It)))
=== Consider | It:%(IB)s
  (bind goal (Transformation|GetWorldLocation :self (Class|BPInteractBase|GetGlint :self It)))
  (bind to (- goal (Transformation|GetActorLocation :self $Hero)))
  (bind dist (Math|Vector|VectorLengthXY to))
  (if (or $Hiding (> dist $GlintRange))
    (Class|BPInteractBase|SetGlint :self It :On false)
    (else
      (bind ok (Class|BPIInteractable|CanInteract(Message) :self It :Who $Hero))
      (Class|BPInteractBase|SetGlint :self It :On ok)
      (bind facing (Math|Vector|DotProduct (Math|Vector|Normalize (* to (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 0.0))) (call ViewForward)))
      (bind score (* dist (- 1.7 facing)))
      (if (and (and ok (< dist (+ $Reach (Class|BPInteractBase|GetExtraReach :self It)))) (and (< score $BestScore) (> facing -0.35)))
        (if (call Clear :It It :Goal goal)
          (set BestScore score)
          (set Cand It)
          (set HasCand true))))))
=== Scan
  (set BestScore 9999.0)
  (set HasCand false)
  (for a (Actor|GetAllActorsOfClass :ActorClass "%(IBC)s")
    (bind it (Utilities|Casting|CastToBP_InteractBase :Object a)
      (:then (call Consider :It it))))
  (set HasFocus $HasCand)
  (set Focus $Cand)
=== EnterHide | NewSpot:%(HS)s
  (set Hiding true)
  (set Spot NewSpot)
  (Class|BPThirdPersonCharacter|SetIsHidden :self $Hero :IsHidden true)
  (Class|BPCHeroMovement|EmitNoise :self %(HM)s :Loudness 0.25)
  (set SnuffedByHide (> (Class|BPCTorchController|GetTorchVisibility :self %(TC)s) 0.01))
  (if $SnuffedByHide
    (Class|BPCTorchController|ToggleSnuff :self %(TC)s))
  (Pawn|Components|CharacterMovement|DisableMovement :self (Class|Character|GetCharacterMovement :self $Hero))
  (Collision|SetActorEnableCollision :self $Hero :bNewActorEnableCollision false)
  (Transformation|SetActorLocation :self $Hero :NewLocation (Transformation|GetWorldLocation :self (Class|BPHideSpot|GetHidePoint :self NewSpot)) :bTeleport true)
  (Rendering|SetActorHiddenInGame :self $Hero :bNewHidden true)
  (Class|BPHideSpot|SetOccupiedState :self NewSpot :On true)
  (set PrevView (Pawn|GetViewTarget :self %(PC)s))
  (Game|Player|SetViewTargetwithBlend :self %(PC)s :NewViewTarget NewSpot :BlendTime 0.35)
  (Audio|PlaySound2D :Sound "%(sHide)s" :VolumeMultiplier 0.8)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Breathe" :Time $BreathEvery :bLooping true)
=== Breathe
  (Class|BPCHeroMovement|EmitNoise :self %(HM)s :Loudness $BreathLoudness)
=== ExitHide
  (if $Hiding
    (set Hiding false)
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "Breathe")
    (Class|BPHideSpot|SetOccupiedState :self $Spot :On false)
    (Transformation|SetActorLocation :self $Hero :NewLocation (Transformation|GetWorldLocation :self (Class|BPHideSpot|GetExitPoint :self $Spot)) :bTeleport true)
    (Collision|SetActorEnableCollision :self $Hero :bNewActorEnableCollision true)
    (Rendering|SetActorHiddenInGame :self $Hero :bNewHidden false)
    (Pawn|Components|CharacterMovement|SetMovementMode :self (Class|Character|GetCharacterMovement :self $Hero) :NewMovementMode "MOVE_Walking")
    (Class|BPThirdPersonCharacter|SetIsHidden :self $Hero :IsHidden false)
    (Game|Player|SetViewTargetwithBlend :self %(PC)s :NewViewTarget $PrevView :BlendTime 0.3)
    (Audio|PlaySound2D :Sound "%(sHide)s" :VolumeMultiplier 0.8)
    (if $SnuffedByHide
      (Class|BPCTorchController|ToggleSnuff :self %(TC)s)))
=== AddItem | Item:string
  (set CarriedItems (Utilities|String|Append :A $CarriedItems :B (Utilities|String|Append :A Item :B "|")))
  (Audio|PlaySound2D :Sound "%(sPick)s")
=== HasItem | Item:string | Has:bool
  (return (Utilities|String|Contains :SearchIn $CarriedItems :Substring Item))
=== TakeThrowable | T:%(TH)s | Ok:bool
  (if $HasHeld
    (return false)
    (else
      (set HasHeld true)
      (set Held T)
      (Transformation|AttachActorToComponent :self T :Parent (Class|Character|GetMesh :self $Hero) :SocketName "CC_Base_R_Hand" :LocationRule "SnapToTarget" :RotationRule "KeepWorld" :ScaleRule "KeepWorld")
      (Audio|PlaySound2D :Sound "%(sPick)s")
      (return true)))
=== ThrowFrom | | P:Vector
  (bind f (call ViewForward))
  (return (+ (Transformation|GetActorLocation :self $Hero) (+ (* f 55.0) (Math|Vector|MakeVector :X (* -42.0 (.y f)) :Y (* 42.0 (.x f)) :Z 55.0))))
=== ThrowVelocity | | V:Vector
  (return (+ (* (Math|Vector|GetForwardVector :InRot (Pawn|GetControlRotation :self %(PC)s)) $ThrowSpeed) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z $ThrowUp)))
=== AimTick
  (bind from (call ThrowFrom))
  (bind vel (call ThrowVelocity))
  (bind (res path last did) (Game|PredictProjectilePathByTraceChannel :StartPos from :LaunchVelocity vel :bTracePath true :ProjectileRadius 8.0 :TraceChannel "ECC_Visibility" :SimFrequency 15.0 :MaxSimTime 3.0))
  (bind (blk ini tim dst hl imp) (Collision|BreakHitResult :Hit res))
  (Transformation|SetWorldLocation :self (Class|BPThirdPersonCharacter|GetAimMarker :self $Hero) :NewLocation (+ (select did imp last) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 2.0)) :bTeleport true)
=== AimStart
  (if (and $HasHeld (and (not $Aiming) (not $Hiding)))
    (set Aiming true)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "AimTick" :Time 0.033 :bLooping true)
    (Rendering|SetVisibility :self (Class|BPThirdPersonCharacter|GetAimMarker :self $Hero) :bNewVisibility true))
=== AimRelease
  (if $Aiming
    (set Aiming false)
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "AimTick")
    (Rendering|SetVisibility :self (Class|BPThirdPersonCharacter|GetAimMarker :self $Hero) :bNewVisibility false)
    (if $HasHeld
      (set HasHeld false)
      (Class|BPThrowable|Launch :self $Held :From (call ThrowFrom) :Velocity (call ThrowVelocity))
      (Audio|PlaySound2D :Sound "%(sThrow)s")))
=== ShoveOne | Zed:%(Z)s Fwd:Vector
  (bind to (- (Transformation|GetActorLocation :self Zed) (Transformation|GetActorLocation :self $Hero)))
  (bind dir (Math|Vector|Normalize (* to (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 0.0))))
  (if (and (and (not (Class|BPZombieShambler|GetDormant :self Zed)) (< (Math|Vector|VectorLengthXY to) $ShoveRange)) (> (Math|Vector|DotProduct dir Fwd) $ShoveCone))
    (set ShovesLanded (+ $ShovesLanded 1))
    (Class|BPZombieShambler|Stun :self Zed :Push (+ (* dir $ShovePush) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 130.0))))
=== Shove
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (if (and (and (not $Hiding) (> now $NextShove)) (not (Class|BPThirdPersonCharacter|GetIsDown :self $Hero)))
    (set NextShove (+ now $ShoveCooldown))
    (bind fwd (call ViewForward))
    (Transformation|SetActorRotation :self $Hero :NewRotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw (.yaw (Pawn|GetControlRotation :self %(PC)s))) :bTeleportPhysics true)
    (Character|LaunchCharacter :self $Hero :LaunchVelocity (* fwd 220.0) :bXYOverride true)
    (Audio|PlaySound2D :Sound "%(sShove)s")
    (Class|BPCHeroMovement|EmitNoise :self %(HM)s :Loudness 0.3)
    (for a (Actor|GetAllActorsOfClass :ActorClass "%(ZC)s")
      (bind zed (Utilities|Casting|CastToBP_Zombie_Shambler :Object a)
        (:then (call ShoveOne :Zed zed :Fwd fwd)))))
=== TryInteract
  (if $Hiding
    (call ExitHide)
    (else
      (if (and $HasFocus (not (Class|BPThirdPersonCharacter|GetIsDown :self $Hero)))
        (Class|BPIInteractable|Interact(Message) :self $Focus :Who $Hero)
        (call Scan))))
=== EventGraph
(event EventBeginPlay
  (bind ch (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object (Components|GetOwner))
    (:then
      (set Hero ch)
      (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Scan" :Time 0.12 :bLooping true))))
'''%dict(PC=PC,HM=HM,TC=TC,IB=I+'BP_InteractBase',IBC=C(I+'BP_InteractBase'),HS=I+'BP_HideSpot',TH=I+'BP_Throwable',Z=Z,ZC=C(Z),sHide=SFX('Hide'),sPick=SFX('Pickup'),sThrow=SFX('Throw'),sShove=SFX('Shove')))if 'comp' in ARGS else []
IC='(Class|BPThirdPersonCharacter|GetInteraction :self Who)'
# ---------------- children
if 'kids' in ARGS:
    errs+=funcs(hs,'''
=== SetOccupiedState | On:bool
  (set Occupied On)
  (bind vis (and On $ShowsSlats))
  (Rendering|SetVisibility :self $SlatL :bNewVisibility vis)
  (Rendering|SetVisibility :self $SlatR :bNewVisibility vis)
''')
    errs+=funcs(th,'''
=== Launch | From:Vector Velocity:Vector
  (Transformation|DetachFromActor :LocationRule "KeepWorld" :RotationRule "KeepWorld" :ScaleRule "KeepWorld")
  (Transformation|SetActorLocation :NewLocation From :bTeleport true)
  (set Thrown true)
  (Collision|SetCollisionEnabled :self $Mesh :NewType "QueryAndPhysics")
  (Physics|SetNotifyRigidBodyCollision :self $Mesh :bNewNotifyRigidBodyCollision true)
  (Physics|SetSimulatePhysics :self $Mesh :bSimulate true)
  (Physics|SetPhysicsLinearVelocity :self $Mesh :NewVel Velocity)
=== Impact
  (if $Thrown
    (set Thrown false)
    (bind loc (Transformation|GetWorldLocation :self $Mesh))
    (AI|Perception|ReportNoiseEvent :NoiseLocation loc :Loudness $NoiseLoudness :Instigator (Game|GetPlayerCharacter :PlayerIndex 0) :MaxRange $NoiseRange :Tag "Noise")
    (Audio|PlaySoundatLocation :Sound $BreakSound :Location loc :AttenuationSettings "'''+ATT+'''")
    (Physics|SetSimulatePhysics :self $Mesh :bSimulate false)
    (Collision|SetCollisionEnabled :self $Mesh :NewType "NoCollision")
    (Rendering|SetVisibility :self $Mesh :bNewVisibility false))
''')
    for b,t in ((load(I+'BP_TaskItem'),'''(fn Interact (Who)
  (set Taken true)
  (set Enabled false)
  (Class|BPCInteraction|AddItem :self %s :Item $ItemId)
  (Rendering|SetActorHiddenInGame :bNewHidden true)
  (Collision|SetActorEnableCollision :bNewActorEnableCollision false)
  (return true))'''%IC),(hs,'''(fn Interact (Who)
  (Class|BPCInteraction|EnterHide :self %s :NewSpot self)
  (return true))'''%IC),(th,'''(fn Interact (Who)
  (bind ok (Class|BPCInteraction|TakeThrowable :self %s :T self))
  (if ok
    (set Enabled false)
    (Collision|SetCollisionEnabled :self $Mesh :NewType "NoCollision"))
  (return ok))'''%IC)):
        try: write(b,'Interact',t)
        except Exception as e: errs.append(str(e))
    try: write(th,'CanInteract','(fn CanInteract (Who)\n  (return (and $Enabled (not (Class|BPCInteraction|GetHasHeld :self %s)))))'%IC)
    except Exception as e: errs.append(str(e))
    try: write(th,'EventGraph','(event Collision|EventHit (MyComp Other OtherComp SelfMoved HitLocation HitNormal NormalImpulse Hit)\n  (call Impact))')
    except Exception as e: errs.append(str(e))
    var(th,'BreakSound','/Script/Engine.SoundBase',load(G+'/Audio/SFX_PH_Pot_Break')); defaults(th)
for e in errs: log('ERR '+e)
done(*( [c] if 'comp' in ARGS else [hs,load(I+'BP_TaskItem'),th]))
