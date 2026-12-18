# Dust check: photographs the throne room and kitchen, and counts live particles' component state.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 2; h=T.hero(); pt.setp(T.comp(h,G+'/Player/BPC_HeroHealth'),'Invincible',True)
    d=[c for c in h.get_components_by_class(unreal.NiagaraComponent) if c.get_name()=='DustMotes'][0]
    T.log('asset=%s active=%s visible=%s bounds=%s loc=%s'%(d.get_asset() and d.get_asset().get_name(),d.is_active(),d.is_visible(),unreal.SystemLibrary.get_component_bounds(d)[1].to_tuple(),d.get_world_location().to_tuple()))
    for n,x,y,yaw in (('throne',-300,-1150,-70),('kitchen',-1200,-300,150)):
        T.tp(x,y,yaw); T.pc().set_control_rotation(unreal.Rotator(roll=0,pitch=-5,yaw=yaw)); yield 8; T.shot('dust_'+n); yield 1
    T.log('bounds after %s'%(unreal.SystemLibrary.get_component_bounds(d)[1].to_tuple(),))
pt.start(scenario)
