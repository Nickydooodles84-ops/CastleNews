# Query: Python API names on unreal classes that match words. ARGS: class names..., then '--' then words.
i=ARGS.index('--'); cs=ARGS[:i]; ws=[w.lower() for w in ARGS[i+1:]]
for cn in cs:
    k=getattr(unreal,cn,None)
    log('%s: %s'%(cn,[m for m in dir(k) if not m.startswith('_') and (not ws or any(w in m.lower() for w in ws))] if k else 'missing'))
