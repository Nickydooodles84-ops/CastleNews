# PIE: unlit photos of the gallery arcade from the courtyard (the night is too dark to judge geometry). ARGS: prefix
import pt, importlib, math; importlib.reload(pt)
P_=ARGS[0] if ARGS else 'twu'
def scenario(T):
    yield 1.0; h=T.hero()
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    T.cmd('viewmode unlit'); yield .5
    for n,x,y,yaw,pitch in (('arcade_yard',0,200,-90,12),('arcade_west',-300,-350,-130,10),('arcade_east',300,-350,-50,10),('arcade_inside',-450,-800,0,5)):
        T.tp(x,y,yaw); yield .6; T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=pitch,yaw=yaw)); yield 1.2; T.shot('%s_%s'%(P_,n)); T.log('photo %s at %s'%(n,[round(v) for v in h.get_actor_location().to_tuple()])); yield .6
    T.cmd('viewmode lit')
pt.start(scenario)
