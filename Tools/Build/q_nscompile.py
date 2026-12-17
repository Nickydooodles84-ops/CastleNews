# Query: Python-visible ways to compile a Niagara system.
log([x for x in dir(unreal.NiagaraSystem) if 'ompil' in x.lower() or 'request' in x.lower()])
log([x for x in dir(unreal) if 'Niagara' in x and ('Library' in x or 'Subsystem' in x)])
for c in [x for x in dir(unreal) if 'Niagara' in x and ('Library' in x or 'Subsystem' in x)]:
    m = [y for y in dir(getattr(unreal, c)) if 'ompil' in y.lower()]
    if m: log('%s %s' % (c, m))
