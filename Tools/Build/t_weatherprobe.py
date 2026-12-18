# PIE read-only probe (t_ prefix keeps globals alive while it runs): torch fuel and UDW weather exposure at the hero, courtyard vs indoors.
import pt, importlib; importlib.reload(pt)
G = '/Game/CastleNews'
def scenario(T):
    yield 1.0
    h = T.hero(); g = lambda o, p: o.get_editor_property(p)
    tc = T.comp(h, G + '/Player/Torch/BPC_TorchController'); w = g(tc, 'Weather')
    T.log('fuel %.3f burn %s state %s' % (g(tc, 'Fuel'), g(tc, 'BurnRate'), g(tc, 'TorchState')))
    for tag, x, y, z in (('courtyard', 0, 0, 100), ('throne', 0, -1300, 900)):
        T.tp(x, y, 90, z); yield 1.0
        for coll in (False, True):
            try:
                r = w.call_method('Test Actor for Weather Exposure', (h, coll, None, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, 1.0))
                T.log('%s colliding-only %s -> %s' % (tag, coll, r))
            except Exception as e: T.log('%s err %s' % (tag, str(e)[:300]))
def _try(o, k):
    try: o.get_editor_property(k); return True
    except Exception: return False
pt.start(scenario)
