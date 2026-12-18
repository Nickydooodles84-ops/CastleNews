# PIE: opens the task scroll (task given if needed) and leaves it open for 20 s for a screen capture. The task saves at the throne
# checkpoint: back up and restore CastleSlot.sav.
import pt, importlib; importlib.reload(pt)
G = '/Game/CastleNews'
def scenario(T):
    yield 1.0; g = lambda o, p: o.get_editor_property(p); gm = T.gm(); ui = T.comp(T.hero(), G + '/Player/BPC_HeroUI')
    while g(gm, 'TaskStage') == 0: gm.call_method('TalkToKing'); yield .3
    for i in range(12):
        if not g(ui, 'Speaking'): break
        gm.call_method('TalkToKing'); yield .3
    if not g(ui, 'ScrollOpen'): ui.call_method('ToggleScroll')
    T.log('OPEN %s' % g(ui, 'ScrollOpen')); yield 20
    if g(ui, 'ScrollOpen'): ui.call_method('ToggleScroll')
pt.start(scenario)
