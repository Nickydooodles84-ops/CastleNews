# Compiles every Blueprint in /Game/CastleNews plus the hero; prints only problems.
bad=0; n=0
for p in list(EAL.list_assets(G,True))+['/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter']:
    a=unreal.load_asset(p.split('.')[0])
    if isinstance(a,unreal.Blueprint):
        n+=1
        try:
            BT.compile_blueprint(a)
            if bad_status(a): bad+=1; log('%s: compile error'%a.get_name())
        except Exception as e: bad+=1; log('%s: %s'%(a.get_name(),str(e)[:300]))
log('compiled %d, errors in %d'%(n,bad))
