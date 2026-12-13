# Phase 8 in PIE, started from L_MainMenu or L_Greybox_Slice: prints menu state every second for 100 s, so key presses sent from outside show up.
import pt, importlib; importlib.reload(pt)
def focus(T):
    # the console box has focus after launching a test; give it back to the game
    if T.hero(): unreal.WidgetLibrary.set_input_mode_game_only(T.pc(),True)
    unreal.WidgetLibrary.set_focus_to_game_viewport()
    for m in unreal.WidgetLibrary.get_all_widgets_of_class(T.world(),unreal.load_asset(G+'/UI/WBP_Menu').generated_class(),False): m.call_method('FocusPage')
def scenario(T):
    T.real=True; g=lambda o,p:o.get_editor_property(p); last=None; yield 0; focus(T); W=unreal.load_asset(G+'/UI/WBP_Menu').generated_class()
    for i in range(int(ARGS[0]) if ARGS else 400):
        w=T.world()
        if w:
            ms=[m for m in unreal.WidgetLibrary.get_all_widgets_of_class(w,W,False) if m.is_in_viewport()]; m=ms[0] if ms else None; gi=unreal.GameplayStatics.get_game_instance(w)
            s='%s paused=%s'%(w.get_name(),unreal.GameplayStatics.is_game_paused(w))
            if m:
                foc=[n for n in ('Primary','Restart','New','Settings','Quit','Quality','Window','Res','Bright','Master','Amb','Fx','Voice','Subs','Back','No','Yes') if m.get_editor_property('Row_'+n).get_editor_property('Btn').has_keyboard_focus()]
                s+=' menu%d page=%d game=%s focus=%s'%(len(ms),g(m,'Page'),g(m,'InGame'),foc)
            h=T.hero()
            if h: gm=T.gm(); s+=' loaded=%s stage=%s task=%s subs=%s'%(g(gm,'Loaded'),g(gm,'TaskStage'),g(gm,'TaskIndex'),g(T.comp(h,G+'/Player/BPC_HeroUI'),'SubtitlesOn'))
            s+=' vol=%s/%s/%s/%s bright=%s'%tuple(g(gi,k) for k in ('VolMaster','VolAmb','VolFx','VolVoice','Bright'))
            if s!=last: T.log(s); last=s
        yield .25
pt.start(scenario)
