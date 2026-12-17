# Rain FX activation check in PIE: the placed FX_Rain, a forced activate, and a freshly spawned NS_Rain.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 1
    fx = [a for a in unreal.GameplayStatics.get_all_actors_of_class(T.world(), unreal.NiagaraActor) if a.niagara_component.get_asset() and a.niagara_component.get_asset().get_name() == 'NS_Rain']
    c = fx[0].niagara_component; T.log('placed active %s' % c.is_active())
    c.activate(True); yield .5; T.log('after activate: active %s' % c.is_active())
    s = unreal.NiagaraFunctionLibrary.spawn_system_at_location(T.world(), load(G + '/Env/FX/NS_Rain'), unreal.Vector(0, 0, 0)); yield .5
    T.log('spawned %s active %s' % (s, s and s.is_active()))
    d = unreal.NiagaraFunctionLibrary.spawn_system_at_location(T.world(), load(G + '/Placeholder/NS_PH_Dust'), unreal.Vector(0, 0, 100)); yield .5
    T.log('dust spawned active %s' % (d and d.is_active()))
pt.start(scenario)
