# Query: torch controller variables/functions, sconce and torch light settings, and actors in the throne room (x -540..540, y -2140..-1060).
B='editor_toolset.toolsets.blueprint.BlueprintTools.'
import json
def bpinfo(p):
    r=unreal.ToolsetRegistry.execute_tool(B.rsplit('.',1)[0][:-0] if False else 'editor_toolset.toolsets.blueprint.BlueprintTools','list_variables',json.dumps({'blueprint':{'refPath':p}}))
    v=r.get_value_as_json_string()
    r=unreal.ToolsetRegistry.execute_tool('editor_toolset.toolsets.blueprint.BlueprintTools','list_functions',json.dumps({'blueprint':{'refPath':p}}))
    f=r.get_value_as_json_string()[:1500]
    log('%s vars %s'%(p.rsplit('/',1)[1],v[:1500])); log('%s funcs %s'%(p.rsplit('/',1)[1],f))
bpinfo(G+'/Player/Torch/BPC_TorchController.BPC_TorchController'); bpinfo(G+'/Interact/BP_Throwable.BP_Throwable'); bpinfo(G+'/Interact/BP_InteractBase.BP_InteractBase')
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EA.get_all_level_actors():
    p=a.get_actor_location()
    if -560<p.x<560 and -2160<p.y<-1040:
        o,e=a.get_actor_bounds(False)
        log('%s %s at %s ext %s folder %s'%(a.get_actor_label(),a.get_class().get_name(),[round(v) for v in p.to_tuple()],[round(v) for v in e.to_tuple()],a.get_folder_path()))
for a in EA.get_all_level_actors():
    if a.get_class().get_name().startswith('BP_Sconce'):
        for l in a.get_components_by_class(unreal.PointLightComponent): log('sconce light %s int %.1f units %s r %.0f col %s'%(a.get_actor_label(),l.intensity,l.intensity_units,l.attenuation_radius,l.light_color))
        break
