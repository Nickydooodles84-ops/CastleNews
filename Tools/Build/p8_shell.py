# Phase 8a: settings (save + apply), menu row + menu widgets, menu game mode, pause input, sound classes.
import cnui, importlib; importlib.reload(cnui)
LC=unreal.LinearColor; M2=unreal.Margin; HERO='/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'; CO=G+'/Core/'; C=lambda p: p+'.'+p.rsplit('/',1)[1]+'_C'; SFX=lambda n: G+'/Audio/SFX_PH_%s.SFX_PH_%s'%(n,n)
AU=G+'/Audio/'; PC='(Game|GetPlayerController :PlayerIndex 0)'; errs=[]; MENU=G+'/UI/WBP_Menu'; ROW=G+'/UI/WBP_MenuRow'; RIG=CO+'BP_SettingsRig'; SSV=CO+'BP_SettingsSave'; GI=CO+'BP_CastleGameInstance'
# ---- sound classes: every placeholder sound belongs to one, the settings menu scales them
for n in ('SC_Ambience','SC_Effects','SC_Voice'): EAL.save_loaded_asset(new_asset(AU+n,unreal.SoundClass,unreal.SoundClassFactory()),False)
EAL.save_loaded_asset(new_asset(AU+'SMX_Settings',unreal.SoundMix,unreal.SoundMixFactory()),False)
cnt={}
for p in EAL.list_assets(G+'/Audio',True):
    a=load(p.split('.')[0]); n=a.get_name()
    if not isinstance(a,unreal.SoundBase): continue
    k='SC_Voice' if 'King' in n else 'SC_Ambience' if ('Amb_' in n or n[7:] in ('Creak','Drip','Distant_Groan')) else 'SC_Effects'
    a.set_editor_property('sound_class_object',load(AU+k)); EAL.save_loaded_asset(a,False); cnt[k]=cnt.get(k,0)+1
log(cnt)
# ---- settings data
sv=bp(SSV,unreal.SaveGame); vars(sv,'VolMaster int 10\nVolAmb int 10\nVolFx int 10\nVolVoice int 10\nBright int 5\nSubs bool True'); defaults(sv); done(sv)
gi=load(GI); rig=bp(RIG,unreal.Actor); w=cnui.wbp(MENU); r=cnui.wbp(ROW); u=load(G+'/Player/BPC_HeroUI'); h=load(HERO)
comp(rig,unreal.SceneComponent,'Root')
for n,g in (('BrightUp',1.7),('BrightDown',.6)):
    pp=comp(rig,unreal.PostProcessComponent,n,'Root'); s=unreal.PostProcessSettings(); s.set_editor_property('override_color_gamma',True); s.set_editor_property('color_gamma',unreal.Vector4(g,g,g,1)); setprops(pp,unbound=True,priority=30.0,blend_weight=0.0,settings=s)
fn(rig,'SetBright','Level:int'); BEL.compile_blueprint(rig); BT_inv(rig)
errs+=funcs(rig,'''
=== SetBright | Level:int
  (Class|PostProcessComponent|SetBlendWeight :self $BrightUp :BlendWeight (Math|Float|Max(Float) :A 0.0 :B (/ (Math|Conversions|ToFloat(Integer) (- Level 5)) 5.0)))
  (Class|PostProcessComponent|SetBlendWeight :self $BrightDown :BlendWeight (Math|Float|Max(Float) :A 0.0 :B (/ (Math|Conversions|ToFloat(Integer) (- 5 Level)) 5.0)))
''')
vars(gi,'VolMaster int 10\nVolAmb int 10\nVolFx int 10\nVolVoice int 10\nBright int 5\nSubs bool True\nSettingsLoaded bool False\nSettingsSlot string "Settings"\nResX int[]\nResY int[]\nResIdx int 0\nGameLevel name "L_Greybox_Slice"\nMenuLevel name "L_MainMenu"'); defaults(gi)
d=unreal.get_default_object(gi.generated_class()); d.set_editor_property('ResX',[1280,1600,1920,2560,3840]); d.set_editor_property('ResY',[720,900,1080,1440,2160])
VN=('VolMaster','VolAmb','VolFx','VolVoice','Bright','Subs')
errs+=funcs(gi,'''
=== Step10 | V:int Dir:int | Out:int
  (return (Math|Integer|Max(Integer) :A 0 :B (Math|Integer|Min(Integer) :A 10 :B (+ V Dir))))
=== Vol | Cls:/Script/Engine.SoundClass Level:int
  (Audio|SetSoundMixClassOverride :InSoundMixModifier "MIX_" :InSoundClass Cls :Volume (/ (Math|Conversions|ToFloat(Integer) (* $VolMaster Level)) 100.0) :Pitch 1.0 :FadeInTime 0.1 :bApplyToChildren true)
=== ApplyAll
  (Audio|SetBaseSoundMix :InSoundMix "MIX_")
  (call Vol :Cls "AMB_" :Level $VolAmb)
  (call Vol :Cls "FX_" :Level $VolFx)
  (call Vol :Cls "VOICE_" :Level $VolVoice)
  (call PushBright)
  (call PushSubs)
=== PushBright
  (bind rg (Utilities|Casting|CastToBP_SettingsRig :Object (Actor|GetActorOfClass :ActorClass "%(rig)s"))
    (:then (Class|BPSettingsRig|SetBright :self rg :Level $Bright)))
=== PushSubs
  (bind hero (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object (Game|GetPlayerCharacter :PlayerIndex 0))
    (:then (Class|BPCHeroUI|SetSubtitlesOn :self (Class|BPThirdPersonCharacter|GetHeroUI :self hero) :SubtitlesOn $Subs)))
=== IsWindowed | | Yes:bool
  (bind gus (Settings|GetGameUserSettings))
  (Utilities|FlowControl|Switch|SwitchonEWindowMode (Settings|GetFullscreenMode :self gus)
    (:Fullscreen (return false))
    (:WindowedFullscreen (return false))
    (:Windowed (return true)))
=== StoreSettings
  (bind obj (Utilities|Casting|CastToBP_SettingsSave :Object (SaveGame|CreateSaveGameObject :SaveGameClass "%(ssv)s"))
    (:then
%(store)s
      (SaveGame|SaveGametoSlot :SaveGameObject obj :SlotName $SettingsSlot :UserIndex 0)))
=== LoadSettings
  (if (not $SettingsLoaded)
    (set SettingsLoaded true)
    (if (SaveGame|DoesSaveGameExist :SlotName $SettingsSlot :UserIndex 0)
      (bind obj (Utilities|Casting|CastToBP_SettingsSave :Object (SaveGame|LoadGamefromSlot :SlotName $SettingsSlot :UserIndex 0))
        (:then
%(read)s))))
=== FindRes
  (bind gus (Settings|GetGameUserSettings))
  (bind cur (Utilities|Struct|BreakIntPoint (Settings|GetScreenResolution :self gus)))
  (set ResIdx 0)
  (for x $ResX
    (if (<= x cur)
      (set ResIdx (Utilities|Array|FindItem $ResX x))))
=== NudgeRes | Dir:int
  (call FindRes)
  (bind want (Math|Integer|Max(Integer) :A 0 :B (Math|Integer|Min(Integer) :A (- (Utilities|Array|Length $ResX) 1) :B (+ $ResIdx Dir))))
  (bind gus (Settings|GetGameUserSettings))
  (bind desk (Utilities|Struct|BreakIntPoint (Settings|GetDesktopResolution :self gus)))
  (if (<= (Utilities|Array|Get(acopy) $ResX want) desk)
    (Settings|SetScreenResolution :self gus :Resolution (Utilities|Struct|MakeIntPoint :X (Utilities|Array|Get(acopy) $ResX want) :Y (Utilities|Array|Get(acopy) $ResY want))))
=== NudgeVideo | Key:string Dir:int
  (bind gus (Settings|GetGameUserSettings))
  (if (== Key "quality")
    (Settings|SetOverallScalabilityLevel :self gus :Value (Math|Integer|Max(Integer) :A 0 :B (Math|Integer|Min(Integer) :A 3 :B (+ Dir (select (< (Settings|GetOverallScalabilityLevel :self gus) 0) 3 (Settings|GetOverallScalabilityLevel :self gus)))))))
  (if (== Key "window")
    (if (call IsWindowed)
      (Settings|SetFullscreenMode :self gus :InFullscreenMode "Fullscreen")
      (else (Settings|SetFullscreenMode :self gus :InFullscreenMode "Windowed"))))
  (if (== Key "res")
    (call NudgeRes :Dir Dir))
  (Settings|ApplySettings :self gus :bCheckForCommandLineOverrides false)
=== Nudge | Key:string Dir:int
  (if (== Key "master") (set VolMaster (call Step10 :V $VolMaster :Dir Dir)))
  (if (== Key "amb") (set VolAmb (call Step10 :V $VolAmb :Dir Dir)))
  (if (== Key "fx") (set VolFx (call Step10 :V $VolFx :Dir Dir)))
  (if (== Key "voice") (set VolVoice (call Step10 :V $VolVoice :Dir Dir)))
  (if (== Key "bright") (set Bright (call Step10 :V $Bright :Dir Dir)))
  (if (== Key "subs") (set Subs (not $Subs)))
  (if (or (== Key "quality") (or (== Key "window") (== Key "res")))
    (call NudgeVideo :Key Key :Dir Dir)
    (else
      (call ApplyAll)
      (call StoreSettings)))
=== Pct | V:int | T:string
  (return (Utilities|String|Append :A (Utilities|String|ToString(Integer) (* V 10)) :B "%%"))
=== VideoValue | Key:string | T:string
  (bind gus (Settings|GetGameUserSettings))
  (if (== Key "quality")
    (bind q (Settings|GetOverallScalabilityLevel :self gus))
    (return (select (== q 0) "Low" (select (== q 1) "Medium" (select (== q 2) "High" (select (== q 3) "Epic" "Custom")))))
    (else
      (if (== Key "window")
        (return (select (call IsWindowed) "Windowed" "Full screen"))
        (else
          (bind (rx ry) (Utilities|Struct|BreakIntPoint (Settings|GetScreenResolution :self gus)))
          (return (Utilities|String|Append :A (Utilities|String|Append :A (Utilities|String|ToString(Integer) rx) :B " x ") :B (Utilities|String|ToString(Integer) ry))))))))
=== ValueOf | Key:string | T:string
  (if (== Key "master") (return (call Pct :V $VolMaster)))
  (if (== Key "amb") (return (call Pct :V $VolAmb)))
  (if (== Key "fx") (return (call Pct :V $VolFx)))
  (if (== Key "voice") (return (call Pct :V $VolVoice)))
  (if (== Key "bright") (return (Utilities|String|ToString(Integer) $Bright)))
  (if (== Key "subs") (return (select $Subs "On" "Off")))
  (return (call VideoValue :Key Key))
=== StartLevel | Fresh:bool
  (set StartFresh Fresh)
  (Input|SetInputModeGameOnly :PlayerController PC_)
  (Game|OpenLevel(byName) :LevelName $GameLevel)
'''.replace('PC_',PC).replace('MIX_',AU+'SMX_Settings.SMX_Settings').replace('AMB_',AU+'SC_Ambience.SC_Ambience').replace('FX_',AU+'SC_Effects.SC_Effects').replace('VOICE_',AU+'SC_Voice.SC_Voice')%dict(rig=C(RIG),ssv=C(SSV),
  store='\n'.join('      (Class|BPSettingsSave|Set%s :self obj :%s $%s)'%(v,v,v) for v in VN),read='\n'.join('          (set %s (Class|BPSettingsSave|Get%s :self obj))'%(v,v) for v in VN)))
done(gi)
errs+=funcs(rig,'''
=== EventGraph
(event EventBeginPlay
  (bind inst (Utilities|Casting|CastToBP_CastleGameInstance :Object (Game|GetGameInstance))
    (:then
      (Class|BPCastleGameInstance|LoadSettings :self inst)
      (Class|BPCastleGameInstance|ApplyAll :self inst))))
'''); done(rig,gi)
for e in errs: log('ERR '+e)
