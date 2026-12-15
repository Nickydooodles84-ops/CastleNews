# Controls UI in PIE: key hint, use prompts at each kind of object, pause > Controls > Back, with photos (Saved/Screenshots/UI).
import pt, importlib, math; importlib.reload(pt)
def scenario(T):
    T.real=True; yield 2; h=T.hero(); g=lambda o,p:o.get_editor_property(p); ui=T.comp(h,G+'/Player/BPC_HeroUI'); ic=T.comp(h,G+'/Player/BPC_Interaction'); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); pw=g(ui,'PromptW')
    tx=lambda n: str(g(pw,n).get_text())
    T.log('hint "%s" vis=%s hero at %s loaded=%s'%(tx('HintText'),g(pw,'HintText').get_visibility(),tuple(round(v) for v in h.get_actor_location().to_tuple()),g(T.gm(),'Loaded')))
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    pt.setp(tc,'Fuel',.5)
    for n,x,y,yaw,z in (('king',-235,-1800,-26,130),('door',0,-880,-90,100),('fire',0,-430,90,100),('cupboard',-780,-330,180,100),('pot',-820,-680,90,100),('nothing',-500,-100,0,100)):
        T.tp(x,y,yaw,z); yield 1.2; T.log('%-9s use="%s"'%(n,tx('UseText')))
        if n=='cupboard':
            T.hold('IA_Interact'); yield .15; T.release('IA_Interact'); yield .8; T.log('hiding    use="%s"'%tx('UseText')); T.hold('IA_Interact'); yield .15; T.release('IA_Interact'); yield .8
    yield 20; T.log('after 20 s hint vis=%s'%g(pw,'HintText').get_visibility())
    W=unreal.load_asset(G+'/UI/WBP_Menu').generated_class(); T.hold('IA_Pause'); yield .1; T.release('IA_Pause'); yield .8
    m=unreal.WidgetLibrary.get_all_widgets_of_class(T.world(),W,False)[0]; f0=g(tc,'Fuel'); foc=lambda n: g(g(m,'Row_'+n),'Btn').has_keyboard_focus()
    T.log('paused=%s page=%d'%(unreal.GameplayStatics.is_game_paused(T.world()),g(m,'Page'))); g(m,'Row_Controls').call_method('Press'); yield .5; T.log('controls page=%d back focused=%s'%(g(m,'Page'),foc('CBack')))
    yield 3; g(m,'Row_CBack').call_method('Press'); yield .4; T.log('back page=%d; life used while paused %.5f'%(g(m,'Page'),f0-g(tc,'Fuel')))
    yield 3; g(m,'Row_Primary').call_method('Press'); yield .5; T.log('resumed paused=%s'%unreal.GameplayStatics.is_game_paused(T.world()))
    T.hold('IA_Pause'); yield .1; T.release('IA_Pause'); yield .6; m=[q for q in unreal.WidgetLibrary.get_all_widgets_of_class(T.world(),W,False) if q.is_in_viewport()][0]; unreal.GameplayStatics.set_game_paused(T.world(),False)
    yield from T.uishot(m,'ctl_root'); m.call_method('ShowPage',(3,)); yield from T.uishot(m,'ctl_page')
    g(pw,'HintText').set_visibility(unreal.SlateVisibility.VISIBLE); pw.call_method('ShowUse',('E   Light torch',)); pw.call_method('ShowMsg',(g(tc,'LowText'),)); pt.setp(ui,'HintSeconds',99.0); yield from T.uishot(pw,'ctl_prompts')
pt.start(scenario)
