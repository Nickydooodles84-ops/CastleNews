# Torch life and fireplaces (Blueprints). Safe to re-run. Placement in the level: g5_level. Tune the numbers in LIFE.
import cnui, importlib; importlib.reload(cnui)
LIFE=dict(BurnRate=1/60.0,         # life used per second at normal strength: 1/60 = 1 minute from full to out
          RaisedBurnMultiplier=2.0,   # strengthened: 30 seconds
          LoweredBurnMultiplier=0.5,  # turned down: 2 minutes
          MinFuelScale=0.3, LowFuelThreshold=0.2)   # light left just before it dies; when flicker and the warning start
HERO='/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'; V=unreal.Vector; LC=unreal.LinearColor; errs=[]
C=lambda p: p+'.'+p.rsplit('/',1)[1]+'_C'; SFX=lambda n: G+'/Audio/SFX_PH_%s.SFX_PH_%s'%(n,n)
t=load(G+'/Player/Torch/BPC_TorchController'); u=load(G+'/Player/BPC_HeroUI'); cp=load(G+'/Core/BP_Checkpoint')
# ---- message line (bottom centre, above the subtitles)
w=cnui.wbp(G+'/UI/WBP_Prompts'); cnui.add(w,'CanvasPanel','Root')
def canvas(x,anc,off,al=(0,0),auto=False):
    a=unreal.Anchors(); a.set_editor_property('minimum',unreal.Vector2D(*anc[:2])); a.set_editor_property('maximum',unreal.Vector2D(*anc[2:]))
    s=x.get_editor_property('slot'); s.set_anchors(a); s.set_offsets(unreal.Margin(*off)); s.set_alignment(unreal.Vector2D(*al)); s.set_auto_size(auto)
def font(size,face='Regular'): f=unreal.SlateFontInfo(); f.set_editor_property('font_object',unreal.load_asset('/Engine/EngineFonts/Roboto')); f.set_editor_property('typeface_font_name',face); f.set_editor_property('size',size); return f
SC=lambda r,g,b,a=1: unreal.SlateColor(LC(r,g,b,a))
x=cnui.add(w,'TextBlock','MsgText','Root',var=True,text='',font=font(24),color_and_opacity=SC(.95,.62,.25),justification=unreal.TextJustify.CENTER,shadow_offset=unreal.Vector2D(2,2),shadow_color_and_opacity=LC(0,0,0,.9)); canvas(x,(.2,.74,.8,.74),(0,0,0,50))
BEL.compile_blueprint(w); BT_inv(w)
errs+=funcs(w,'''
=== ShowMsg | T:string
  (Widget|SetText(Text) :self (Variables|WBP_Prompts|GetMsgText) :InText (Utilities|Text|ToText(String) :InString T))
'''); done(w)
vars(u,'PromptW %s'%(G+'/UI/WBP_Prompts')); defaults(u); BEL.compile_blueprint(u); BT_inv(u)
errs+=funcs(u,'''
=== MakePrompts
  (bind pw (Utilities|Casting|CastToWBP_Prompts :Object (UserInterface|CreateWidget :Class "%s" :OwningPlayer (Game|GetPlayerController :PlayerIndex 0)))
    (:then
      (set PromptW pw)
      (UserInterface|Viewport|AddtoViewport :self pw :ZOrder 4)
      (Widget|SetVisibility :self pw :InVisibility "HitTestInvisible")))
=== ClearMessage
  (Class|WBPPrompts|ShowMsg :self $PromptW :T "")
=== ShowMessage | T:string Seconds:float
  (Class|WBPPrompts|ShowMsg :self $PromptW :T T)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ClearMessage" :Time Seconds)
=== EventGraph
(event EventBeginPlay
  (call MakeSub)
  (call MakeScroll)
  (call MakePrompts))
'''%C(G+'/UI/WBP_Prompts')); done(u)
# ---- torch: warn when low, go out at zero, and come back only at a fire
vars(t,'WarnedLow bool False\nLowText string "The torch is burning low. Find a fire."\nOutText string "The torch has burnt out. Relight it at a fire."\nLitText string "The torch burns bright again."'); defaults(t); BEL.compile_blueprint(t); BT_inv(t)
ST=lambda n: '(Utilities|Enum|LiteralenumE_TorchState :Enum "NewEnumerator%d")'%n
SNUFFED='(Utilities|Enum|Equal(Enum) :A $TorchState :B %s)'%ST(3)
errs+=funcs(t,'''
=== Tell | T:string
  (bind ch (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object (Components|GetOwner))
    (:then (Class|BPCHeroUI|ShowMessage :self (Class|BPThirdPersonCharacter|GetHeroUI :self ch) :T T :Seconds 4.0)))
=== BurnFuel
  (set Fuel (Math|Float|Clamp(Float) :Value (- $Fuel (* (* $BurnRate $BurnMult) $UpdateInterval)) :Min 0.0 :Max 1.0))
  (if (and (<= $Fuel 0.0) (not SNUFFED_))
    (set TorchState S3_)
    (call ApplyStateTargets)
    (call Tell :T $OutText))
  (if (and (< $Fuel $LowFuelThreshold) (and (> $Fuel 0.0) (not $WarnedLow)))
    (set WarnedLow true)
    (call Tell :T $LowText))
=== RefuelTorch | Amount:float
  (set Fuel (Math|Float|Clamp(Float) :Value (+ $Fuel Amount) :Min 0.0 :Max 1.0))
  (if (> $Fuel $LowFuelThreshold)
    (set WarnedLow false))
=== NeedsFire | | Yes:bool
  (return (or SNUFFED_ (< $Fuel 0.97)))
=== RelightAtFire | Amount:float
  (call RefuelTorch :Amount Amount)
  (if SNUFFED_
    (set TorchState S0_)
    (if $RaiseHeld
      (set TorchState S1_)))
  (call ApplyStateTargets)
  (call Tell :T $LitText)
=== ToggleSnuff
  (if SNUFFED_
    (if (> $Fuel 0.0)
      (set TorchState S0_)
      (call ApplyStateTargets)
      (else (call Tell :T $OutText)))
    (else
      (set TorchState S3_)
      (call ApplyStateTargets)))
'''.replace('SNUFFED_',SNUFFED).replace('S0_',ST(0)).replace('S1_',ST(1)).replace('S3_',ST(3)))
BEL.compile_blueprint(t); d=unreal.get_default_object(t.generated_class())
for k,v in LIFE.items(): d.set_editor_property(k,v)
done(t)
# ---- fireplace: interact with it to light the torch and fill its life
I=G+'/Interact/'; f=bp(I+'BP_Fireplace',I+'BP_InteractBase'); vars(f,'RelightAmount float 1.0\nTimesUsed int 0')
m=comp(f,unreal.StaticMeshComponent,'Bowl','Root'); setprops(m,static_mesh=load(G+'/Greybox/Props/SM_Prop_Brazier_00'))
n=comp(f,unreal.NiagaraComponent,'Fire','Root'); setprops(n,asset=load(G+'/Placeholder/NS_PH_Fire'),relative_location=V(0,0,118),relative_scale3d=V(2.2,2.2,1.6))
n=comp(f,unreal.NiagaraComponent,'Embers','Root'); setprops(n,asset=load(G+'/Placeholder/NS_PH_Embers'),relative_location=V(0,0,118))
l=comp(f,unreal.PointLightComponent,'FireLight','Root'); setprops(l,relative_location=V(0,0,165),intensity_units=unreal.LightUnits.LUMENS,intensity=500.0,attenuation_radius=700.0,light_color=unreal.Color(r=255,g=140,b=61,a=255),cast_shadows=True,source_radius=8.0)
a=comp(f,unreal.AudioComponent,'Crackle','Root'); setprops(a,sound=load(G+'/Audio/SFX_PH_Torch_Loop'),attenuation_settings=load(G+'/Audio/ATT_PH_Prop'),relative_location=V(0,0,118),volume_multiplier=.8)
for q in ('Interact','CanInteract'):
    if q not in [str(g.get_name()) for g in BT.list_graphs(f)]: BEL.add_function_override(f,q)
BT_inv(f); BEL.compile_blueprint(f); BT_inv(f); TC='(Class|BPThirdPersonCharacter|GetTorchController :self Who)'
for q,code in (('CanInteract','(fn CanInteract (Who)\n  (return (and $Enabled (Class|BPCTorchController|NeedsFire :self %s))))'%TC),('Interact','''(fn Interact (Who)
  (set TimesUsed (+ $TimesUsed 1))
  (Class|BPCTorchController|RelightAtFire :self %s :Amount $RelightAmount)
  (Audio|PlaySoundatLocation :Sound "%s" :Location (Transformation|GetActorLocation) :AttenuationSettings "/Game/CastleNews/Audio/ATT_PH_Prop.ATT_PH_Prop")
  (return true))'''%(TC,SFX('Torch_Light')))):
    try: write(f,q,code)
    except Exception as e: errs.append(str(e))
defaults(f); done(f)
for e in errs: log('ERR '+e)
for g in ('BurnFuel','RelightAtFire','ToggleSnuff','NeedsFire'): log(BT.read_graph_dsl(BT.get_graph(t,g)))
log(BT.read_graph_dsl(BT.get_graph(f,'Interact')))
