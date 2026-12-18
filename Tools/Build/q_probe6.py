log('BGE: ' + ' '.join(m for m in dir(unreal.BlueprintGraphEditor) if not m.startswith('_')))
log('AnimBPlib: ' + ' '.join(n for n in dir(unreal) if 'Anim' in n and ('Library' in n or 'Editor' in n))[:1500])
