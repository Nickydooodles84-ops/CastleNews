# Hunch direction + bucket repair, applied to the existing assets (p3_anim.py holds the same values for a rebuild).
a=load(G+'/AI/ABP_Shambler'); g=BT.get_graph(a,'AnimGraph')
for n in BT.find_nodes(g):
    try: b=str(n.get_editor_property('node').get_editor_property('bone_to_modify').get_editor_property('bone_name'))
    except Exception: continue
    v={'spine_02':'0,0,24','neck_01':'0,0,-12'}.get(b)
    if v: BT.set_pin_value(next(q for q in BT._get_node_info(n).input_pins if q.name=='Rotation').pin_id,v); log(b+' '+v)
done(a)
m=ph_mesh('SM_PH_Bucket','/Engine/BasicShapes/Cylinder'); z=load(G+'/AI/BP_Zombie_Shambler'); b=comp(z,unreal.StaticMeshComponent,'PropBucket','Mesh')
setprops(b,static_mesh=m,relative_scale3d=unreal.Vector(.26,.26,.24),relative_location=unreal.Vector(15,0,0),relative_rotation=unreal.Rotator(roll=0,pitch=90,yaw=0)); b.set_material(0,load(G+'/Placeholder/MI_PH_Metal')); done(z)
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for x in EA.get_all_level_actors():
    if x.get_actor_label().startswith('Shambler_'):
        c=[c for c in x.get_components_by_class(unreal.StaticMeshComponent)][0]; log('%s %s sock=%s ctrl=%s'%(x.get_actor_label(),c.static_mesh.get_name() if c.static_mesh else None,c.get_attach_socket_name(),x.get_editor_property('ai_controller_class').get_name()))
