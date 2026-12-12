import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield .5; h=T.hero(); ui=T.comp(h,G+'/Player/BPC_HeroUI'); gm=T.gm(); g=ui.get_editor_property
    while gm.get_editor_property('TaskStage')==0: gm.call_method('TalkToKing'); yield .3
    ui.call_method('NextLine'); T.log('line: '+g('LastLine')); pt.setp(ui,'LinePause',60.0); yield from T.uishot(g('Sub'),'ui_subtitle'); ui.call_method('ToggleScroll'); yield .3; T.log('open %s'%g('ScrollOpen')); yield from T.uishot(g('ScrollW'),'ui_scroll')
pt.start(scenario)
