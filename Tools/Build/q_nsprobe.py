# Query: build a scratch Niagara system from a template emitter (ARGS[0], default Minimal) and log its stacks and renderers.
import sys, importlib, json; import nslib as N; importlib.reload(N)
P = '/Game/CastleNews/Scratch/NS_Probe'; tmpl = ARGS[0] if ARGS else 'Minimal'
if EAL.does_asset_exist(P): EAL.delete_asset(P)
N.X('CreateNiagaraSystem', assetName='NS_Probe', assetPath=P.rsplit('/', 1)[0], templateSystem=N.ref('/Niagara/DefaultAssets/DefaultSystem'))
t = N.X('AddEmitter', system=N.ref(P), templateEmitter=N.ref('/Niagara/DefaultAssets/Templates/Emitters/' + tmpl), emitterName='E')
for l in N.outline(t): log(l)
log("renderers %s" % N.unwrap(t).get("rendererClasses"))
