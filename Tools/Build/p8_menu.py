# Phase 8b: WBP_MenuRow, WBP_Menu, BP_MenuGameMode, pause input on the hero. Run after p8_shell.
import cnui, importlib; importlib.reload(cnui)
LC=unreal.LinearColor; M2=unreal.Margin; HERO='/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'; CO=G+'/Core/'; C=lambda p: p+'.'+p.rsplit('/',1)[1]+'_C'; SFX=lambda n: G+'/Audio/SFX_PH_%s.SFX_PH_%s'%(n,n)
PC='(Game|GetPlayerController :PlayerIndex 0)'; errs=[]; MENU=G+'/UI/WBP_Menu'; ROW=G+'/UI/WBP_MenuRow'; GI=CO+'BP_CastleGameInstance'
gi=load(GI); w=cnui.wbp(MENU); r=cnui.wbp(ROW); u=load(G+'/Player/BPC_HeroUI'); h=load(HERO)
def anchors(a,b,c,d): x=unreal.Anchors(); x.set_editor_property('minimum',unreal.Vector2D(a,b)); x.set_editor_property('maximum',unreal.Vector2D(c,d)); return x
def canvas(x,anc,off,al=(0,0)): s=x.get_editor_property('slot'); s.set_anchors(anchors(*anc)); s.set_offsets(M2(*off)); s.set_alignment(unreal.Vector2D(*al))
def font(size,face='Regular'): f=unreal.SlateFontInfo(); f.set_editor_property('font_object',unreal.load_asset('/Engine/EngineFonts/Roboto')); f.set_editor_property('typeface_font_name',face); f.set_editor_property('size',size); return f
SC=lambda r_,g,b,a=1: unreal.SlateColor(LC(r_,g,b,a)); FILL=unreal.SlateChildSize(1.0,unreal.SlateSizeRule.FILL); PALE=SC(.86,.78,.62); VC=unreal.VerticalAlignment.V_ALIGN_CENTER
def flat(c): b=unreal.SlateBrush(); b.set_editor_property('draw_as',unreal.SlateBrushDrawType.IMAGE); b.set_editor_property('tint_color',c); return b
def style(): s=unreal.ButtonStyle(); [s.set_editor_property(k,flat(SC(1,1,1,1))) for k in ('normal','hovered','pressed','disabled')]; s.set_editor_property('normal_padding',M2(18,7,18,7)); s.set_editor_property('pressed_padding',M2(18,7,18,7)); return s
def bindw(b,widget,event,func):
    g=BT.get_graph(b,'EventGraph'); before={n.get_name() for n in BT.find_nodes(g)}
    cnui._ts().call_method('BindToEventProperty',(b,event,widget,unreal.Button.static_class())); BT_inv(b)
    n=[x for x in BT.find_nodes(g) if x.get_name() not in before]
    if not n: return   # already bound by an earlier run
    ni=BT._get_node_info(n[0]); c=BT.create_node(g,'CallFunction|'+func,unreal.IntPoint(ni.position.x+400,ni.position.y))
    BT.connect_pins(next(p for p in ni.output_pins if p.name=='then').pin_id,BT._get_node_info(c).input_pins[0].pin_id)
# ---- stubs so the two widgets can refer to each other
for f in (('Act','Key:string'),('Adjust','Key:string Dir:int')): fn(w,*f)
BEL.compile_blueprint(w); BT_inv(w)
# ---- row: one focusable button (label), plus < value > for settings
cnui.add(r,'HorizontalBox','Line')
b=cnui.add(r,'Button','Btn','Line',var=True,widget_style=style(),background_color=LC(0,0,0,0)); b.get_editor_property('slot').set_size(FILL)
x=cnui.add(r,'TextBlock','LabelText','Btn',var=True,text='Label',font=font(26),color_and_opacity=PALE); x.get_editor_property('slot').set_horizontal_alignment(unreal.HorizontalAlignment.H_ALIGN_LEFT)
cnui.add(r,'HorizontalBox','ValueBox','Line',var=True)
for n,t in (('Less','<'),('More','>')):
    if n=='More':
        sz=cnui.add(r,'SizeBox','ValueSize','ValueBox'); sz.set_width_override(190.0)
        v=cnui.add(r,'TextBlock','ValueText','ValueSize',var=True,text='0',font=font(24),color_and_opacity=PALE,justification=unreal.TextJustify.CENTER); v.get_editor_property('slot').set_vertical_alignment(VC)
    b=cnui.add(r,'Button',n,'ValueBox',var=True,widget_style=style(),background_color=LC(0,0,0,0),is_focusable=False); cnui.add(r,'TextBlock',n+'Text',n,text=t,font=font(24,'Bold'),color_and_opacity=PALE)
vars(r,'Label text "Row"\nKey string ""\nHasValue bool False\nMenu %s\nLeftKeys struct:/Script/InputCore.Key[]\nRightKeys struct:/Script/InputCore.Key[]'%MENU); defaults(r); BEL.compile_blueprint(r); BT_inv(r)
V=lambda b,n: '(Variables|%s|Get%s)'%(b,n)
errs+=funcs(r,('''
=== SetLabel | T:text
  (Widget|SetText(Text) :self LABEL_ :InText T)
=== ShowValue | T:string
  (Widget|SetText(Text) :self VALUE_ :InText (Utilities|Text|ToText(String) :InString T))
=== Tint | On:bool
  (if On
    (Class|Button|SetBackgroundColor :self BTN_ :BackgroundColor "(R=0.55,G=0.16,B=0.03,A=0.85)")
    (Audio|PlaySound2D :Sound "CLICK_" :VolumeMultiplier 0.35)
    (else (Class|Button|SetBackgroundColor :self BTN_ :BackgroundColor "(R=0.0,G=0.0,B=0.0,A=0.0)")))
=== TakeFocus
  (Widget|SetKeyboardFocus :self BTN_)
=== Setup | M:%s
  (set Menu M)
  (call SetLabel :T $Label)
  (if (not $HasValue)
    (Widget|SetVisibility :self BOX_ :InVisibility "Collapsed"))
=== PressLess
  (if $HasValue (Class|WBPMenu|Adjust :self $Menu :Key $Key :Dir -1))
=== PressMore
  (if $HasValue (Class|WBPMenu|Adjust :self $Menu :Key $Key :Dir 1))
=== Press
  (if $HasValue
    (call PressMore)
    (else
      (Audio|PlaySound2D :Sound "CLICK_")
      (Class|WBPMenu|Act :self $Menu :Key $Key)))
=== EventGraph
(event Input|EventOnAddedToFocusPath (InFocusEvent)
  (call Tint :On true))
(event Input|EventOnRemovedFromFocusPath (InFocusEvent)
  (call Tint :On false))
(event Mouse|EventOnMouseEnter (MyGeometry MouseEvent)
  (call TakeFocus))
'''%MENU).replace('LABEL_',V('WBP_MenuRow','LabelText')).replace('VALUE_',V('WBP_MenuRow','ValueText')).replace('BTN_',V('WBP_MenuRow','Btn')).replace('BOX_',V('WBP_MenuRow','ValueBox')).replace('CLICK_',SFX('UI_Click')))
def keys(b,**k):
    d=unreal.get_default_object(b.generated_class())
    for n,v in k.items():
        o=[]
        for x in v: q=unreal.Key(); q.set_editor_property('key_name',x); o.append(q)
        d.set_editor_property(n,o)
HAS=lambda arr: '(>= (Utilities|Array|FindItem $%s (Input|KeyEvent|GetKey InKeyEvent)) 0)'%arr
def override(b,name,code):
    if name not in [str(g.get_name()) for g in BT.list_graphs(b)]: BEL.add_function_override(b,name)
    BT_inv(b)
    for n in BT.find_nodes(BT.get_graph(b,name)):   # drop nodes left by an earlier run
        if 'FunctionEntry' not in n.get_name(): BT.delete_node(n)
    try: write(b,name,code)
    except Exception as e: errs.append(str(e))
# preview pass: a focused button would otherwise turn left/right into navigation first
if 'OnKeyDown' in [str(g.get_name()) for g in BT.list_graphs(r)]: BEL.remove_function_graph(r,'OnKeyDown'); BT_inv(r)
override(r,'OnPreviewKeyDown','''(fn OnPreviewKeyDown (MyGeometry InKeyEvent)
  (if (and $HasValue '''+HAS('LeftKeys')+''')
    (call PressLess)
    (return (Widget|EventReply|Handled))
    (else
      (if (and $HasValue '''+HAS('RightKeys')+''')
        (call PressMore)
        (return (Widget|EventReply|Handled))
        (else (return (Widget|EventReply|Unhandled)))))))''')
for n,f in (('Btn','Press'),('Less','PressLess'),('More','PressMore')):
    try: bindw(r,n,'OnClicked',f)
    except Exception as e: errs.append('bind %s %s'%(n,e))
keys(r,LeftKeys=['Left','Gamepad_DPad_Left','Gamepad_LeftStick_Left'],RightKeys=['Right','Gamepad_DPad_Right','Gamepad_LeftStick_Right']); done(r)
# ---- menu layout
cnui.add(w,'CanvasPanel','Root'); s=cnui.add(w,'Border','Shade','Root',var=True,brush_color=LC(0,0,0,.35)); canvas(s,(0,0,1,1),(0,0,0,0))
s=cnui.add(w,'Border','Panel','Root',brush_color=LC(.008,.006,.005,.82),padding=M2(60,70,40,40)); canvas(s,(0,0,0,1),(0,0,820,0))
cnui.add(w,'VerticalBox','Col','Panel'); pad=lambda x,*m: x.get_editor_property('slot').set_padding(M2(*m))
pad(cnui.add(w,'TextBlock','Title','Col',var=True,text='Resident Medieval',font=font(54,'Bold'),color_and_opacity=SC(.95,.62,.25)),0,0,0,36)
x=cnui.add(w,'WidgetSwitcher','Pages','Col',var=True); x.get_editor_property('slot').set_size(FILL)
for p in ('PageRoot','PageSettings','PageConfirm'): cnui.add(w,'VerticalBox',p,'Pages')
cnui.add(w,'TextBlock','ConfirmText','PageConfirm',text='Start again from the beginning? The next save replaces your old one.',font=font(22),color_and_opacity=PALE,auto_wrap_text=True); pad(cnui.get(w,'ConfirmText'),18,0,0,24)
RC=load(ROW).generated_class(); ROWS=[('Primary','PageRoot','Continue','primary',0),('Restart','PageRoot','Restart from Last Save','restart',0),('New','PageRoot','New Game','new',0),('Settings','PageRoot','Settings','settings',0),('Quit','PageRoot','Quit','quit',0),
 ('Quality','PageSettings','Graphics','quality',1),('Window','PageSettings','Display','window',1),('Res','PageSettings','Resolution','res',1),('Bright','PageSettings','Brightness','bright',1),('Master','PageSettings','Master volume','master',1),('Amb','PageSettings','Ambience','amb',1),('Fx','PageSettings','Effects','fx',1),('Voice','PageSettings','Voices','voice',1),('Subs','PageSettings','Subtitles','subs',1),('Back','PageSettings','Back','back',0),
 ('No','PageConfirm','No, go back','back',0),('Yes','PageConfirm','Yes, start again','confirm',0)]
for n,pg,lab,key,val in ROWS:
    x=cnui.add(w,RC,'Row_'+n,pg,var=True,index=1 if n=='Restart' else -1); setprops(x,Label=lab,Key=key,HasValue=bool(val)); pad(x,0,0,0,6)
x=cnui.add(w,'TextBlock','Note','PageRoot',var=True,text='',font=font(17),color_and_opacity=SC(.55,.5,.42),auto_wrap_text=True); pad(x,18,24,0,0)
cnui.add(w,'TextBlock','Keys','Col',text='Arrows or D-pad: move and change    Enter or A: select    Esc or B: back',font=font(15),color_and_opacity=SC(.45,.41,.35))
vars(w,'InGame bool False\nPage int 0\nInst %s\nBackKeys struct:/Script/InputCore.Key[]\nPauseKeys struct:/Script/InputCore.Key[]'%GI); defaults(w); BEL.compile_blueprint(w); BT_inv(w)
R=lambda n: V('WBP_Menu','Row_'+n); vals=[x for x in ROWS if x[4]]
errs+=funcs(w,('''
=== Refresh
'''+'\n'.join('  (Class|WBPMenuRow|ShowValue :self %s :T (Class|BPCastleGameInstance|ValueOf :self $Inst :Key "%s"))'%(R(n),k) for n,_,_,k,_ in vals)+'''
=== FocusPage
  (if (== $Page 1) (Class|WBPMenuRow|TakeFocus :self R_Quality))
  (if (== $Page 2) (Class|WBPMenuRow|TakeFocus :self R_No))
  (if (== $Page 0)
    (if (Widget|GetIsEnabled :self R_Primary)
      (Class|WBPMenuRow|TakeFocus :self R_Primary)
      (else (Class|WBPMenuRow|TakeFocus :self R_New))))
=== ShowPage | P:int
  (set Page P)
  (Class|WidgetSwitcher|SetActiveWidgetIndex :self PAGES_ :ActiveWidgetIndex P)
  (call Refresh)
  (call FocusPage)
=== GrabInst
  (bind gi (Utilities|Casting|CastToBP_CastleGameInstance :Object (Game|GetGameInstance))
    (:then (set Inst gi)))
=== Open | Game:bool
  (set InGame Game)
  (call GrabInst)
'''+'\n'.join('  (Class|WBPMenuRow|Setup :self %s :M self)'%R(x[0]) for x in ROWS)+'''
  (UserInterface|Viewport|AddtoViewport :self self :ZOrder 50)
  (if Game
    (Widget|SetText(Text) :self TITLE_ :InText "Paused")
    (Class|WBPMenuRow|SetLabel :self R_Primary :T "Resume")
    (Class|WBPMenuRow|SetLabel :self R_Quit :T "Quit to Main Menu")
    (Widget|SetText(Text) :self NOTE_ :InText "The game saves in the throne room and when you pass a candle in a doorway.")
    (Game|SetGamePaused :bPaused true)
    (else
      (Widget|SetVisibility :self R_Restart :InVisibility "Collapsed")
      (Widget|SetIsEnabled :self R_Primary :bInIsEnabled (SaveGame|DoesSaveGameExist :SlotName (Class|BPCastleGameInstance|GetSlotName :self $Inst) :UserIndex 0))))
  (Input|SetInputModeUIOnly :PlayerController PC_ :InWidgetToFocus self)
  (Class|PlayerController|SetShowMouseCursor :self PC_ :bShowMouseCursor true)
  (call ShowPage :P 0)
=== Resume
  (Game|SetGamePaused :bPaused false)
  (Class|PlayerController|SetShowMouseCursor :self PC_ :bShowMouseCursor false)
  (Input|SetInputModeGameOnly :PlayerController PC_)
  (Widget|RemovefromParent :self self)
=== Back
  (if (== $Page 0)
    (if $InGame (call Resume))
    (else (call ShowPage :P 0)))
=== Quit
  (if $InGame
    (Game|OpenLevel(byName) :LevelName (Class|BPCastleGameInstance|GetMenuLevel :self $Inst))
    (else (Game|QuitGame :SpecificPlayer PC_)))
=== Primary
  (if $InGame
    (call Resume)
    (else (Class|BPCastleGameInstance|StartLevel :self $Inst :Fresh false)))
=== NewGame
  (if (or $InGame (SaveGame|DoesSaveGameExist :SlotName (Class|BPCastleGameInstance|GetSlotName :self $Inst) :UserIndex 0))
    (call ShowPage :P 2)
    (else (Class|BPCastleGameInstance|StartLevel :self $Inst :Fresh true)))
=== Act | Key:string
  (if (== Key "primary") (call Primary))
  (if (== Key "restart") (Class|BPCastleGameInstance|StartLevel :self $Inst :Fresh false))
  (if (== Key "new") (call NewGame))
  (if (== Key "settings") (call ShowPage :P 1))
  (if (== Key "quit") (call Quit))
  (if (== Key "back") (call Back))
  (if (== Key "confirm") (Class|BPCastleGameInstance|StartLevel :self $Inst :Fresh true))
=== Adjust | Key:string Dir:int
  (Class|BPCastleGameInstance|Nudge :self $Inst :Key Key :Dir Dir)
  (Audio|PlaySound2D :Sound "%s" :VolumeMultiplier 0.6)
  (call Refresh)
'''%SFX('UI_Click')).replace('PC_',PC).replace('PAGES_',V('WBP_Menu','Pages')).replace('TITLE_',V('WBP_Menu','Title')).replace('NOTE_',V('WBP_Menu','Note')).replace('R_Quality',R('Quality')).replace('R_No)',R('No')+')').replace('R_Primary',R('Primary')).replace('R_Restart',R('Restart')).replace('R_New',R('New')).replace('R_Quit',R('Quit')))
override(w,'OnKeyDown','''(fn OnKeyDown (MyGeometry InKeyEvent)
  (if (or '''+HAS('BackKeys')+''' (and $InGame '''+HAS('PauseKeys')+'''))
    (call Back)
    (return (Widget|EventReply|Handled))
    (else (return (Widget|EventReply|Unhandled)))))''')
# the menu takes focus itself, then passes it to the first row (also when an empty area is clicked)
override(w,'OnFocusReceived','''(fn OnFocusReceived (MyGeometry InFocusEvent)
  (call FocusPage)
  (return (Widget|EventReply|Handled)))''')
BEL.compile_blueprint(w); unreal.get_default_object(w.generated_class()).set_editor_property('is_focusable',True)
keys(w,BackKeys=['Escape','Gamepad_FaceButton_Right'],PauseKeys=['P','Gamepad_Special_Right']); done(w,r)
# ---- main menu game mode, and pause on the hero
m=bp(CO+'BP_MenuGameMode',unreal.GameModeBase); BEL.compile_blueprint(m); unreal.get_default_object(m.generated_class()).set_editor_property('default_pawn_class',None)
MK='''(bind menu (Utilities|Casting|CastToWBP_Menu :Object (UserInterface|CreateWidget :Class "%s" :OwningPlayer %s))
    (:then (Class|WBPMenu|Open :self menu :Game %%s)))'''%(C(MENU),PC)
errs+=funcs(m,'=== EventGraph\n(event EventBeginPlay\n  %s)\n'%(MK%'false')); done(m)
errs+=funcs(u,'=== OpenPause\n  %s\n'%(MK%'true')); done(u)
ia('IA_Pause','press'); bind_input(h,'IA_Pause','HeroUI','BPCHeroUI',{'Started':'OpenPause'})
mapkeys(add=[('IA_Pause','Escape'),('IA_Pause','P'),('IA_Pause','Gamepad_Special_Right')],remove=[('IA_DebugNewGame','F9')] if EAL.does_asset_exist('/Game/Input/Actions/IA_DebugNewGame') else [])
# the temporary F9 key from Phase 5 is replaced by the menu
if EAL.does_asset_exist('/Game/Input/Actions/IA_DebugNewGame'):
    g=BT.get_graph(h,'EventGraph')
    for n in BT.find_nodes(g):
        if 'IA_DebugNewGame' in BT._get_node_info(n).type_id:
            for p_ in BT._get_node_info(n).output_pins:
                for c_ in p_.connected_pins:
                    if p_.type_id=='Exec': BT.delete_node(c_.node)
            BT.delete_node(n)
    done(h); log('refs %s'%EAL.find_package_referencers_for_asset('/Game/Input/Actions/IA_DebugNewGame')); log('deleted %s'%EAL.delete_asset('/Game/Input/Actions/IA_DebugNewGame'))
done(h)
for e in errs: log('ERR '+e)
