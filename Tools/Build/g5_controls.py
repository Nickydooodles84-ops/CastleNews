# Controls made easy to find: a Controls page in the main and pause menus, and on-screen key prompts. Run after g5_torch. Safe to re-run.
# If a key in IMC_Default changes, change it in KEYS (and HINT / the prompt key) too.
import cnui, importlib; importlib.reload(cnui)
KEYS=[('Move','W A S D','Left stick'),('Look','Mouse','Right stick'),('Run','Hold Shift','Hold LB'),('Sneak (quiet)','Hold Ctrl','Press left stick'),('Jump','Space','D-pad up'),
 ('Use, open, hide, light torch','E','A'),('Stronger torch (burns faster)','Hold right mouse','Hold LT'),('Turn torch down (lasts longer)','C','B'),('Put out torch (relight at a fire)','Hold F','Hold Y'),
 ('Shove','Q','X'),('Throw (hold to aim)','Left mouse','RT'),('Read task scroll','Tab','View'),('Pause and controls','P or Esc','Menu')]
HINT='Right mouse  stronger torch      C  turn torch down      E  use      P  all controls'
PROMPTS={'BP_TaskItem':'Pick up','BP_HideSpot':'Hide','BP_Throwable':'Pick up','BP_Door':'Use door','BP_Fireplace':'Light torch'}
V_=lambda b,n: '(Variables|%s|Get%s)'%(b,n); LC=unreal.LinearColor; M2=unreal.Margin; errs=[]; I=G+'/Interact/'; HERO='/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'
SC=lambda r,g,b,a=1: unreal.SlateColor(LC(r,g,b,a)); PALE=SC(.86,.78,.62); DIM=SC(.62,.56,.45); AMBER=SC(.95,.62,.25); FILL=unreal.SlateChildSize(1.0,unreal.SlateSizeRule.FILL); SH=dict(shadow_offset=unreal.Vector2D(2,2),shadow_color_and_opacity=LC(0,0,0,.9))
def font(size,face='Regular'): f=unreal.SlateFontInfo(); f.set_editor_property('font_object',unreal.load_asset('/Engine/EngineFonts/Roboto')); f.set_editor_property('typeface_font_name',face); f.set_editor_property('size',size); return f
def canvas(x,anc,off,al=(0,0)):
    a=unreal.Anchors(); a.set_editor_property('minimum',unreal.Vector2D(*anc[:2])); a.set_editor_property('maximum',unreal.Vector2D(*anc[2:])); s=x.get_editor_property('slot'); s.set_anchors(a); s.set_offsets(M2(*off)); s.set_alignment(unreal.Vector2D(*al))
pad=lambda x,*m: x.get_editor_property('slot').set_padding(M2(*m))
# ---- menu page
w=load(G+'/UI/WBP_Menu'); RC=load(G+'/UI/WBP_MenuRow').generated_class(); cnui.add(w,'VerticalBox','PageControls','Pages')
def line(i,a,b,c,f,col):
    hb=cnui.add(w,'HorizontalBox','Ctl_%02d'%i,'PageControls'); pad(hb,18,0,0,7)
    for n,t,k in (('A',a,1.6),('B',b,.95),('C',c,.75)):
        x=cnui.add(w,'TextBlock','Ctl_%02d%s'%(i,n),'Ctl_%02d'%i,text=t,font=f,color_and_opacity=col if n=='A' or i==0 else AMBER); x.get_editor_property('slot').set_size(unreal.SlateChildSize(k,unreal.SlateSizeRule.FILL))
line(0,'','Keyboard and mouse','Controller',font(15,'Bold'),DIM)
for i,k in enumerate(KEYS): line(i+1,*k,font(17),PALE)
for n,pg,lab,key,ix in (('Controls','PageRoot','Controls','controls',4),('CBack','PageControls','Back','back',-1)):
    x=cnui.add(w,RC,'Row_'+n,pg,var=True,index=ix); setprops(x,Label=lab,Key=key,HasValue=False); pad(x,0,14 if n=='CBack' else 0,0,6)
BEL.compile_blueprint(w); BT_inv(w); R=lambda n: V_('WBP_Menu','Row_'+n)
errs+=funcs(w,'''
=== FocusPage
  (if (== $Page 1) (Class|WBPMenuRow|TakeFocus :self R_Quality))
  (if (== $Page 2) (Class|WBPMenuRow|TakeFocus :self R_No))
  (if (== $Page 3) (Class|WBPMenuRow|TakeFocus :self R_CBack))
  (if (== $Page 0)
    (if (Widget|GetIsEnabled :self R_Primary)
      (Class|WBPMenuRow|TakeFocus :self R_Primary)
      (else (Class|WBPMenuRow|TakeFocus :self R_New))))
=== ShowPage | P:int
  (Class|WBPMenuRow|Setup :self R_Controls :M self)
  (Class|WBPMenuRow|Setup :self R_CBack :M self)
  (set Page P)
  (Class|WidgetSwitcher|SetActiveWidgetIndex :self PAGES_ :ActiveWidgetIndex P)
  (call Refresh)
  (call FocusPage)
=== Act | Key:string
  (if (== Key "primary") (call Primary))
  (if (== Key "restart") (Class|BPCastleGameInstance|StartLevel :self $Inst :Fresh false))
  (if (== Key "new") (call NewGame))
  (if (== Key "settings") (call ShowPage :P 1))
  (if (== Key "controls") (call ShowPage :P 3))
  (if (== Key "quit") (call Quit))
  (if (== Key "back") (call Back))
  (if (== Key "confirm") (Class|BPCastleGameInstance|StartLevel :self $Inst :Fresh true))
'''.replace('PAGES_',V_('WBP_Menu','Pages')).replace('R_Quality',R('Quality')).replace('R_No)',R('No')+')').replace('R_CBack',R('CBack')).replace('R_Controls',R('Controls')).replace('R_Primary',R('Primary')).replace('R_New',R('New'))); done(w)
# ---- on-screen: what the Use key does right now, and a short key line when a run starts
p=load(G+'/UI/WBP_Prompts')
x=cnui.add(p,'TextBlock','UseText','Root',var=True,text='',font=font(24,'Bold'),color_and_opacity=PALE,justification=unreal.TextJustify.CENTER,**SH); canvas(x,(.2,.67,.8,.67),(0,0,0,50))
x=cnui.add(p,'TextBlock','HintText','Root',var=True,text=HINT,font=font(18),color_and_opacity=PALE,justification=unreal.TextJustify.CENTER,**SH); canvas(x,(0,1,1,1),(0,-56,0,36))
BEL.compile_blueprint(p); BT_inv(p)
errs+=funcs(p,'''
=== ShowUse | T:string
  (Widget|SetText(Text) :self %s :InText (Utilities|Text|ToText(String) :InString T))
=== HideHint
  (Widget|SetVisibility :self %s :InVisibility "Collapsed")
'''%(V_('WBP_Prompts','UseText'),V_('WBP_Prompts','HintText'))); done(p)
b=load(I+'BP_InteractBase'); vars(b,'Prompt string "Use"'); defaults(b); done(b)
for n,t in list(PROMPTS.items())+[('../NPC/BP_King','Talk')]:
    c=load(G+'/NPC/BP_King' if 'King' in n else I+n); BEL.compile_blueprint(c); unreal.get_default_object(c.generated_class()).set_editor_property('Prompt',t); done(c)
u=load(G+'/Player/BPC_HeroUI'); vars(u,'HintSeconds float 20.0'); defaults(u); BEL.compile_blueprint(u); BT_inv(u)
errs+=funcs(u,('''
=== UseTick
  (bind ch (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object (Components|GetOwner))
    (:then
      (if (Class|BPCInteraction|GetHiding :self IC_)
        (Class|WBPPrompts|ShowUse :self $PromptW :T "E   Come out")
        (else
          (if (Class|BPCInteraction|GetHasFocus :self IC_)
            (Class|WBPPrompts|ShowUse :self $PromptW :T (Utilities|String|Append :A "E   " :B (Class|BPInteractBase|GetPrompt :self (Class|BPCInteraction|GetFocus :self IC_))))
            (else (Class|WBPPrompts|ShowUse :self $PromptW :T ""))))))))
=== EndHint
  (Class|WBPPrompts|HideHint :self $PromptW)
=== EventGraph
(event EventBeginPlay
  (call MakeSub)
  (call MakeScroll)
  (call MakePrompts)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "UseTick" :Time 0.12 :bLooping true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "EndHint" :Time $HintSeconds))
''').replace('IC_','(Class|BPThirdPersonCharacter|GetInteraction :self ch)')); done(u)
for e in errs: log('ERR '+e)
