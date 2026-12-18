# Thunderstorm from the SoStylized pack ("Stylized Dynamic Weather and Sky", /Game/SoStylized; user's request, 2026-12-16).
# SUPERSEDED 2026-12-18 by g17_stylizedsky: the pack sky (StylizedSky) now runs the whole storm and the Weather actor is gone from L_Greybox_Slice.
# The pack's sky actor (BP_StylizedSky) is not used: it brings its own sun, moon, skylight, fog and post-process and would undo the
# pitch-black night of g11_dark. BP_Weather drives the pack's pieces instead. ARGS: any of audio, level, clean (default all three).
#   audio: BP_Weather -
#          rain:    NS_RainAndFog (pack rain + rain fog, thunderstorm preset values) at the courtyard centre (Weather
#                   sits at the origin; its spawn area covers the courtyard), killed inside the four rooms with the system's kill
#                   boxes (full sizes, as the pack's BP_WeatherKillVolume passes them); MS_Rain (pack rain sound) and S_Ambience_Lightning_Distant (pack storm bed),
#                   both turned down and low-passed per room from each BP_AmbienceZone's RainLevel / RainCutoff.
#          thunder: every 20-50 s. A lightning light (directional, shadowed, pale blue) flickers three times over the castle, then the
#                   thunder follows: near (40%) = full flash, a pack bolt (NS_LightningStrike) beyond the walls, S_Lightning_Close
#                   after 0.25-0.6 s; far = a dimmer flash and S_Lightning_Far after 1.2-2.5 s. Indoors the flash only comes in
#                   through windows and doors, because the light casts shadows.
#   level: places Weather in L_Greybox_Slice, sets each room's rain level, removes the old FX_Rain actor.
#   clean: deletes the first rain (NS_Rain, M_Rain) once nothing uses it.
DO = set(a for a in ARGS if '=' not in a) or {'audio', 'level', 'clean'}
SS = '/Game/SoStylized/'; SW = SS + 'Sounds/Weather/'
SB = '/Script/Engine.SoundBase'; ZONE = G + '/Core/BP_AmbienceZone'; CL = lambda p: '%s.%s_C' % (p, p.rsplit('/', 1)[1])
# kill boxes (centre x, y, full width x, y) over the rooms that have roofs; columns run from below the floors (dungeon -800) to above the rain.
# The system has five. Throne also covers the dungeon under it, walls included; NorthEast = the NE stair tower, the tunnel and the gallery strip
# (the gallery roof and the arcade under it, x -625..1360, y -1360..-600), which also leaves the yard corner beside the tower door dry.
ROOMS = {'Throne': (0, -1600, 1250, 1250), 'Kitchen': (-1600, 0, 1080, 1080), 'Chapel': (1600, 0, 1080, 1080), 'Cellar': (0, 1600, 1080, 1080),
         'NorthEast': (367.5, -980, 1985, 760)}
BOX_Z, BOX_H = 750.0, 3500.0

def vec(x, y, z): return '"%f,%f,%f"' % (x, y, z)
if 'audio' in DO:
    z = load(ZONE); vars(z, '''
RainLevel float 0.3
RainCutoff float 1000.0
'''); defaults(z); done(z)
    w = bp(G + '/Core/BP_Weather', '/Script/Engine.Actor')
    comp(w, unreal.SceneComponent, 'Root')
    for n in ('Rain', 'Storm', 'Thunder'):
        c = comp(w, unreal.AudioComponent, n, 'Root')
        setprops(c, auto_activate=False, allow_spatialization=False, enable_low_pass_filter=True, low_pass_filter_frequency=20000.0)
    comp(w, unreal.AudioComponent, 'Rain').set_editor_property('sound', load(SW + 'MS_Rain'))
    comp(w, unreal.AudioComponent, 'Storm').set_editor_property('sound', load(SW + 'S_Ambience_Lightning_Distant'))
    rf = comp(w, unreal.NiagaraComponent, 'RainFX', 'Root')
    rf.set_asset(load(SS + 'Effects/Systems/NS_RainAndFog')); setprops(rf, auto_activate=False, absolute_location=False, absolute_rotation=False)
    fl = comp(w, unreal.DirectionalLightComponent, 'Flash', 'Root')
    setprops(fl, intensity=0.0, light_color=unreal.Color(r=190, g=210, b=255, a=255), cast_shadows=True, indirect_lighting_intensity=0.25,
             visible=False, atmosphere_sun_light=False, relative_rotation=unreal.Rotator(roll=0, pitch=-62, yaw=35))
    vars(w, '''
RainVolume float 0.6
HeavyRain float 0.2
RainRate float 400.0
RainIntensity float 0.66
StormVolume float 0.15
ThunderNear %s[]
ThunderFar %s[]
NearChance float 0.4
ThunderFirst float 10.0
ThunderMin float 20.0
ThunderMax float 50.0
ThunderVolume float 0.8
FlashPeak float 12.0
FarFlash float 0.35
BoltMin float 2500.0
BoltMax float 4500.0
Level float 1.0
Cutoff float 20000.0
TargetLevel float 1.0
TargetCutoff float 20000.0
ThundersPlayed int 0
FlashesPlayed int 0
FlashStart float -100.0
FlashScale float 1.0
PendingNear bool False
''' % (SB, SB)); defaults(w)
    d = unreal.get_default_object(w.generated_class())
    d.set_editor_property('ThunderNear', [load(SW + 'S_Lightning_Close0%d' % i) for i in (1, 2, 3)])
    d.set_editor_property('ThunderFar', [load(SW + 'S_Lightning_Far0%d' % i) for i in (1, 2, 3)])
    boxes = ''
    for i, (n, (x, y, bw, bd)) in enumerate(ROOMS.items(), 1):
        for k, v in (('Position', vec(x, y, BOX_Z)), ('Extents', vec(bw, bd, BOX_H)), ('AxisX', vec(1, 0, 0)), ('AxisY', vec(0, 1, 0)), ('AxisZ', vec(0, 0, 1))):
            boxes += '  (Effects|Components|ParticleSystem|SetVectorParameter $RainFX "Box%d%s" %s)\n' % (i, k, v)
        boxes += '  (Effects|Components|ParticleSystem|SetBoolParameter $RainFX "Box%dEnabled" true)\n' % i
    errs = funcs(w, '''
=== UpdateRain
  (for z (Actor|GetAllActorsOfClass :ActorClass "ZC")
    (if (Class|BPAmbienceZone|GetInside :self z)
      (set TargetLevel (Class|BPAmbienceZone|GetRainLevel :self z))
      (set TargetCutoff (Class|BPAmbienceZone|GetRainCutoff :self z))))
  (set Level (Math|Interpolation|FInterpTo :Current $Level :Target $TargetLevel :DeltaTime 0.2 :InterpSpeed 3.0))
  (set Cutoff (Math|Interpolation|FInterpTo :Current $Cutoff :Target $TargetCutoff :DeltaTime 0.2 :InterpSpeed 3.0))
  (Audio|Components|Audio|SetVolumeMultiplier :self $Rain :NewVolumeMultiplier (* $RainVolume $Level))
  (Audio|Components|Audio|SetVolumeMultiplier :self $Storm :NewVolumeMultiplier (* $StormVolume (+ 0.4 (* 0.6 $Level))))
  (Audio|Components|Audio|SetLowPassFilterFrequency :self $Rain :InLowPassFilterFrequency $Cutoff)
  (Audio|Components|Audio|SetLowPassFilterFrequency :self $Storm :InLowPassFilterFrequency $Cutoff)
  (Audio|Components|Audio|SetLowPassFilterFrequency :self $Thunder :InLowPassFilterFrequency $Cutoff)
=== ScheduleThunder | Wait:float
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "PlayThunder" :Time Wait)
=== Pulse | T:float At:float Amp:float | P:float
  (return (* Amp (* (Math|Float|Clamp(Float) (* (- T At) 1000.0) 0.0 1.0) (Math|Float|Exp (* -12.0 (Math|Float|Max(Float) (- T At) 0.0))))))
=== UpdateFlash
  (bind t (- (Utilities|Time|GetGameTimeinSeconds) $FlashStart))
  (Rendering|Components|Light|SetIntensity :self $Flash :NewIntensity (* (* $FlashPeak $FlashScale) (+ (+ (call Pulse :T t :At 0.0 :Amp 1.0) (call Pulse :T t :At 0.16 :Amp 0.7)) (call Pulse :T t :At 0.38 :Amp 0.45))))
  (if (> t 1.2)
    (Rendering|Components|Light|SetIntensity :self $Flash :NewIntensity 0.0)
    (Rendering|SetVisibility :self $Flash :bNewVisibility false)
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "UpdateFlash"))
=== Lightning | Near:bool
  (set PendingNear Near)
  (if Near
    (set FlashScale 1.0)
    (else
      (set FlashScale $FarFlash)))
  (set FlashStart (Utilities|Time|GetGameTimeinSeconds))
  (set FlashesPlayed (+ $FlashesPlayed 1))
  (Rendering|SetVisibility :self $Flash :bNewVisibility true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "UpdateFlash" :Time 0.02 :bLooping true)
  (if Near
    (bind a (Math|Random|RandomFloatinRange :Min 0.0 :Max 360.0))
    (bind r (Math|Random|RandomFloatinRange :Min $BoltMin :Max $BoltMax))
    (Niagara|SpawnSystematLocation :SystemTemplate "/Game/SoStylized/Effects/Systems/NS_LightningStrike.NS_LightningStrike" :Location (Math|Vector|MakeVector (* r (Math|Trig|Cos(Degrees) a)) (* r (Math|Trig|Sin(Degrees) a)) 0.0))
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "SoundThunder" :Time (Math|Random|RandomFloatinRange :Min 0.25 :Max 0.6))
    (else
      (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "SoundThunder" :Time (Math|Random|RandomFloatinRange :Min 1.2 :Max 2.5))))
=== SoundThunder
  (if $PendingNear
    (Audio|Components|Audio|SetSound :self $Thunder :NewSound (Utilities|Array|Get(acopy) $ThunderNear (Math|Random|RandomInteger :Max (Utilities|Array|Length $ThunderNear))))
    (else
      (Audio|Components|Audio|SetSound :self $Thunder :NewSound (Utilities|Array|Get(acopy) $ThunderFar (Math|Random|RandomInteger :Max (Utilities|Array|Length $ThunderFar))))))
  (Audio|Components|Audio|SetVolumeMultiplier :self $Thunder :NewVolumeMultiplier (* $ThunderVolume (+ 0.4 (* 0.6 $Level))))
  (Audio|Components|Audio|SetPitchMultiplier :self $Thunder :NewPitchMultiplier (Math|Random|RandomFloatinRange :Min 0.92 :Max 1.05))
  (Audio|Components|Audio|Play :self $Thunder :StartTime 0.0)
  (set ThundersPlayed (+ $ThundersPlayed 1))
=== PlayThunder
  (call Lightning :Near (< (Math|Random|RandomFloatinRange :Min 0.0 :Max 1.0) $NearChance))
  (call ScheduleThunder :Wait (Math|Random|RandomFloatinRange :Min $ThunderMin :Max $ThunderMax))
=== StartRain
  (Niagara|SetNiagaraVariable(Float) $RainFX "Rain Rate Max" $RainRate)
  (Niagara|SetNiagaraVariable(Float) $RainFX "Rain Intensity" $RainIntensity)
  (Niagara|SetNiagaraVariable(Float) $RainFX "Rain Fog Rate Max" 0.0)
  (Niagara|SetNiagaraVariable(Float) $RainFX "Rain Fog Rate Alpha" 0.0)
  (Niagara|SetNiagaraVariable(Float) $RainFX "Wind Intensity" 4.0)
  (Niagara|SetNiagaraVariable(Vector3) $RainFX "Wind Direction" (Math|Vector|MakeVector -0.81 0.59 0.0))
BOXES  (Components|Activation|Activate :self $RainFX :bReset true)
=== EventGraph
(event EventBeginPlay
  (call StartRain)
  (Audio|Parameter|SetFloatParameter $Rain "Heavy Rain" $HeavyRain)
  (Audio|Components|Audio|FadeIn :self $Rain :FadeInDuration 4.0 :FadeVolumeLevel 1.0)
  (Audio|Components|Audio|FadeIn :self $Storm :FadeInDuration 6.0 :FadeVolumeLevel 1.0)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "UpdateRain" :Time 0.2 :bLooping true)
  (call ScheduleThunder :Wait $ThunderFirst))
'''.replace('ZC', CL(ZONE)).replace('BOXES', boxes))
    for e in errs: log('ERR ' + e)
    done(w)
# ---- level --------------------------------------------------------------
RAIN = {'Courtyard': (1.0, 20000.0), 'Throne': (0.3, 900.0), 'Kitchen': (0.35, 1100.0), 'Chapel': (0.3, 900.0), 'Cellar': (0.12, 500.0)}
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if 'level' in DO:
    if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name() != 'L_Greybox_Slice':
        dirty = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
        assert not dirty, 'open level has unsaved changes, not switching: %s' % [p.get_name() for p in dirty]
        log('open L_Greybox_Slice %s' % LES.load_level(G + '/Maps/L_Greybox_Slice'))
    have = {a.get_actor_label(): a for a in EA.get_all_level_actors()}
    if 'FX_Rain' in have: log('removed FX_Rain %s' % EA.destroy_actor(have.pop('FX_Rain')))
    a = have.get('Weather')
    if not a:
        a = EA.spawn_actor_from_class(load(G + '/Core/BP_Weather').generated_class(), unreal.Vector(0, 0, 0)); a.set_actor_label('Weather'); a.set_folder_path('Atmosphere/Audio')
    a.set_actor_location(unreal.Vector(0, 0, 0), False, True)
    for n, (lv, cut) in RAIN.items():
        a = have['Ambience_' + n]; a.set_editor_property('RainLevel', lv); a.set_editor_property('RainCutoff', cut)
        # setting variables re-runs construction, which resets the box: put it back as p7_level / g2_gameplay set it (component edit last)
        b = a.get_component_by_class(unreal.BoxComponent); up, ext = ((240.0, unreal.Vector(940, 940, 580)) if n == 'Courtyard' else (400.0, unreal.Vector(540, 540, 420)))
        b.set_editor_property('relative_location', unreal.Vector(0, 0, up)); b.set_editor_property('box_extent', ext)
        log('Ambience_%s rain %.2f cutoff %d box offset z %d extent %s (q_zones shows the live boxes)' % (n, lv, cut, up, [round(x) for x in ext.to_tuple()]))
    log('level saved %s' % LES.save_current_level())
if 'clean' in DO:
    for p in (G + '/Env/FX/NS_Rain', G + '/Env/FX/M_Rain'):
        if EAL.does_asset_exist(p):
            refs = [r for r in EAL.find_package_referencers_for_asset(p, False) if not r.startswith(G + '/Env/FX/')]
            log('%s referenced by %s -> %s' % (p, refs, 'kept' if refs else 'deleted %s' % EAL.delete_asset(p)))
