# Logs the live player camera settings. Start PIE first.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 1; h=T.hero(); a=h.get_component_by_class(unreal.SpringArmComponent); c=h.get_component_by_class(unreal.CameraComponent)
    T.log('arm %.0f side %.0f fov %.0f view=%s'%(a.target_arm_length,a.socket_offset.y,c.field_of_view,T.pc().get_view_target().get_name()))
pt.start(scenario)
