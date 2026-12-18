# PIE helper: put the hero near an apple for a screenshot. ARGS: x y yaw z (default: in the dungeon, looking at Apple_Dungeon_Corner).
import pt, importlib; importlib.reload(pt)
x, y, yaw, z = [float(v) for v in (ARGS + ['-330', '-1640', '200', '-700'][len(ARGS):])]
def scenario(T):
    yield 1.0
    for zb in T.all(G + '/AI/BP_Zombie_Shambler'): zb.call_method('SetDormant', (True,))
    T.tp(x, y, yaw, z); yield 1.5; T.log('hero at %s' % T.hero().get_actor_location())
pt.start(scenario)
