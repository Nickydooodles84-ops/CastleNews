# Query: inputs needed for NS_GroundFog on the scratch NS_Probe (Minimal template): enum options and all EmitterState / InitializeParticle inputs.
import importlib, json; import nslib as N; importlib.reload(N)
P = '/Game/CastleNews/Scratch/NS_Probe'
R = lambda sc, mo, inp=None: dict(system=N.ref(P), emitterName='E', scriptName=sc, moduleName=mo, rendererIndex=-1, inputNameStack=[inp] if inp else [])
for sc, mo in (('EmitterUpdateScript', 'EmitterState'), ('ParticleSpawnScript', 'InitializeParticle')):
    t = N.unwrap(N.X('GetModuleTopology', moduleRef=R(sc, mo)))
    log('%s: %s' % (mo, ', '.join('%s%s' % (i['name'], '' if i.get('bIsVisible') else '(h)') for i in t.get('inputs', []))))
for sc, mo, inp in (('ParticleSpawnScript', 'InitializeParticle', 'Sprite Size Mode'), ('ParticleSpawnScript', 'InitializeParticle', 'Lifetime Mode'), ('EmitterUpdateScript', 'EmitterState', 'Loop Behavior'), ('EmitterUpdateScript', 'EmitterState', 'Life Cycle Mode'), ('EmitterUpdateScript', 'EmitterState', 'Inactive Response')):
    try: s = N.unwrap(N.X('GetStackInputSchema', inputReference=R(sc, mo, inp))); log('%s: %s' % (inp, json.dumps(s)[:900]))
    except Exception as e: log('%s ERR %s' % (inp, str(e)[:200]))
s = N.unwrap(N.X('GetRendererSchema', rendererClass={'refPath': '/Script/Niagara.NiagaraSpriteRendererProperties'}))
log('renderer schema keys: %s' % [k for k in json.dumps(s).split('"') if k[:1].isupper()][:80])
