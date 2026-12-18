# PIE probe: the first zombie's mesh component (asset, visibility, bounds, LOD, materials) and whether it rendered recently.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 1.0
    for z in T.all(G+'/AI/BP_Zombie_Shambler')[:3]:
        m=z.get_component_by_class(unreal.SkeletalMeshComponent); o,e,rad=unreal.SystemLibrary.get_component_bounds(m)
        T.log('%s at %s hidden=%s mesh=%s visible=%s hiddenInGame=%s bounds o=%s e=%s r=%.0f rendered=%s anim=%s'%(z.get_name(),[round(v) for v in z.get_actor_location().to_tuple()],z.get_editor_property('hidden'),m.get_skeletal_mesh_asset().get_name() if m.get_skeletal_mesh_asset() else None,m.is_visible(),m.get_editor_property('hidden_in_game'),[round(v) for v in o.to_tuple()],[round(v) for v in e.to_tuple()],rad,'?',m.get_anim_instance().get_class().get_name() if m.get_anim_instance() else None))
        T.log('   mats %s rel=%s scale=%s'%([x.get_name() if x else None for x in m.get_materials()],[round(v) for v in m.get_editor_property('relative_location').to_tuple()],m.get_editor_property('relative_scale3d').to_tuple()))
pt.start(scenario)
