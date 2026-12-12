import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 1.5
    zs={z.get_actor_label():z for z in T.all(G+'/AI/BP_Zombie_Shambler')}; z=zs['Shambler_Courtyard']; ct=z.get_controller(); br=ct.get_component_by_class(unreal.StateTreeAIComponent)
    def dump(n):
        T.log('%s desired=%s cur=%s z.state=%s alert=%.2f entered=%.2f run=%s tick=%s'%(n,ct.get_editor_property('DesiredState'),ct.get_editor_property('CurState'),z.get_editor_property('AIState'),ct.get_editor_property('Alert'),ct.get_editor_property('EnteredAt'),br.get_state_tree_run_status(),br.is_component_tick_enabled()))
        pass
    dump("start"); pt.setp(ct,"Alert",1.0); pt.setp(ct,'DesiredState',2); yield .4; dump('want 2'); yield 1; dump('later')
pt.start(scenario)
