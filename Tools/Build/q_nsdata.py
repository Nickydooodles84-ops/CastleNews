# Query: emitter and sprite-renderer property names of the scratch system made by q_nsprobe (for SetEmitterData / SetRendererData).
import importlib, json, re; import nslib as N; importlib.reload(N)
P = '/Game/CastleNews/Scratch/NS_Probe'; R = dict(system=N.ref(P), emitterName='E', scriptName='', moduleName='', rendererIndex=-1, inputNameStack=[])
e = N.unwrap(N.X('GetEmitterData', emitterRef=R)); pv = e.get('propertyValues', e); log('emitter %s' % str(pv)[:3000])
r = N.unwrap(N.X('GetRendererData', rendererRef=dict(R, rendererIndex=0))); log('renderer %s' % str(r)[:4000])
