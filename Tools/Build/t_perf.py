# Perf: CSV capture per room with all shadows / torch shadow off / all local shadows off. Start PIE in a 1920x1080 floating window first.
import pt, importlib; importlib.reload(pt)
SPOTS=(('courtyard',-700,-700,45),('throne',-300,-1150,-70),('kitchen',-1200,-300,150),('chapel',1200,-250,20),('cellar',-200,1250,70))
def scenario(T):
    yield 2; F=unreal.SystemLibrary.get_frame_count; pc=T.pc(); T.log('viewport %s'%str(pc.get_viewport_size())); h=T.hero(); pt.setp(T.comp(h,G+'/Player/BPC_HeroHealth'),'Invincible',True)
    torch=[c for c in h.get_components_by_class(unreal.PointLightComponent) if c.get_name()=='TorchLight']; loc=[a.point_light_component for a in unreal.GameplayStatics.get_all_actors_of_class(T.world(),unreal.PointLight) if a.point_light_component.get_editor_property('cast_shadows')]
    T.log('shadow-casting local lights: torch + %d placed'%len(loc))
    for c in ('t.MaxFPS 0','r.VSync 0','r.GPUCsvStatsEnabled 1','r.ScreenPercentage 100','csvprofile start'): T.cmd(c)
    yield 1; base=None
    for n,x,y,yaw in SPOTS:
        T.tp(x,y,yaw); T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=-8,yaw=yaw)); yield 2.5
        for mode in ('all','torchoff','none'):
            for c in torch: c.set_cast_shadows(mode=='all')
            for c in loc: c.set_cast_shadows(mode!='none')
            yield .8; f0=F(); yield 2.5; T.log('SEG %s %s %d %d'%(n,mode,f0,F()))
        for c in torch+loc: c.set_cast_shadows(True)
    T.log('END FRAME %d'%F()); T.cmd('csvprofile stop'); yield 2; T.cmd('r.GPUCsvStatsEnabled 0'); T.cmd('t.MaxFPS 0'); T.cmd('r.VSync 1')
pt.start(scenario)
