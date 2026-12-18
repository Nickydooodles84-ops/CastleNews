# Lures (user's request 2026-12-18): a thrown item that smashes draws zombies away, so the stair zombie can be got past by
# throwing a pot down the stairs or out of a window.
#  - BP_Throwable.Impact reports its noise with tag "NoiseLure": heard out to LureRange (1500 cm) when it breaks, half that when it
#    only lands. Unreal hears a noise out to hearing range (700) x loudness and ignores MaxRange here, so loudness = range / 700. It is heard even
#    while the hero stands in a safe zone (throwing from the throne room window).
#  - The zombie that hears it (unless already hunting) turns to it for AlertFaceSeconds, runs to it (LureRun), looks around there for
#    LureLinger s (8), then walks home slowly. It drops the lure when it sees the hero up close (hunts) or hears the hero (normal
#    noise), or when it is further than LureGiveUpDistance (3000) from home.
# Rewrites OnSensed and ThinkSuspicious on BP_ShamblerController and Impact on BP_Throwable: re-run this after g10_zombie_ai,
# p3_zombie, p3_hear or g14_throwtable bp. Then re-run g24_settle (it adds the landing fix to Impact).
import re
AI=G+'/AI'; z=load(AI+'/BP_Zombie_Shambler'); c=load(AI+'/BP_ShamblerController'); th=load(G+'/Interact/BP_Throwable'); ok=True
# ---- throwable --------------------------------------------------------------------------------------
vars(th,'LureRange float 1500.0'); defaults(th)
src=open('D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/g14_throwtable.py',encoding='utf8').read()
imp='=== Impact'+src.split('=== Impact')[1].split("\n'''")[0]
old='(AI|Perception|ReportNoiseEvent :NoiseLocation loc :Loudness $NoiseLoudness :Instigator (Game|GetPlayerCharacter :PlayerIndex 0) :MaxRange $NoiseRange :Tag "Noise")'
assert old in imp,'Impact noise line not found'
imp=imp.replace(old,'(AI|Perception|ReportNoiseEvent :NoiseLocation loc :Loudness (/ (select $Breaks $LureRange (* $LureRange 0.5)) 700.0) :Instigator (Game|GetPlayerCharacter :PlayerIndex 0) :MaxRange (select $Breaks $LureRange (* $LureRange 0.5)) :Tag "NoiseLure")')
imp=imp.replace('ATT','/Game/CastleNews/Audio/ATT_PH_Prop.ATT_PH_Prop')
terrs=funcs(th,imp); BEL.compile_blueprint(th); unreal.get_default_object(th.generated_class()).set_editor_property('LureRange',1500.0)
ok=done(th) and not terrs
# ---- zombie tuning ----------------------------------------------------------------------------------
vars(z,'''
LureRun bool True             # run to a lure (false = walk, which at 12-15 cm/s barely moves)
LureLinger float 8.0          # seconds spent looking around at the lure before going home
LureGiveUpDistance float 3000.0
'''); BEL.compile_blueprint(z); zd=unreal.get_default_object(z.generated_class())
for k,v in dict(LureRun=True,LureLinger=8.0,LureGiveUpDistance=3000.0).items(): zd.set_editor_property(k,v)
ok=done(z) and ok
# ---- brain ------------------------------------------------------------------------------------------
vars(c,'Lured bool False\nLureArrivedAt float -1.0')
ZG='(Class|BPZombieShambler|Get%s :self $Z)'
cerrs=funcs(c,re.sub(r'ZG\((\w+)\)',lambda m: ZG%m.group(1),'''
=== EndLure
  (set Lured false)
  (set Alert 0.0)
  (set DesiredState 0)
=== HearLure | Where:Vector
  (if (or (Class|BPZombieShambler|GetDormant :self $Z) (== $CurState 2))
    (return)
    (else
      (set Lured true)
      (set LureArrivedAt -1.0)
      (set LastKnown Where)
      (set Alert (Math|Float|Max(Float) :A $Alert :B 0.75))
      (if (== $CurState 1)
        (set EnteredAt (call Now))
        (call FaceThen :Where Where)
        (else (set DesiredState 1)))))
=== ThinkLured
  (if (> (call DistFromHome) ZG(LureGiveUpDistance))
    (call EndLure)
    (else
      (if (> (call Now) $FaceUntil)
        (if (not $MovedToLast)
          (set MovedToLast true)
          (call SetMoveSpeed :Fast ZG(LureRun))
          (call GoTo :Dest $LastKnown :Accept 80.0)
          (else
            (if (call IsStill)
              (if (< $LureArrivedAt 0.0)
                (set LureArrivedAt (call Now))
                (call SetMoveSpeed :Fast false)
                (else
                  (if (> (- (call Now) $LureArrivedAt) ZG(LureLinger))
                    (call EndLure)
                    (else (call LookAround)))))))))))
=== OnSensed | Actor:/Script/Engine.Actor Stimulus:struct:/Script/AIModule.AIStimulus
  (bind (age exp str loc recv tag ok) (Utilities|Struct|BreakAIStimulus :AIStimulus Stimulus))
  (bind tn (Utilities|String|ToString(Name) tag))
  (if (and ok (Utilities|String|Contains :SearchIn tn :Substring "Lure"))
    (call HearLure :Where loc)
    (else
      (if (and ok (Utilities|String|Contains :SearchIn tn :Substring "Noise"))
        (if (not (Class|BPThirdPersonCharacter|GetInSafeZone :self $Hero))
          (set Lured false)
          (call HearNoise :Where loc :Loudness str)))))
=== ThinkSuspicious
  (if (and (>= $Alert 1.0) (and $Seeing (< (call DistToHero) ZG(ChaseRange))))
    (set Lured false)
    (set DesiredState 2)
    (else
      (if $Lured
        (call ThinkLured)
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
                      (call LookAround))))))))))))
'''))
ok=done(c) and ok and not cerrs
log('throwable errs %s brain errs %s -> %s'%(terrs,cerrs,'OK' if ok else 'FAILED'))
