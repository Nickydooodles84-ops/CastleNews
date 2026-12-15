# Torch life indicator and wall sconces. Run after g5_torch, g5_level and g5_controls. Safe to re-run; open L_Greybox_Slice first.
import cnui, importlib; importlib.reload(cnui)
SCONCE=(40.0,300.0)     # each sconce: lumens, reach in cm
FILLTO=0.5              # a sconce lights the torch up to this much life (half = 30 s at normal strength). 0 = only a light, 1 = same as a big fire
I=G+'/Interact/'; V=unreal.Vector; LC=unreal.LinearColor; M2=unreal.Margin; errs=[]; V_=lambda n: '(Variables|WBP_Prompts|Get%s)'%n
R=lambda p=0,y=0,r=0: unreal.Rotator(roll=r,pitch=p,yaw=y); SC=lambda r,g,b,a=1: unreal.SlateColor(LC(r,g,b,a))
def font(size,face='Regular'): f=unreal.SlateFontInfo(); f.set_editor_property('font_object',unreal.load_asset('/Engine/EngineFonts/Roboto')); f.set_editor_property('typeface_font_name',face); f.set_editor_property('size',size); return f
def canvas(x,anc,off,al=(0,0)):
    a=unreal.Anchors(); a.set_editor_property('minimum',unreal.Vector2D(*anc[:2])); a.set_editor_property('maximum',unreal.Vector2D(*anc[2:])); s=x.get_editor_property('slot'); s.set_anchors(a); s.set_offsets(M2(*off)); s.set_alignment(unreal.Vector2D(*al))
def flat(r,g,b,a=1): q=unreal.SlateBrush(); q.set_editor_property('draw_as',unreal.SlateBrushDrawType.IMAGE); q.set_editor_property('tint_color',SC(r,g,b,a)); return q
# ---- indicator, bottom left: the bar is life left, the words are how fast it burns
w=load(G+'/UI/WBP_Prompts'); SH=dict(shadow_offset=unreal.Vector2D(2,2),shadow_color_and_opacity=LC(0,0,0,.9)); BL=(0,1,0,1)
x=cnui.add(w,'Border','LifeFrame','Root',brush_color=LC(.09,.045,.02,.95),padding=M2(4,4,4,4)); canvas(x,BL,(48,-48,30,188),(0,1))
st=unreal.ProgressBarStyle(); st.set_editor_property('background_image',flat(.012,.009,.007)); st.set_editor_property('fill_image',flat(1,1,1))
cnui.add(w,'ProgressBar','LifeBar','LifeFrame',var=True,widget_style=st,percent=1.0,bar_fill_type=unreal.ProgressBarFillType.BOTTOM_TO_TOP,fill_color_and_opacity=LC(.95,.42,.06))
x=cnui.add(w,'TextBlock','LifeName','Root',text='Torch',font=font(22,'Bold'),color_and_opacity=SC(.86,.78,.62),**SH); canvas(x,BL,(92,-78,260,32),(0,1))
x=cnui.add(w,'TextBlock','LifeWord','Root',var=True,text='burning steady',font=font(19),color_and_opacity=SC(.95,.62,.25),**SH); canvas(x,BL,(92,-50,260,28),(0,1))
BEL.compile_blueprint(w); BT_inv(w)
errs+=funcs(w,'''
=== ShowLife | Life:float Word:string Low:bool
  (Class|ProgressBar|SetPercent :self BAR_ :Percent Life)
  (Widget|SetText(Text) :self WORD_ :InText (Utilities|Text|ToText(String) :InString Word))
  (if Low
    (Class|ProgressBar|SetFillColorAndOpacity :self BAR_ :FillColorAndOpacity "(R=0.70,G=0.03,B=0.01,A=1.0)")
    (else (Class|ProgressBar|SetFillColorAndOpacity :self BAR_ :FillColorAndOpacity "(R=0.95,G=0.42,B=0.06,A=1.0)")))
'''.replace('BAR_',V_('LifeBar')).replace('WORD_',V_('LifeWord'))); done(w)
t=load(G+'/Player/Torch/BPC_TorchController'); EQ=lambda n: '(Utilities|Enum|Equal(Enum) :A $TorchState :B (Utilities|Enum|LiteralenumE_TorchState :Enum "NewEnumerator%d"))'%n
errs+=funcs(t,'''
=== BurnWord | | Word:string
  (if (<= $Fuel 0.0)
    (return "burnt out")
    (else
      (if %s
        (return "put out")
        (else
          (if %s
            (return "burning fast")
            (else
              (if %s
                (return "burning slow")
                (else (return "burning steady")))))))))
'''%(EQ(3),EQ(1),EQ(2))); done(t)
u=load(G+'/Player/BPC_HeroUI'); BT_inv(u); TC='(Class|BPThirdPersonCharacter|GetTorchController :self ch)'
errs+=funcs(u,'''
=== LifeTick
  (bind ch (Utilities|Casting|CastToBP_ThirdPersonCharacter :Object (Components|GetOwner))
    (:then
      (bind word (Class|BPCTorchController|BurnWord :self TC_))
      (Class|WBPPrompts|ShowLife :self $PromptW :Life (Class|BPCTorchController|GetFuel :self TC_) :Word word :Low (< (Class|BPCTorchController|GetFuel :self TC_) (Class|BPCTorchController|GetLowFuelThreshold :self TC_)))))
=== EventGraph
(event EventBeginPlay
  (call MakeSub)
  (call MakeScroll)
  (call MakePrompts)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "UseTick" :Time 0.12 :bLooping true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "LifeTick" :Time 0.1 :bLooping true)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "EndHint" :Time $HintSeconds))
'''.replace('TC_',TC)); done(u)
# ---- sconce: the hero's own torch mesh on an iron plate, leaning off the wall. Local +X points away from the wall
s=bp(I+'BP_Sconce',I+'BP_InteractBase'); vars(s,'FillTo float %s\nLitText string "A small flame. A bigger fire will fill the torch."'%FILLTO); cube=load(G+'/Placeholder/SM_PH_Cube'); iron=load(G+'/Placeholder/MI_PH_Iron')
for n,m,loc,rot,sc,mat in (('Stick',load(G+'/Player/Torch/SM_Torch'),V(16,0,0),R(-20),V(1,1,1),None),('Plate',cube,V(2,0,4),R(),V(.04,.14,.34),iron),('Ring',cube,V(11,0,2),R(),V(.2,.12,.04),iron)):
    c=comp(s,unreal.StaticMeshComponent,n,'Root'); setprops(c,static_mesh=m,relative_location=loc,relative_rotation=rot,relative_scale3d=sc,can_ever_affect_navigation=False,cast_shadow=False); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    if mat: c.set_material(0,mat)
c=comp(s,unreal.NiagaraComponent,'Flame','Root'); setprops(c,asset=load(G+'/Player/Torch/NS_TorchFlame'),relative_location=V(32,0,43),relative_scale3d=V(.6,.6,.6))
c=comp(s,unreal.PointLightComponent,'SconceLight','Root'); setprops(c,relative_location=V(44,0,62),intensity_units=unreal.LightUnits.LUMENS,intensity=SCONCE[0],attenuation_radius=SCONCE[1],light_color=unreal.Color(r=255,g=140,b=61,a=255),cast_shadows=True,source_radius=3.0)
for q in ('Interact','CanInteract'):
    if q not in [str(g.get_name()) for g in BT.list_graphs(s)]: BEL.add_function_override(s,q)
BT_inv(s); BEL.compile_blueprint(s); BT_inv(s); TW='(Class|BPThirdPersonCharacter|GetTorchController :self Who)'; FU='(Class|BPCTorchController|GetFuel :self %s)'%TW
for q,code in (('CanInteract','(fn CanInteract (Who)\n  (return (and $Enabled (< %s (- $FillTo 0.03)))))'%FU),('Interact','''(fn Interact (Who)
  (Class|BPCTorchController|RelightAtFire :self %s :Amount (- $FillTo %s))
  (Class|BPCTorchController|Tell :self %s :T $LitText)
  (Audio|PlaySoundatLocation :Sound "/Game/CastleNews/Audio/SFX_PH_Torch_Light.SFX_PH_Torch_Light" :Location (Transformation|GetActorLocation) :AttenuationSettings "/Game/CastleNews/Audio/ATT_PH_Prop.ATT_PH_Prop")
  (return true))'''%(TW,FU,TW))):
    try: write(s,q,code)
    except Exception as e: errs.append(str(e))
defaults(s); d=unreal.get_default_object(s.generated_class()); d.set_editor_property('Prompt','Light torch (small flame)'); d.set_editor_property('FillTo',FILLTO); done(s)
for e in errs: log('ERR '+e)
# ---- level
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name()=='L_Greybox_Slice'
have={a.get_actor_label():a for a in EA.get_all_level_actors()}
sub=lambda a,n:[c for c in a.get_components_by_class(unreal.SceneComponent) if c.get_name()==n][0]
# beside each door, handle side clear: label, wall point, yaw of the wall's normal
for n,loc,yaw in (('Yard_Throne',(190,-975,165),90),('Yard_Kitchen',(-975,190,165),0),('Yard_Chapel',(975,190,165),180),('Yard_Cellar',(-260,975,165),-90),('Kitchen',(-1025,-190,165),180),('Chapel',(1025,-190,165),0),('Cellar',(230,1025,-135),90)):
    a=have.get('Sconce_'+n)
    if not a: a=EA.spawn_actor_from_class(s.generated_class(),V(*loc),R(0,yaw)); a.set_actor_label('Sconce_'+n); a.set_folder_path('Gameplay/Sconce')
    a.set_actor_location_and_rotation(V(*loc),R(0,yaw),False,True); sub(a,'Glint').set_relative_location(V(34,0,78),False,True)
log('saved %s'%unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
