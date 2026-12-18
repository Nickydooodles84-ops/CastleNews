# PIE: the real way to get the scroll - walk up to the King, look at him, press E (IA_Interact), read through his lines with E, then Tab.
# Logs interaction focus, prompt, task stage and scroll state. Saves at the throne checkpoint: back up and restore CastleSlot.sav.
import pt, importlib, math; importlib.reload(pt)
G = '/Game/CastleNews'
def scenario(T):
    yield 1.5; g = lambda o, p: o.get_editor_property(p); gm = T.gm(); h = T.hero()
    ui = T.comp(h, G + '/Player/BPC_HeroUI'); ic = T.comp(h, G + '/Player/BPC_Interaction')
    k = T.all(G + '/NPC/BP_King')[0]; kl = k.get_actor_location()
    T.log('start: stage %s HasScroll %s' % (g(gm, 'TaskStage'), gm.call_method('HasScroll')))
    T.tp(kl.x, kl.y + 190, -90, 900); yield .8
    T.pc().set_control_rotation(unreal.Rotator(roll=0, pitch=-10, yaw=-90)); yield .6
    foc = g(ic, 'Focus') if g(ic, 'HasFocus') else None
    T.log('hero %s  focus %s' % (tuple(round(v) for v in h.get_actor_location().to_tuple()), foc.get_actor_label() if foc else None))
    for i in range(14):
        T.hold('IA_Interact'); yield .12; T.release('IA_Interact'); yield .5
        T.log('E #%d: stage %s speaking %s line "%s"' % (i + 1, g(gm, 'TaskStage'), g(ui, 'Speaking'), str(g(ui, 'LastLine'))[:60]))
        if g(gm, 'TaskStage') == 1 and not g(ui, 'Speaking'): break
    T.hold('IA_Scroll'); yield .12; T.release('IA_Scroll'); yield .5
    T.log('Tab: HasScroll %s ScrollOpen %s' % (gm.call_method('HasScroll'), g(ui, 'ScrollOpen')))
    if g(ui, 'ScrollOpen'): T.hold('IA_Scroll'); yield .12; T.release('IA_Scroll'); yield .3
pt.start(scenario)
