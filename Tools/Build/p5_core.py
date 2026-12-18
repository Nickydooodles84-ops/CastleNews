# Phase 5: hero health, checkpoints, save/respawn. One path for death and Continue: reload the level, then apply the save.
# NOTE (2026-12-18): g25_health rewrites TakeHit, Recover, Wound and Die here into 100-point health. Re-running this script brings back the
# 2-hit version: run g25_health logic ui keys after it.
HERO='/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'; CO=G+'/Core/'; I=G+'/Interact/'; V=unreal.Vector; SFX=lambda n: G+'/Audio/SFX_PH_%s.SFX_PH_%s'%(n,n); C=lambda p: p+'.'+p.rsplit('/',1)[1]+'_C'
GM,GI,SV,CP=[CO+x for x in('BP_CastleGameMode','BP_CastleGameInstance','BP_CastleSave','BP_Checkpoint')]; HH=G+'/Player/BPC_HeroHealth'; Z=G+'/AI/BP_Zombie_Shambler'
h=load(HERO); gm=load(GM); gi=load(GI); sv=load(SV); cp=load(CP); hh=load(HH); ti=load(I+'BP_TaskItem'); errs=[]
def done2(*b): return done(*b)
vars(gi,'StartFresh bool False\nSlotName string "CastleSlot"'); defaults(gi); done(gi)
# hero components (templates only; logic in BPC_HeroHealth)
comp(h,hh.generated_class(),'Health'); pp=comp(h,unreal.PostProcessComponent,'HurtPP'); s=unreal.PostProcessSettings()
for k,v in dict(vignette_intensity=1.0,color_saturation=unreal.Vector4(.6,.5,.5,1),film_grain_intensity=.6).items(): s.set_editor_property('override_'+k,True); s.set_editor_property(k,v)
setprops(pp,unbound=True,priority=20.0,blend_weight=0.0,settings=s)
au=comp(h,unreal.AudioComponent,'HurtBreath'); setprops(au,auto_activate=False,sound=load(G+'/Audio/SFX_PH_Breath_Heavy'),allow_spatialization=False); done(h)
PC='(Game|GetPlayerController :PlayerIndex 0)'
vars(hh,'''
Hero %s
MaxHits int 2
Hits int 0
InvulnSeconds float 1.2
RecoverSeconds float 45.0
LimpSlow float 0.5
LimpFast float 0.85
LimpBeat float 0.38
LimpPhase bool False
EdgeWeight float 0.0
EdgeTarget float 0.0
LastHit float -99.0
FadeSeconds float 1.6
RespawnSeconds float 2.8
Deaths int 0
GameLevel name "L_Greybox_Slice"
'''%HERO); defaults(hh)
HM='(Class|BPThirdPersonCharacter|GetHeroMovement :self $Hero)'
errs+=funcs(hh,'''
=== EdgeTick
  (set EdgeWeight (Math|Interpolation|FInterptoConstant :Current $EdgeWeight :Target $EdgeTarget :DeltaTime 0.05 :InterpSpeed 1.2))
  (Class|PostProcessComponent|SetBlendWeight :self (Class|BPThirdPersonCharacter|GetHurtPP :self $Hero) :BlendWeight $EdgeWeight)
  (if (< (Math|Float|Absolute(Float) (- $EdgeWeight $EdgeTarget)) 0.01)
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "EdgeTick"))
=== FadeEdges | Goal:float
  (set EdgeTarget Goal)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "EdgeTick" :Time 0.05 :bLooping true)
=== LimpTick
  (set LimpPhase (not $LimpPhase))
  (Class|BPCHeroMovement|SetSpeedMult :self HM_ :NewMult (select $LimpPhase $LimpSlow $LimpFast))
=== Recover
  (set Hits 0)
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "Recover")
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "LimpTick")
  (Class|BPCHeroMovement|SetSpeedMult :self HM_ :NewMult 1.0)
  (Audio|Components|Audio|Stop :self (Class|BPThirdPersonCharacter|GetHurtBreath :self $Hero))
  (call FadeEdges :Goal 0.0)
=== Wound
  (call FadeEdges :Goal 1.0)
  (Audio|Components|Audio|Play :self (Class|BPThirdPersonCharacter|GetHurtBreath :self $Hero))
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "LimpTick" :Time $LimpBeat :bLooping true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Recover" :Time $RecoverSeconds)
=== FlagFresh
  (bind inst (Utilities|Casting|CastToBP_CastleGameInstance :Object (Game|GetGameInstance))
    (:then (Class|BPCastleGameInstance|SetStartFresh :self inst :StartFresh true)))
=== Respawn
  (Game|OpenLevel(byName) :LevelName $GameLevel)
=== NewGame
  (call FlagFresh)
  (Game|OpenLevel(byName) :LevelName $GameLevel)
=== Die
  (set Deaths (+ $Deaths 1))
  (Class|BPThirdPersonCharacter|SetIsDown :self $Hero :IsDown true)
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "Recover")
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "LimpTick")
  (Input|DisableInput :self $Hero :PlayerController PC_)
  (Pawn|Components|CharacterMovement|DisableMovement :self (Class|Character|GetCharacterMovement :self $Hero))
  (bind body (Class|Character|GetMesh :self $Hero))
  (Collision|SetCollisionProfileName :self body :InCollisionProfileName "Ragdoll")
  (Physics|SetSimulatePhysics :self body :bSimulate true)
  (Audio|PlaySound2D :Sound "%s")
  (CameraFades|StartCameraFade :self (Game|GetPlayerCameraManager :PlayerIndex 0) :FromAlpha 0.0 :ToAlpha 1.0 :Duration $FadeSeconds :Color "(R=0.0,G=0.0,B=0.0,A=1.0)" :bShouldFadeAudio true :bHoldWhenFinished true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Respawn" :Time $RespawnSeconds)
=== TakeHit
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (if (and (> (- now $LastHit) $InvulnSeconds) (not (or (Class|BPThirdPersonCharacter|GetIsDown :self $Hero) (Class|BPThirdPersonCharacter|GetIsHidden :self $Hero))))
    (set LastHit now)
    (set Hits (+ $Hits 1))
    (Audio|PlaySound2D :Sound "%s")
    (if (>= $Hits $MaxHits)
      (call Die)
      (else (call Wound))))
=== EventGraph
(event EventBeginPlay
  (bind ch (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object (Components|GetOwner))
    (:then (set Hero ch))))
'''.replace('HM_',HM).replace('PC_',PC)%(SFX('Death_Sting'),SFX('Hurt'))); done(hh)
try: write(h,'EventGraph','(event Game|Damage|EventAnyDamage (Damage DamageType InstigatedBy DamageCauser)\n (Class|BPCHeroHealth|TakeHit :self $Health))')
except Exception as e: errs.append(str(e))
done(h)
errs+=funcs(ti,'''
=== SetPresent | On:bool
  (set Enabled On)
  (Rendering|SetActorHiddenInGame :bNewHidden (not On))
  (Collision|SetActorEnableCollision :bNewActorEnableCollision On)
'''); done(ti)
# ---- checkpoint: volume + candle that lights when it saves. The throne room one is also the safe zone.
comp(cp,unreal.SceneComponent,'Root'); bx=comp(cp,unreal.BoxComponent,'Zone','Root'); setprops(bx,box_extent=V(160,120,150),relative_location=V(0,0,150)); bx.set_collision_profile_name('Trigger')
sp=comp(cp,unreal.ArrowComponent,'RespawnPoint','Root'); setprops(sp,relative_location=V(0,0,96))
ca=comp(cp,unreal.StaticMeshComponent,'Candle','Root'); setprops(ca,static_mesh=load(G+'/Placeholder/SM_PH_Cylinder'),relative_location=V(0,100,12),relative_scale3d=V(.07,.07,.24)); ca.set_material(0,load(G+'/Placeholder/MI_PH_Bone')); ca.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
li=comp(cp,unreal.PointLightComponent,'CandleLight','Root'); setprops(li,relative_location=V(0,100,36),intensity_units=unreal.LightUnits.CANDELAS,intensity=2.0,attenuation_radius=260.0,light_color=unreal.Color(r=255,g=150,b=60,a=255),cast_shadows=False,visible=False)
BEL.compile_blueprint(cp); BT_inv(cp)
vars(cp,'CheckpointId string "Checkpoint"\nSafeZone bool False\nRearmSeconds float 20.0\nLastUsed float -999.0\nTimesUsed int 0'); defaults(cp)
BEL.compile_blueprint(cp)
vars(gm,'''
Hero %s
TaskIndex int 0
TaskStage int 0
ThreatLevel int 0
MinRespawnFuel float 0.35
Loaded bool False
SavesMade int 0
Ready bool False
'''%HERO); defaults(gm)
errs+=funcs(gm,'''
=== ApplyThreat
  (for a (Actor|GetAllActorsOfClass :ActorClass "%(ZC)s")
    (bind zed (Utilities|Casting|CastToBP_Zombie_Shambler :Object a)
      (:then (Class|BPZombieShambler|SetDormant :self zed :NewDormant (> (Class|BPZombieShambler|GetThreatLevel :self zed) $ThreatLevel)))))
=== UnlockDoor | Id:string
  (for a (Actor|GetAllActorsOfClass :ActorClass "%(DC)s")
    (bind d (Utilities|Casting|CastToBP_Door :Object a)
      (:then
        (if (Utilities|String|Contains :SearchIn Id :Substring (Class|BPDoor|GetDoorId :self d))
          (Class|BPDoor|Unlock :self d))))))
=== CollectUnlocked
  (set UnlockedDoors "")
  (for a (Actor|GetAllActorsOfClass :ActorClass "%(DC)s")
    (bind d (Utilities|Casting|CastToBP_Door :Object a)
      (:then
        (if (not (Class|BPDoor|GetLocked :self d))
          (set UnlockedDoors (Utilities|String|Append :A $UnlockedDoors :B (Utilities|String|Append :A (Class|BPDoor|GetDoorId :self d) :B "|"))))))))
=== SaveAt | Where:Vector Yaw:float Id:string
  (call CollectUnlocked)
  (bind obj (Utilities|Casting|CastToBP_CastleSave :Object (SaveGame|CreateSaveGameObject :SaveGameClass "%(SVC)s"))
    (:then
      (Class|BPCastleSave|SetTaskIndex :self obj :TaskIndex $TaskIndex)
      (Class|BPCastleSave|SetTaskStage :self obj :TaskStage $TaskStage)
      (Class|BPCastleSave|SetThreatLevel :self obj :ThreatLevel $ThreatLevel)
      (Class|BPCastleSave|SetUnlockedDoors :self obj :UnlockedDoors $UnlockedDoors)
      (Class|BPCastleSave|SetCarriedItems :self obj :CarriedItems (Class|BPCInteraction|GetCarriedItems :self (Class|BPThirdPersonCharacter|GetInteraction :self $Hero)))
      (Class|BPCastleSave|SetFuel :self obj :Fuel (Class|BPCTorchController|GetFuel :self (Class|BPThirdPersonCharacter|GetTorchController :self $Hero)))
      (Class|BPCastleSave|SetSpawnLoc :self obj :SpawnLoc Where)
      (Class|BPCastleSave|SetSpawnYaw :self obj :SpawnYaw Yaw)
      (Class|BPCastleSave|SetCheckpointId :self obj :CheckpointId Id)
      (SaveGame|SaveGametoSlot :SaveGameObject obj :SlotName $SlotName :UserIndex 0)
      (set SavesMade (+ $SavesMade 1))))
=== SyncItems
  (for a (Actor|GetAllActorsOfClass :ActorClass "%(TIC)s")
    (bind it (Utilities|Casting|CastToBP_TaskItem :Object a)
      (:then
        (Class|BPTaskItem|SetPresent :self it :On (not (Class|BPCInteraction|HasItem :self (Class|BPThirdPersonCharacter|GetInteraction :self $Hero) :Item (Class|BPTaskItem|GetItemId :self it)))))))
=== ApplySave
  (bind obj (Utilities|Casting|CastToBP_CastleSave :Object (SaveGame|LoadGamefromSlot :SlotName $SlotName :UserIndex 0))
    (:then
      (set Loaded true)
      (set TaskIndex (Class|BPCastleSave|GetTaskIndex :self obj))
      (set TaskStage (Class|BPCastleSave|GetTaskStage :self obj))
      (set ThreatLevel (Class|BPCastleSave|GetThreatLevel :self obj))
      (call UnlockDoor :Id (Class|BPCastleSave|GetUnlockedDoors :self obj))
      (Class|BPCInteraction|SetCarriedItems :self (Class|BPThirdPersonCharacter|GetInteraction :self $Hero) :CarriedItems (Class|BPCastleSave|GetCarriedItems :self obj))
      (Class|BPCTorchController|SetFuel :self (Class|BPThirdPersonCharacter|GetTorchController :self $Hero) :Fuel (Math|Float|Max(Float) :A $MinRespawnFuel :B (Class|BPCastleSave|GetFuel :self obj)))
      (Transformation|SetActorLocationAndRotation :self $Hero :NewLocation (Class|BPCastleSave|GetSpawnLoc :self obj) :NewRotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw (Class|BPCastleSave|GetSpawnYaw :self obj)) :bTeleport true)
      (Pawn|SetControlRotation :self PC_ :NewRotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw (Class|BPCastleSave|GetSpawnYaw :self obj)))))
=== LoadIfAsked
  (bind inst (Utilities|Casting|CastToBP_CastleGameInstance :Object (Game|GetGameInstance))
    (:then
      (if (Class|BPCastleGameInstance|GetStartFresh :self inst)
        (Class|BPCastleGameInstance|SetStartFresh :self inst :StartFresh false)
        (else (call ApplySave)))))
=== StartRun
  (CameraFades|StartCameraFade :self (Game|GetPlayerCameraManager :PlayerIndex 0) :FromAlpha 1.0 :ToAlpha 0.0 :Duration 1.2 :Color "(R=0.0,G=0.0,B=0.0,A=1.0)" :bShouldFadeAudio true)
  (call LoadIfAsked)
  (call SyncItems)
  (call ApplyThreat)
  (set Ready true)
=== EventGraph
(event EventBeginPlay
  (bind ch (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object (Game|GetPlayerCharacter :PlayerIndex 0))
    (:then
      (set Hero ch)
      (call StartRun))))
'''.replace('PC_',PC)%dict(ZC=C(Z),DC=C(I+'BP_Door'),TIC=C(I+'BP_TaskItem'),SVC=C(SV))) if (vars(gm,'UnlockedDoors string ""\nSlotName string "CastleSlot"'),defaults(gm)) else []
done(gm)
errs+=funcs(cp,'''
=== Enter | Who:%s
  (if $SafeZone
    (Class|BPThirdPersonCharacter|SetInSafeZone :self Who :InSafeZone true))
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (bind gmode (Utilities|Casting|CastToBP_CastleGameMode :Object (Game|GetGameMode))
    (:then
      (if (and (Class|BPCastleGameMode|GetReady :self gmode) (and (> (- now $LastUsed) $RearmSeconds) (not (Class|BPThirdPersonCharacter|GetIsDown :self Who))))
        (call Activate :Who Who))))
=== Activate | Who:%s
  (set LastUsed (Utilities|Time|GetGameTimeinSeconds))
  (set TimesUsed (+ $TimesUsed 1))
  (Class|BPCHeroHealth|Recover :self (Class|BPThirdPersonCharacter|GetHealth :self Who))
  (if (not $SafeZone)
    (Rendering|SetVisibility :self $CandleLight :bNewVisibility true)
    (Audio|PlaySoundatLocation :Sound "%s" :Location (Transformation|GetActorLocation) :AttenuationSettings "/Game/CastleNews/Audio/ATT_PH_Prop.ATT_PH_Prop"))
  (bind mode (Utilities|Casting|CastToBP_CastleGameMode :Object (Game|GetGameMode))
    (:then (Class|BPCastleGameMode|SaveAt :self mode :Where (Transformation|GetWorldLocation :self $RespawnPoint) :Yaw (.yaw (Transformation|GetWorldRotation :self $RespawnPoint)) :Id $CheckpointId))))
=== CheckInside
  (bind who (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object (Game|GetPlayerCharacter :PlayerIndex 0))
    (:then
      (if (Collision|IsOverlappingActor :self self :Other who)
        (call Enter :Who who))))
=== EventGraph
(event EventBeginPlay
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "CheckInside" :Time 0.3))
(event Collision|EventActorBeginOverlap (OtherActor)
  (bind who (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object OtherActor)
    (:then (call Enter :Who who))))
(event Collision|EventActorEndOverlap (OtherActor)
  (bind who (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object OtherActor)
    (:then
      (if $SafeZone
        (Class|BPThirdPersonCharacter|SetInSafeZone :self who :InSafeZone false)))))
'''%(HERO,HERO,SFX('Torch_Light'))); done(cp)
for e in errs: log('ERR '+e)
