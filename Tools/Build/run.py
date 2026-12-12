import sys, importlib, traceback, unreal
D = 'D:/UnrealProjects/CastleNews/CastleNews/Tools/Build'
if D not in sys.path: sys.path.insert(0, D)
print('CN| START')
try:
    import cnlib; importlib.reload(cnlib)
    n = sys.argv[1]
    exec(compile(open('%s/%s.py' % (D, n), encoding='utf8').read(), n, 'exec'), {'__name__': n, 'ARGS': sys.argv[2:], **{k: v for k, v in cnlib.__dict__.items() if not k.startswith('__')}})
except Exception:
    for l in traceback.format_exc().split('\n')[-14:]: print('CN| ' + l)
print('CN| END')
