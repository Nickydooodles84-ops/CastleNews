# PIE probe (gets the task from the King, which saves at the throne checkpoint: back up and restore CastleSlot.sav): the task scroll. Tab mapping in IMC_Default, the game mode's HasScroll / current task, then IA_Scroll pressed through the
# test input path and ToggleScroll called directly: is the widget made, in the viewport, visible, and what does it show.
import pt, importlib; importlib.reload(pt)
G = '/Game/CastleNews'
def scenario(T):
    yield 1.5; g = lambda o, p: o.get_editor_property(p)
    imc = unreal.load_asset('/Game/Input/IMC_Default')
    maps = [(m.action.get_name() if m.action else None, m.key.import_text if False else str(m.key.get_editor_property('key_name'))) for m in imc.get_editor_property('default_key_mappings').get_editor_property('mappings')]
    T.log('IA_Scroll keys: %s' % [k for a, k in maps if a == 'IA_Scroll'])
    h = T.hero(); ui = T.comp(h, G + '/Player/BPC_HeroUI'); gm = T.gm()
    T.log('HasScroll %s  task %s' % (gm.call_method('HasScroll'), gm.call_method('CurTask')))
    def state(tag):
        w = g(ui, 'ScrollW')
        T.log('%-18s ScrollOpen %s  widget %s  in viewport %s  visibility %s' % (tag, g(ui, 'ScrollOpen'), w.get_name() if w else None,
              w.is_in_viewport() if w else None, str(w.get_visibility()).split('.')[-1] if w else None))
        if w:
            for n in ('ScrollTitle', 'ScrollBody'):
                try: T.log('   %s: %s' % (n, str(g(w, n).get_text())[:80]))
                except Exception as e: T.log('   %s ? %s' % (n, e))
    state('start')
    T.hold('IA_Scroll'); yield .15; T.release('IA_Scroll'); yield .4; state('after Tab')
    if g(ui, 'ScrollOpen'): T.hold('IA_Scroll'); yield .15; T.release('IA_Scroll'); yield .4; state('after 2nd Tab')
    ks = T.all(G + '/NPC/BP_King'); T.log('kings: %s' % [(k.get_actor_label(), tuple(round(v) for v in k.get_actor_location().to_tuple()), k.is_hidden_ed() if hasattr(k, 'is_hidden_ed') else '', k.get_actor_enable_collision()) for k in ks])
    n = 0
    while g(gm, 'TaskStage') == 0 and n < 10: gm.call_method('TalkToKing'); n += 1; yield .3
    T.log('after TalkToKing x%d: stage %s HasScroll %s' % (n, g(gm, 'TaskStage'), gm.call_method('HasScroll')))
    for i in range(12):   # click through the King's lines
        if not g(ui, 'Speaking'): break
        gm.call_method('TalkToKing'); yield .3
    T.hold('IA_Scroll'); yield .15; T.release('IA_Scroll'); yield .5; state('Tab after task')
    T.shot('scroll_open'); yield 1.0
    if g(ui, 'ScrollOpen'): ui.call_method('ToggleScroll'); yield .3; state('closed again')
pt.start(scenario)
