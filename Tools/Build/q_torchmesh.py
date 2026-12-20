# Read-only: placeholder SM_Torch vs /Game/Props/Torch/Torch (bounds, slots), the hero's Torch / TorchFlame / TorchLight templates
# (parent, socket, relative transform), the controller's BaseLightLocation, and TORCH1's material inputs.
MEL = unreal.MaterialEditingLibrary
def bb(m): b = m.get_bounding_box(); return '%s..%s' % ([round(x, 1) for x in b.min.to_tuple()], [round(x, 1) for x in b.max.to_tuple()])
for p in (G + '/Player/Torch/SM_Torch', '/Game/Props/Torch/Torch'):
    m = load(p); log('MESH %s bounds %s slots %s tris %s' % (p, bb(m), [(str(s.material_slot_name), s.material_interface.get_name() if s.material_interface else None) for s in m.static_materials], m.get_num_triangles(0)))
hb = load('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'); SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); L = unreal.SubobjectDataBlueprintFunctionLibrary
for hd in SDS.k2_gather_subobject_data_for_blueprint(hb):
    d = L.get_data(hd); o = L.get_object(d)
    if o is None or not o.get_name().startswith('Torch'): continue
    par = L.get_data(L.get_parent_handle(d)) if hasattr(L, 'get_parent_handle') else None
    log('HERO %s %s socket=%s loc=%s rot=%s scale=%s attach_parent=%s' % (o.get_name(), o.get_class().get_name(), o.get_attach_socket_name(), o.get_editor_property('relative_location'), o.get_editor_property('relative_rotation'), o.get_editor_property('relative_scale3d'), o.get_attach_parent().get_name() if o.get_attach_parent() else None))
m = load('/Game/Props/Torch/TEX/TORCH1')
for p in (unreal.MaterialProperty.MP_BASE_COLOR, unreal.MaterialProperty.MP_EMISSIVE_COLOR, unreal.MaterialProperty.MP_NORMAL, unreal.MaterialProperty.MP_ROUGHNESS):
    n = MEL.get_material_property_input_node(m, p); log('TORCH1 %s <- %s' % (p, n.get_class().get_name() if n else None))
log('TORCH1 class %s blend %s two_sided %s' % (m.get_class().get_name(), m.get_editor_property('blend_mode'), m.get_editor_property('two_sided')))
