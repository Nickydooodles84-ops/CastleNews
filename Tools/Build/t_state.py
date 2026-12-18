# PIE read-only: run state after load - task index/stage, HasScroll, health, torch fuel/state.
import pt, importlib; importlib.reload(pt)
G = '/Game/CastleNews'
def scenario(T):
    yield .5; g = lambda o, p: o.get_editor_property(p); gm = T.gm(); h = T.hero()
    hp = T.comp(h, G + '/Player/BPC_HeroHealth'); tc = T.comp(h, G + '/Player/Torch/BPC_TorchController')
    T.log('TaskIndex %s TaskStage %s HasScroll %s | Health %s/%s | Fuel %.2f state %s' % (g(gm, 'TaskIndex'), g(gm, 'TaskStage'), gm.call_method('HasScroll'), g(hp, 'Health'), g(hp, 'MaxHealth'), g(tc, 'Fuel'), g(tc, 'TorchState')))
pt.start(scenario)
