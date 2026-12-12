import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 1.5
    h=T.hero(); ZC=G+'/AI/BP_Zombie_Shambler'; nav=unreal.NavigationSystemV1
    zs={z.get_actor_label():z for z in T.all(ZC)}; T.log(sorted(zs))
    for n,z in sorted(zs.items()):
        ct=z.get_controller(); T.log('%s ctrl=%s Z=%s hero=%s state=%s brain=%s loc=%s'%(n,ct.get_class().get_name() if ct else None,bool(ct and ct.get_editor_property('Z')),bool(ct and ct.get_editor_property('Hero')),z.get_editor_property('AIState'),ct.get_component_by_class(unreal.StateTreeAIComponent).get_state_tree_run_status() if ct else None,z.get_actor_location().to_tuple()))
    T.tp(0,-1500,0); z=zs['Shambler_Courtyard']; ct=z.get_controller(); a=z.get_actor_location()
    for i in range(6):
        yield 2; b=z.get_actor_location(); T.log('patrol pos=(%.0f,%.0f) spd=%.0f idx=%s desired=%s'%(b.x,b.y,z.get_velocity().length(),ct.get_editor_property('PatrolIndex'),ct.get_editor_property('DesiredState')))
pt.start(scenario)
