# Phase 7a: hero audio (surface footsteps, torch crackle), ambience zones, dust around the hero, brighter torch.
HERO='/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'; PL=G+'/Player/'; A=lambda n: load(G+'/Audio/SFX_PH_'+n); SP=lambda n: G+'/Audio/SFX_PH_%s.SFX_PH_%s'%(n,n); V=unreal.Vector; errs=[]
h=load(HERO); SB='/Script/Engine.SoundBase'
ha=bp(PL+'BPC_HeroAudio','/Script/Engine.ActorComponent')
vars(ha,'''
Hero %s
Surface int 0
StepSneak float 0.10
StepWalk float 0.35
StepRun float 0.9
LandVolume float 0.7
TorchVolume float 0.55
TorchLit bool False
Primed bool False
StepsPlayed int 0
LastStep string ""
'''%HERO)
var(ha,'StepsStone',SB+'[]',[A('Step_Stone%d'%i) for i in (1,2,3)]); var(ha,'StepsWood',SB+'[]',[A('Step_Wood%d'%i) for i in (1,2)]); var(ha,'StepsDirt',SB+'[]',[A('Step_Dirt%d'%i) for i in (1,2)])
tl=comp(h,unreal.AudioComponent,'TorchLoop','Torch'); setprops(tl,auto_activate=False,sound=A('Torch_Loop'),allow_spatialization=False)
done(h)
errs+=funcs(ha,'''
=== PickStep | | Snd:/Script/Engine.SoundBase
  (if (== $Surface 1)
    (return (Utilities|Array|Get(acopy) $StepsWood (Math|Random|RandomInteger :Max (Utilities|Array|Length $StepsWood))))
    (else
      (if (== $Surface 2)
        (return (Utilities|Array|Get(acopy) $StepsDirt (Math|Random|RandomInteger :Max (Utilities|Array|Length $StepsDirt))))
        (else
          (return (Utilities|Array|Get(acopy) $StepsStone (Math|Random|RandomInteger :Max (Utilities|Array|Length $StepsStone))))))))
=== Footstep | Loudness:float
  (bind snd (call PickStep))
  (set StepsPlayed (+ $StepsPlayed 1))
  (set LastStep (Utilities|GetObjectName snd))
  (Audio|PlaySoundatLocation :Sound snd :Location (Transformation|GetActorLocation :self $Hero) :VolumeMultiplier (select (> Loudness 0.6) $StepRun (select (> Loudness 0.01) $StepWalk $StepSneak)) :PitchMultiplier (Math|Random|RandomFloatinRange :Min 0.92 :Max 1.08) :AttenuationSettings "/Game/CastleNews/Audio/ATT_PH_Small.ATT_PH_Small")
=== Landed
  (Audio|PlaySound2D :Sound "%s" :VolumeMultiplier $LandVolume)
=== SetLit | On:bool
  (set TorchLit On)
  (if On
    (Audio|Components|Audio|Play :self (Class|BPThirdPersonCharacter|GetTorchLoop :self $Hero))
    (else (Audio|Components|Audio|Stop :self (Class|BPThirdPersonCharacter|GetTorchLoop :self $Hero))))
  (if $Primed
    (if On
      (Audio|PlaySound2D :Sound "%s" :VolumeMultiplier 0.8)
      (else (Audio|PlaySound2D :Sound "%s" :VolumeMultiplier 0.8))))
=== TorchTick
  (bind glow (Class|BPCTorchController|GetTorchVisibility :self (Class|BPThirdPersonCharacter|GetTorchController :self $Hero)))
  (if (!= (> glow 0.0) $TorchLit)
    (call SetLit :On (> glow 0.0)))
  (if $TorchLit
    (Audio|Components|Audio|SetVolumeMultiplier :self (Class|BPThirdPersonCharacter|GetTorchLoop :self $Hero) :NewVolumeMultiplier (* $TorchVolume (+ 0.25 glow))))
  (set Primed true)
=== EventGraph
(event EventBeginPlay
  (bind ch (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object (Components|GetOwner))
    (:then
      (set Hero ch)
      (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "TorchTick" :Time 0.1 :bLooping true))))
'''%(SP('Land'),SP('Torch_Light'),SP('Torch_Snuff')))
defaults(ha); done(ha)
comp(h,ha.generated_class(),'HeroAudio')
du=comp(h,unreal.NiagaraComponent,'DustMotes'); setprops(du,asset=load(G+'/Placeholder/NS_PH_Dust'),relative_location=V(0,0,60))
li=comp(h,unreal.PointLightComponent,'TorchLight'); setprops(li,intensity=320.0,attenuation_radius=1300.0,volumetric_scattering_intensity=1.4)
done(h)
m=load(PL+'BPC_HeroMovement'); HA='(Class|BPThirdPersonCharacter|GetHeroAudio :self $Hero)'
errs+=funcs(m,'''
=== MoveTick
  (call HideWhenClose)
  (bind spd (Math|Vector|VectorLengthXY (Transformation|GetVelocity :self $Hero)))
  (if (and (> spd 10.0) (not (Movement|IsFalling :self (Class|Character|GetCharacterMovement :self $Hero))))
    (set StrideAccum (+ $StrideAccum (* spd $MoveInterval)))
    (if (>= $StrideAccum $StrideCm)
      (set StrideAccum 0.0)
      (bind loud (call StepLoudness))
      (call EmitNoise :Loudness loud)
      (Class|BPCHeroAudio|Footstep :self HA_ :Loudness loud)))
=== LandNoise
  (call EmitNoise :Loudness $NoiseLand)
  (Class|BPCHeroAudio|Landed :self HA_)
'''.replace('HA_',HA)); done(m,h)
# ---- ambience zone: one per room. Loop fades in while the hero is inside; random one-shots; sets the footstep surface.
az=bp(G+'/Core/BP_AmbienceZone','/Script/Engine.Actor')
comp(az,unreal.SceneComponent,'Root'); bx=comp(az,unreal.BoxComponent,'Area','Root'); bx.set_collision_profile_name('Trigger'); lo=comp(az,unreal.AudioComponent,'Loop','Root'); setprops(lo,auto_activate=False,allow_spatialization=False)
vars(az,'''
LoopSound %s
LoopVolume float 0.5
Surface int 0
OneShots %s[]
ShotMin float 7.0
ShotMax float 18.0
ShotVolume float 0.6
ShotDistance float 700.0
FadeSeconds float 1.5
Inside bool False
ShotsPlayed int 0
'''%(SB,SB)); defaults(az); done(az)
errs+=funcs(az,'''
=== ScheduleShot
  (if (> (Utilities|Array|Length $OneShots) 0)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "PlayShot" :Time (Math|Random|RandomFloatinRange :Min $ShotMin :Max $ShotMax)))
=== PlayShot
  (if $Inside
    (set ShotsPlayed (+ $ShotsPlayed 1))
    (bind snd (Utilities|Array|Get(acopy) $OneShots (Math|Random|RandomInteger :Max (Utilities|Array|Length $OneShots))))
    (bind spot (+ (Transformation|GetActorLocation :self (Game|GetPlayerCharacter :PlayerIndex 0)) (* (Math|Random|RandomUnitVector) $ShotDistance)))
    (Audio|PlaySoundatLocation :Sound snd :Location spot :VolumeMultiplier $ShotVolume :PitchMultiplier (Math|Random|RandomFloatinRange :Min 0.85 :Max 1.1) :AttenuationSettings "/Game/CastleNews/Audio/ATT_PH_Ambient.ATT_PH_Ambient")
    (call ScheduleShot))
=== Enter | Who:%s
  (if (not $Inside)
    (set Inside true)
    (Class|BPCHeroAudio|SetSurface :self (Class|BPThirdPersonCharacter|GetHeroAudio :self Who) :Surface $Surface)
    (Audio|Components|Audio|SetSound :self $Loop :NewSound $LoopSound)
    (Audio|Components|Audio|FadeIn :self $Loop :FadeInDuration $FadeSeconds :FadeVolumeLevel $LoopVolume)
    (call ScheduleShot))
=== Leave
  (set Inside false)
  (Audio|Components|Audio|FadeOut :self $Loop :FadeOutDuration $FadeSeconds :FadeVolumeLevel 0.0)
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "PlayShot")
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
    (:then (call Leave))))
'''%HERO); 
at=new_asset(G+'/Audio/ATT_PH_Ambient',unreal.SoundAttenuation,unreal.SoundAttenuationFactory()); s=at.get_editor_property('attenuation')
setprops(s,attenuation_shape_extents=V(600,0,0),falloff_distance=1600.0,enable_occlusion=False); at.set_editor_property('attenuation',s); EAL.save_loaded_asset(at,False)
done(az)
for n in ('NS_PH_Dust','NS_PH_Embers','NS_PH_Fire'): log('%s saved %s'%(n,EAL.save_asset(G+'/Placeholder/'+n,False)))
for e in errs: log('ERR '+e)
log('errs %d'%len(errs))
