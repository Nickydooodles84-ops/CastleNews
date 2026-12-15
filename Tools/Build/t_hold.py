# Keeps PIE in one UI state for outside screenshots. ARGS: hud | menu | controls, seconds.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    T.real=True; m=None; W=unreal.load_asset(G+'/UI/WBP_Menu').generated_class(); yield 1
    if T.hero():
        for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
        if ARGS[0]=='hud': pt.setp(T.comp(T.hero(),G+'/Player/Torch/BPC_TorchController'),'Fuel',.21); T.tp(140,-760,-70); T.hold('IA_TorchRaise'); yield 4
        else: T.hold('IA_Pause'); yield .1; T.release('IA_Pause'); yield .6
    if ARGS[0]!='hud':
        m=[q for q in unreal.WidgetLibrary.get_all_widgets_of_class(T.world(),W,False) if q.is_in_viewport()][0]
        if ARGS[0]=='controls': m.get_editor_property('Row_Controls').call_method('Press'); yield .5
        T.log('%s page=%d'%(T.world().get_name(),m.get_editor_property('Page')))
    T.log('READY'); yield float(ARGS[1])
pt.start(scenario)
