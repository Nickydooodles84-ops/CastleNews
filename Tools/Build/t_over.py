# Overhead camera check: press V once while it waits; photographs four rooms. Also logs fps.
import pt, importlib, time; importlib.reload(pt)
def scenario(T):
    T.real=True; yield 1.5
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    unreal.WidgetLibrary.set_focus_to_game_viewport(); T.log('READY'); yield 6
    T.log('view %s'%T.pc().get_view_target().get_name())
    for n,x,y,yaw,z in (('yard',0,300,90,100),('throne',-200,-1300,-90,100),('chapel',1750,0,0,130),('cellar',0,1500,90,-200),('stairs',0,800,90,-60)):
        T.tp(x,y,yaw,z); yield 2.5; T.shot('o_'+n); yield .6
    f=unreal.SystemLibrary.get_frame_count(); t=time.time(); yield 3; T.log('fps about %.0f'%((unreal.SystemLibrary.get_frame_count()-f)/(time.time()-t)))
pt.start(scenario)
