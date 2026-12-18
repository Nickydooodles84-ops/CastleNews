import pt, importlib, math; importlib.reload(pt)
def scenario(T):
    T.real=True; yield 0; g=lambda o,p:o.get_editor_property(p)
    unreal.GameplayStatics.get_game_instance(T.world()).call_method('StartLevel',(False,)); yield 5
    h=T.hero(); pt.setp(T.comp(h,G+'/Player/BPC_HeroHealth'),'Invincible',True)
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    for n,x,y,yaw in (('kitchen',-600,0,180),('chapel',600,-120,-5),('throne',0,-600,-90),('cellar',0,600,90),('chapelroom',1600,-200,-90),('throneroom',-200,-1350,60)):
        T.tp(x,y,yaw); yield 1.5; T.shot('door_'+n); yield .7
    ds={g(d,'DoorId'):d for d in T.all(G+'/Interact/BP_Door')}; vis=lambda d:[c.is_visible() for c in d.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() in('BarLow','BarHigh','Padlock')]
    T.log('bars before %s'%{k:(g(d,'Locked'),vis(d)) for k,d in ds.items()})
    T.gm().call_method('UnlockDoor',('Chapel',)); T.log('chapel unlocked %s %s'%(g(ds['Chapel'],'Locked'),vis(ds['Chapel'])))
    T.tp(880,0,0); yield 1; T.shot('door_unlocked'); T.hold('IA_Interact'); yield .1; T.held.clear(); yield 1.5; T.log('chapel open=%s'%g(ds['Chapel'],'IsOpen')); yield .3
pt.start(scenario)
