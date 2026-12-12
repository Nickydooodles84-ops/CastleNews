# Phase 6b: UI component, king, task flow in the game mode.
V=unreal.Vector; HERO='/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'; M='/Game/Characters/Mannequins/'; SFX=lambda n: G+'/Audio/SFX_PH_%s.SFX_PH_%s'%(n,n); C=lambda p: p+'.'+p.rsplit('/',1)[1]+'_C'
h=load(HERO); u=load(G+'/Player/BPC_HeroUI'); w=load(G+'/UI/WBP_Subtitle'); s=load(G+'/UI/WBP_Scroll'); k=load(G+'/NPC/BP_King'); gm=load(G+'/Core/BP_CastleGameMode'); cp=load(G+'/Core/BP_Checkpoint'); ti=load(G+'/Interact/BP_TaskItem'); KING=G+'/NPC/BP_King'; TD=G+'/Tasks/BP_TaskData'; errs=[]
for b,sig in ((gm,(('HasScroll','','Yes:bool'),('CurTask','','Task:'+TD),('TalkToKing','',''),('EnterThrone','',''))),(load(G+'/Player/BPC_Interaction'),(('RemoveItem','Item:string',''),))):
    for x in sig: fn(b,*x)
    BEL.compile_blueprint(b); BT_inv(b)
errs+=funcs(w,'''
=== ShowLine | T:string
  (Widget|SetText(Text) :self (Variables|WBP_Subtitle|GetSubLine) :InText (Utilities|Text|ToText(String) :InString T))
'''); done(w)
errs+=funcs(s,'''
=== Fill | Title:text Body:text HintText:text RewardText:text
  (Widget|SetText(Text) :self (Variables|WBP_Scroll|GetScrollTitle) :InText Title)
  (Widget|SetText(Text) :self (Variables|WBP_Scroll|GetScrollBody) :InText Body)
  (Widget|SetText(Text) :self (Variables|WBP_Scroll|GetScrollHint) :InText HintText)
  (Widget|SetText(Text) :self (Variables|WBP_Scroll|GetScrollReward) :InText RewardText)
'''); done(s)
vars(u,'''
Hero %s
Sub %s
ScrollW %s
Queue string[]
QIndex int 0
Speaking bool False
ScrollOpen bool False
SubtitlesOn bool True
Speaker /Script/Engine.Actor
CharSeconds float 0.05
LinePause float 1.3
LastLine string ""
'''%(HERO,G+'/UI/WBP_Subtitle',G+'/UI/WBP_Scroll'))
for i in (1,2,3): var(u,'Voice%d'%i,'/Script/Engine.SoundBase',load(G+'/Audio/SFX_PH_King_Mumble%d'%i))
defaults(u)
errs+=funcs(u,'''
=== TalkAnim | On:bool
  (bind kk (Utilities|Casting|CastToBP_King :Object $Speaker)
    (:then (Class|BPKing|SetTalking :self kk :On On)))
=== StopTalk
  (call TalkAnim :On false)
  (set Speaking false)
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "NextLine")
  (Class|WBPSubtitle|ShowLine :self $Sub :T ""))
=== Mumble
  (bind n (Math|Integer|%%(Integer) $QIndex 3))
  (Utilities|IsValid $Speaker
    (:"Is Valid"
      (Audio|PlaySoundatLocation :Sound (select (== n 0) $Voice1 (select (== n 1) $Voice2 $Voice3)) :Location (Transformation|GetActorLocation :self $Speaker) :AttenuationSettings "/Game/CastleNews/Audio/ATT_PH_Prop.ATT_PH_Prop")))
=== NextLine
  (if (< $QIndex (Utilities|Array|Length $Queue))
    (set LastLine (Utilities|Array|Get(acopy) $Queue $QIndex))
    (set QIndex (+ $QIndex 1))
    (if $SubtitlesOn
      (Class|WBPSubtitle|ShowLine :self $Sub :T $LastLine))
    (call Mumble)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "NextLine" :Time (+ $LinePause (* $CharSeconds (Math|Conversions|ToFloat(Integer) (Utilities|String|Len $LastLine)))))
    (else (call StopTalk))))
=== Say | Lines:string From:/Script/Engine.Actor
  (set Queue (Utilities|String|ParseIntoArray :SourceString Lines :Delimiter "|" :CullEmptyStrings true))
  (set QIndex 0)
  (set Speaker From)
  (set Speaking true)
  (call TalkAnim :On true)
  (call NextLine)
=== SetScroll | Open:bool
  (set ScrollOpen Open)
  (Widget|SetVisibility :self $ScrollW :InVisibility "Collapsed")
  (if Open
    (Widget|SetVisibility :self $ScrollW :InVisibility "HitTestInvisible"))
  (Audio|PlaySound2D :Sound "%(scroll)s")
=== ToggleScroll
  (bind mode (Utilities|Casting|CastToBP_CastleGameMode :Object (Game|GetGameMode))
    (:then
      (if (or $ScrollOpen (not (Class|BPCastleGameMode|HasScroll :self mode)))
        (if $ScrollOpen
          (call SetScroll :Open false))
        (else
          (bind task (Class|BPCastleGameMode|CurTask :self mode))
          (Class|WBPScroll|Fill :self $ScrollW :Title (Class|BPTaskData|GetTaskName :self task) :Body (Class|BPTaskData|GetScrollText :self task) :HintText (Class|BPTaskData|GetHint :self task) :RewardText (Class|BPTaskData|GetReward :self task))
          (call SetScroll :Open true))))))
=== MakeSub
  (bind a (Utilities|Casting|CastToWBP_Subtitle :Object (UserInterface|CreateWidget :Class "%(ws)s" :OwningPlayer (Game|GetPlayerController :PlayerIndex 0)))
    (:then
      (set Sub a)
      (UserInterface|Viewport|AddtoViewport :self a :ZOrder 5)
      (Widget|SetVisibility :self a :InVisibility "HitTestInvisible"))))
=== MakeScroll
  (bind a (Utilities|Casting|CastToWBP_Scroll :Object (UserInterface|CreateWidget :Class "%(wc)s" :OwningPlayer (Game|GetPlayerController :PlayerIndex 0)))
    (:then
      (set ScrollW a)
      (UserInterface|Viewport|AddtoViewport :self a :ZOrder 10)
      (Widget|SetVisibility :self a :InVisibility "Collapsed"))))
=== EventGraph
(event EventBeginPlay
  (call MakeSub)
  (call MakeScroll))
'''%dict(m1=SFX('King_Mumble1'),m2=SFX('King_Mumble2'),m3=SFX('King_Mumble3'),scroll=SFX('Scroll_Open'),ws=C(G+'/UI/WBP_Subtitle'),wc=C(G+'/UI/WBP_Scroll')))
# ---- game mode: tasks
vars(gm,'Tasks %s[]\nNoticed bool False\nTasksDone int 0\nPendingCall bool False'%TD); defaults(gm); BEL.compile_blueprint(gm); BT_inv(gm)
unreal.get_default_object(gm.generated_class()).set_editor_property('Tasks',[load(G+'/Tasks/'+n) for n in ('DA_Task_1_Goose','DA_Task_2_Candle','DA_Task_3_LeftShoe')])
UI='(Class|BPThirdPersonCharacter|GetHeroUI :self $Hero)'; IC='(Class|BPThirdPersonCharacter|GetInteraction :self $Hero)'; TC='(Class|BPThirdPersonCharacter|GetTorchController :self $Hero)'
comp(h,u.generated_class(),'HeroUI'); done(u,h)
KA='(Actor|GetActorOfClass :ActorClass "%s")'%C(KING)
errs+=funcs(gm,('''
=== HasTask | | Yes:bool
  (return (< $TaskIndex (Utilities|Array|Length $Tasks)))
=== CurTask | | Task:%(TD)s
  (return (Utilities|Array|Get(acopy) $Tasks $TaskIndex))
=== HasScroll | | Yes:bool
  (return (and (call HasTask) (== $TaskStage 1)))
=== HasTaskItem | | Yes:bool
  (if (call HasScroll)
    (return (Class|BPCInteraction|HasItem :self IC_ :Item (Class|BPTaskData|GetRequiredItem :self (call CurTask))))
    (else (return false)))
=== SyncItems
  (bind want (call HasScroll))
  (bind has (call HasTaskItem))
  (for a (Actor|GetAllActorsOfClass :ActorClass "%(TIC)s")
    (bind it (Utilities|Casting|CastToBP_TaskItem :Object a)
      (:then
        (if want
          (Class|BPTaskItem|SetPresent :self it :On (and (not has) (Utilities|String|Contains :SearchIn (Class|BPTaskData|GetRequiredItem :self (call CurTask)) :Substring (Class|BPTaskItem|GetItemId :self it))))
          (else (Class|BPTaskItem|SetPresent :self it :On false)))))))
=== KingSay | Lines:string
  (Class|BPCHeroUI|Say :self UI_ :Lines Lines :From KA_)
=== SaveThrone
  (for a (Actor|GetAllActorsOfClass :ActorClass "%(CPC)s")
    (bind c (Utilities|Casting|CastToBP_Checkpoint :Object a)
      (:then
        (if (Class|BPCheckpoint|GetSafeZone :self c)
          (Class|BPCheckpoint|Activate :self c :Who $Hero))))))
=== PitchReward | Task:%(TD)s
  (Class|BPCTorchController|SetBurnRate :self TC_ :BurnRate (* (Class|BPCTorchController|GetBurnRate :self TC_) (Class|BPTaskData|GetBurnRateMult :self Task)))
=== CompleteTask
  (bind task (call CurTask))
  (call KingSay :Lines (Class|BPTaskData|GetKingDone :self task))
  (Class|BPCInteraction|RemoveItem :self IC_ :Item (Class|BPTaskData|GetRequiredItem :self task))
  (call UnlockDoor :Id (Class|BPTaskData|GetUnlockDoors :self task))
  (call PitchReward :Task task)
  (set ThreatLevel (Class|BPTaskData|GetThreatAfter :self task))
  (set TaskIndex (+ $TaskIndex 1))
  (set TaskStage 0)
  (set TasksDone (+ $TasksDone 1))
  (call ApplyThreat)
  (call SyncItems)
  (Audio|PlaySound2D :Sound "%(sDone)s")
  (call SaveThrone)
=== GiveTask
  (set TaskStage 1)
  (set Noticed false)
  (call KingSay :Lines (Class|BPTaskData|GetKingOffer :self (call CurTask)))
  (call SyncItems)
  (call SaveThrone)
=== TalkToKing
  (if (Class|BPCHeroUI|GetSpeaking :self UI_)
    (Class|BPCHeroUI|NextLine :self UI_)
    (else
      (if (not (call HasTask))
        (call KingSay :Lines "I have run out of errands. Enjoy it. It will not last.")
        (else
          (if (== $TaskStage 0)
            (call GiveTask)
            (else
              (if (call HasTaskItem)
                (call CompleteTask)
                (else (call KingSay :Lines (Class|BPTaskData|GetKingWaiting :self (call CurTask))))))))))))
=== EnterThrone
  (if (and (call HasTask) (not (Class|BPCHeroUI|GetSpeaking :self UI_)))
    (if (== $TaskStage 0)
      (call KingSay :Lines (Class|BPTaskData|GetKingCall :self (call CurTask)))
      (else
        (if (and (call HasTaskItem) (not $Noticed))
          (set Noticed true)
          (call KingSay :Lines (Class|BPTaskData|GetKingNotice :self (call CurTask))))))))
=== ReapplyRewards
  (for t $Tasks
    (if (< (Utilities|Array|FindItem $Tasks t) $TaskIndex)
      (call PitchReward :Task t)))
=== StartRun
  (CameraFades|StartCameraFade :self (Game|GetPlayerCameraManager :PlayerIndex 0) :FromAlpha 1.0 :ToAlpha 0.0 :Duration 1.2 :Color "(R=0.0,G=0.0,B=0.0,A=1.0)" :bShouldFadeAudio true)
  (call LoadIfAsked)
  (call ReapplyRewards)
  (call SyncItems)
  (call ApplyThreat)
  (set Ready true)
''').replace('IC_',IC).replace('UI_',UI).replace('TC_',TC).replace('KA_',KA)%dict(TD=TD,TIC=C(G+'/Interact/BP_TaskItem'),CPC=C(G+'/Core/BP_Checkpoint'),sDone=SFX('Sting_TaskDone')))
ic=load(G+'/Player/BPC_Interaction')
errs+=funcs(ic,'''
=== RemoveItem | Item:string
  (set CarriedItems (Utilities|String|Replace :SourceString $CarriedItems :From (Utilities|String|Append :A Item :B "|") :To ""))
'''); done(ic)
# the throne room checkpoint refills the torch and lets the king speak up
src=open('D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/p5_core.py',encoding='utf8').read(); act=src[src.index('=== Activate'):src.index('=== CheckInside')]%(HERO,SFX('Torch_Light'))
act=act.replace('  (if (not $SafeZone)','  (if $SafeZone\n    (Class|BPCTorchController|RefuelTorch :self (Class|BPThirdPersonCharacter|GetTorchController :self Who) :Amount 1.0)\n    (else',1).replace(':AttenuationSettings "/Game/CastleNews/Audio/ATT_PH_Prop.ATT_PH_Prop"))',':AttenuationSettings "/Game/CastleNews/Audio/ATT_PH_Prop.ATT_PH_Prop")))',1)
errs+=funcs(cp,act); 
errs+=funcs(cp,'''
=== Greet
  (bind mode (Utilities|Casting|CastToBP_CastleGameMode :Object (Game|GetGameMode))
    (:then (Class|BPCastleGameMode|EnterThrone :self mode)))
=== Enter | Who:%s
  (if $SafeZone
    (Class|BPThirdPersonCharacter|SetInSafeZone :self Who :InSafeZone true)
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Greet" :Time 2.0))
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (bind gmode (Utilities|Casting|CastToBP_CastleGameMode :Object (Game|GetGameMode))
    (:then
      (if (and (Class|BPCastleGameMode|GetReady :self gmode) (and (> (- now $LastUsed) $RearmSeconds) (not (Class|BPThirdPersonCharacter|GetIsDown :self Who))))
        (call Activate :Who Who))))
'''%HERO)
# picking up the goose is not quiet
vars(ti,'PickSound /Script/Engine.SoundBase\nPickNoise float 0.0'); defaults(ti); BEL.compile_blueprint(ti); BT_inv(ti)
try: write(ti,'Interact','''(fn Interact (Who)
  (set Taken true)
  (Class|BPCInteraction|AddItem :self (Class|BPThirdPersonCharacter|GetInteraction :self Who) :Item $ItemId)
  (Audio|PlaySound2D :Sound $PickSound)
  (Class|BPCHeroMovement|EmitNoise :self (Class|BPThirdPersonCharacter|GetHeroMovement :self Who) :Loudness $PickNoise)
  (call SetPresent :On false)
  (return true))''')
except Exception as e: errs.append(str(e))
done(gm,cp,ti)
try: write(k,'Interact','''(fn Interact (Who)
  (bind mode (Utilities|Casting|CastToBP_CastleGameMode :Object (Game|GetGameMode))
    (:then (Class|BPCastleGameMode|TalkToKing :self mode)))
  (return true))''')
except Exception as e:
    try:
        errs+=funcs(k,'''
=== Talk
  (bind mode (Utilities|Casting|CastToBP_CastleGameMode :Object (Game|GetGameMode))
    (:then (Class|BPCastleGameMode|TalkToKing :self mode)))
'''); write(k,'Interact','(fn Interact (Who)\n  (call Talk)\n  (return true))')
    except Exception as e2: errs.append(str(e2))
done(k)
bind_input(h,'IA_Scroll','HeroUI','BPCHeroUI',{'Started':'ToggleScroll'}); mapkeys(add=[('IA_Scroll','Tab'),('IA_Scroll','Gamepad_Special_Left')]); done(h)
for e in errs: log('ERR '+e)
