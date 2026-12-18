# PIE check: every Throw_Yard_* item's mesh height and physics state at the start and after 20 s of nobody touching them. ARGS: none.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield .5
    ths = {t.get_actor_label(): t for t in T.all(G + '/Interact/BP_Throwable') if t.get_actor_label().startswith('Throw_Yard_')}
    M = lambda t: [c for c in t.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'Mesh'][0]
    T.log('start: ' + ' '.join('%s:%d%s' % (n[11:], M(t).get_world_location().z, '*' if M(t).is_simulating_physics() else '') for n, t in sorted(ths.items())))
    yield 20
    alive = {t.get_actor_label() for t in T.all(G + '/Interact/BP_Throwable')}
    T.log('after 20 s: ' + ' '.join('%s:%s' % (n[11:], ('%d%s' % (M(t).get_world_location().z, '*' if M(t).is_simulating_physics() else '')) if n in alive else 'GONE') for n, t in sorted(ths.items())))
pt.start(scenario)
