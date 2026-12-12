# Quit and continue: run in a fresh PIE after t_p5. Then F9 starts over.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    T.real=True; g=lambda o,p:o.get_editor_property(p); yield 0; yield 2
    def rep(tag): h=T.hero(); gm=T.gm(); ic=T.comp(h,G+'/Player/BPC_Interaction'); T.log('%s: loaded=%s hero=%s items=%s task=%d unlocked=%s'%(tag,g(gm,'Loaded'),h.get_actor_location().to_tuple(),g(ic,'CarriedItems'),g(gm,'TaskIndex'),[x.get_actor_label() for x in T.all(G+'/Interact/BP_Door') if not g(x,'Locked')]))
    rep('continued'); T.hold('IA_DebugNewGame'); yield .1; T.held.clear(); yield 5; rep('new game')
pt.start(scenario)
