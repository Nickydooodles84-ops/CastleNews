import sys, importlib, traceback, unreal, gc
D = 'D:/UnrealProjects/CastleNews/CastleNews/Tools/Build'
if D not in sys.path: sys.path.insert(0, D)
print('CN| START')
ns = {}; n = sys.argv[1]
try:
    import cnlib; importlib.reload(cnlib)
    ns.update({'__name__': n, 'ARGS': sys.argv[2:], **{k: v for k, v in cnlib.__dict__.items() if not k.startswith('__')}})
    exec(compile(open('%s/%s.py' % (D, n), encoding='utf8').read(), n, 'exec'), ns)
except Exception:
    for l in traceback.format_exc().split('\n')[-14:]: print('CN| ' + l)
# Scripts leave reference cycles that hold wrappers to Blueprint objects which were then recompiled. If they survive until
# Unreal's next garbage collection the editor crashes inside python311.dll, so drop them now. Tests (t_*) are still running here.
if not n.startswith('t_'): ns.clear()
ns = None; sys.last_value = sys.last_traceback = None; gc.collect()
print('CN| END')
