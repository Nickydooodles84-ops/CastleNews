# Photographs each room in PIE. ARGS: prefix [states, e.g. normal,snuffed]. Zombies are put to sleep so they do not interfere.
import pt, importlib; importlib.reload(pt)
PRE=ARGS[0] if ARGS else 'tour'; ST=(ARGS[1] if len(ARGS)>1 else 'normal').split(',')
SPOTS=(('courtyard',-700,-700,45),('throne',-300,-1150,-70),('kitchen',-1200,-300,150),('chapel',1200,-250,20),('cellar',-200,1250,70),('wall',-60,820,90))
def scenario(T):
    yield 2
    h=T.hero(); tc=T.comp(h,G+'/Player/Torch/BPC_TorchController'); pt.setp(h,'InSafeZone',True)
    for z in T.all(G+'/AI/BP_Zombie_Shambler'): z.call_method('SetDormant',(True,))
    for s in ST:
        if s=='snuffed': tc.call_method('ToggleSnuff')
        if s=='raised': T.hold('IA_TorchRaise')
        for n,x,y,yaw in SPOTS:
            T.tp(x,y,yaw); T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=-8,yaw=yaw)); yield 3.0; T.shot('%s_%s_%s'%(PRE,n,s)); yield .8
        T.held.clear()
    T.log('torch vis %.2f fuel %.2f'%(tc.call_method('GetTorchVisibility'),tc.get_editor_property('Fuel')))
pt.start(scenario)
