# Query: schema of stack inputs on NS_Rain. ARGS: emitter/script/module/input ... (enum options, types).
import importlib, json; import nslib as N; importlib.reload(N)
NS = G + '/Env/FX/NS_Rain'
for a in ARGS:
    em, sc, mo, inp = a.replace('_', ' ').split('/')
    try:
        s = N.unwrap(N.X('GetStackInputSchema', inputReference=dict(system=N.ref(NS), emitterName=em, scriptName=sc.replace(' ', ''), moduleName=mo.replace(' ', ''), rendererIndex=-1, inputNameStack=[inp])))
        log('%s: %s' % (inp, json.dumps(s)[:1500]))
    except Exception as e: log('%s ERR %s' % (inp, str(e)[:300]))
