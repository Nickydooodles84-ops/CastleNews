# Phase 6a: task data class + assets, widgets, king body/anim shells, inputs. Bodies in p6_body.py.
import cnui, importlib; importlib.reload(cnui)
V=unreal.Vector; LC=unreal.LinearColor; M='/Game/Characters/Mannequins/'; HERO='/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'
td=bp(G+'/Tasks/BP_TaskData',unreal.PrimaryDataAsset)
vars(td,'''
TaskName text
KingCall string ""
KingOffer string ""
KingWaiting string ""
KingNotice string ""
KingDone string ""
ScrollText text
Hint text
RequiredItem string ""
TargetLocation Vector
Reward text
UnlockDoors string ""
BurnRateMult float 1.0
ThreatAfter int 0
'''); defaults(td); done(td)
T=[dict(n='DA_Task_1_Goose',TaskName="Fetch the King's Favourite Goose",KingCall="You. With the torch. Come here.",
 KingOffer="Ah. You will do.|My goose is gone. Gerald. He went to the kitchens, where the cooks are... unwell.|Bring him back. Quietly. He upsets easily.|It is all on your scroll.",
 KingWaiting="You do not appear to be holding a goose.|The kitchens. Out of my door and to the right. Do try not to die, it is untidy.",
 KingNotice="Is that... Gerald?",KingDone="Gerald! He smells of onions. Splendid.|Take this key, it opens the chapel. And here is better pitch for that torch.|Now go away. Then come back.",
 ScrollText="By order of the King,\n\nGerald the goose is missing from his cushion.\n\nHe was last seen walking into the kitchens, against advice.\n\nReturn him to the throne. Alive, if he is difficult. Quietly, in any case.",
 Hint="The kitchens are through the right-hand door of the courtyard. The cooks no longer see well in the dark, but they do hear.",RequiredItem='Goose',TargetLocation=V(-1600,-190,90),Reward="Reward: the chapel key, and slower-burning pitch.",UnlockDoors='Chapel|',BurnRateMult=.8,ThreatAfter=1),
 dict(n='DA_Task_2_Candle',TaskName="Bring the Chapel Candle",KingCall="Back already? Good. Approach.",
 KingOffer="[PLACEHOLDER] It is dark in here and I blame the chapel.|There is a fine candle on the altar. I want it.|They are awake over there, so mind your feet.",
 KingWaiting="[PLACEHOLDER] That is not a candle. The chapel is the left-hand door.",KingNotice="[PLACEHOLDER] I see a light.",KingDone="[PLACEHOLDER] Much better. Here is the cellar key. Nobody ever wants the cellar key.",
 ScrollText="[PLACEHOLDER]\n\nOne candle, large, from the chapel altar.\n\nDo not light it on the way.",Hint="[PLACEHOLDER] The chapel is through the left-hand door of the courtyard.",RequiredItem='Candle',TargetLocation=V(2050,0,112),Reward="[PLACEHOLDER] Reward: the cellar key.",UnlockDoors='Cellar|',BurnRateMult=.85,ThreatAfter=2),
 dict(n='DA_Task_3_LeftShoe',TaskName="Find the Left Shoe",KingCall="One more thing. There is always one more thing.",
 KingOffer="[PLACEHOLDER] I have had one cold foot since Tuesday.|My left shoe is in the cellar. Do not ask.",KingWaiting="[PLACEHOLDER] My foot is still cold.",KingNotice="[PLACEHOLDER] My foot tingles.",KingDone="[PLACEHOLDER] It is the wrong left shoe. But I admire the effort.",
 ScrollText="[PLACEHOLDER]\n\nOne shoe. Left. From the cellar.",Hint="[PLACEHOLDER] The cellar door is straight across the courtyard.",RequiredItem='Shoe',TargetLocation=V(0,2000,6),Reward="[PLACEHOLDER] Reward: the King's gratitude.",UnlockDoors='',BurnRateMult=1.0,ThreatAfter=2)]
for t in T:
    f=unreal.DataAssetFactory(); f.set_editor_property('data_asset_class',td.generated_class()); a=new_asset(G+'/Tasks/'+t['n'],td.generated_class(),f)
    for k,v in t.items():
        if k!='n': a.set_editor_property(k,v)
    log('%s %s'%(a.get_name(),EAL.save_loaded_asset(a,False)))
# ---- widgets
def anchors(a,b,c,d): x=unreal.Anchors(); x.set_editor_property('minimum',unreal.Vector2D(a,b)); x.set_editor_property('maximum',unreal.Vector2D(c,d)); return x
def canvas(x,anc,off,al=(0,0),auto=False): s=x.get_editor_property('slot'); s.set_anchors(anchors(*anc)); s.set_offsets(unreal.Margin(*off)); s.set_alignment(unreal.Vector2D(*al)); s.set_auto_size(auto)
def font(size,face='Regular',skew=0.0): f=unreal.SlateFontInfo(); f.set_editor_property('font_object',unreal.load_asset('/Engine/EngineFonts/Roboto')); f.set_editor_property('typeface_font_name',face); f.set_editor_property('size',size); f.set_editor_property('skew_amount',skew); return f
SC=lambda r,g,b,a=1: unreal.SlateColor(LC(r,g,b,a))
w=cnui.wbp(G+'/UI/WBP_Subtitle'); cnui.add(w,'CanvasPanel','Root')
if cnui.get(w,'Line'): unreal.get_default_object(unreal.load_object(None,'/Script/UMGToolSet.UMGToolSet')).call_method('RemoveWidget',(w,cnui.get(w,'Line')))
t=cnui.add(w,'TextBlock','SubLine','Root',var=True,text='',font=font(26),color_and_opacity=SC(.95,.9,.78),auto_wrap_text=True,justification=unreal.TextJustify.CENTER,shadow_offset=unreal.Vector2D(2,2),shadow_color_and_opacity=LC(0,0,0,.9)); canvas(t,(.2,.84,.8,.84),(0,0,0,120))
BT.compile_blueprint(w); EAL.save_loaded_asset(w,False)
s=cnui.wbp(G+'/UI/WBP_Scroll'); cnui.add(s,'CanvasPanel','Root')
d=cnui.add(s,'Border','Dim','Root',brush_color=LC(0,0,0,.8)); canvas(d,(0,0,1,1),(0,0,0,0))
r=cnui.add(s,'Border','RodTop','Root',brush_color=LC(.09,.045,.02,1)); canvas(r,(.5,.5,.5,.5),(0,-400,760,34),(.5,.5))
r=cnui.add(s,'Border','RodBottom','Root',brush_color=LC(.09,.045,.02,1)); canvas(r,(.5,.5,.5,.5),(0,400,760,34),(.5,.5))
p=cnui.add(s,'Border','Paper','Root',brush_color=LC(.5,.36,.19,1),padding=unreal.Margin(60,48,60,36)); canvas(p,(.5,.5,.5,.5),(0,0,680,770),(.5,.5))
cnui.add(s,'VerticalBox','Lines','Paper'); ink=SC(.05,.02,.01)
for n,f,pad in (('ScrollTitle',font(34,'Bold Italic',.12),26),('ScrollBody',font(23,'Italic',.18),24),('ScrollHint',font(18,'Italic',.18),20),('ScrollReward',font(18,'Italic',.18),0)):
    x=cnui.add(s,'TextBlock',n,'Lines',var=True,text=n,font=f,color_and_opacity=ink,auto_wrap_text=True); x.get_editor_property('slot').set_padding(unreal.Margin(0,0,0,pad))
BT.compile_blueprint(s); EAL.save_loaded_asset(s,False)
u=bp(G+'/Player/BPC_HeroUI','/Script/Engine.ActorComponent'); done(u)
# ---- king
ph_mat('MI_PH_King',(.75,.45,.08,1),.45,0,.35); ph_mat('MI_PH_Gold',(1.0,.62,.12,1),.3,.15,.9)
k=bp(G+'/NPC/BP_King',G+'/Interact/BP_InteractBase')
if 'Interact' not in [str(q.get_name()) for q in BT.list_graphs(k)]: BEL.add_function_override(k,'Interact')
done(k)
for n in ('IA_Scroll',): ia(n)
for b,gr,fs in ((s,'EventGraph',('GetScrollTitle','GetScrollBody')),(w,'EventGraph',('GetSubLine',)),(u,'EventGraph',('String|Parse','ToText(String)','Len','PlaySoundAtLocation','GetActorOfClass','GetLastIndex','String|Replace','IsValidIndex','IsInViewport','RandomInteger'))): BT_inv(b); find(b,gr,*fs)
pins(u,'EventGraph','UserInterface|CreateWidget','Utilities|String|ParseIntoArray','Widget|SetText(Text)','UserInterface|Viewport|AddtoViewport')
