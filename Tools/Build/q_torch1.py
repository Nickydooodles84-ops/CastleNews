# Read-only: TORCH1 (the Props torch material): which inputs are wired, and the textures it samples.
MEL = unreal.MaterialEditingLibrary; m = load('/Game/Props/Torch/TEX/TORCH1')
for p in ('BASE_COLOR', 'EMISSIVE_COLOR', 'NORMAL', 'ROUGHNESS', 'METALLIC', 'AMBIENT_OCCLUSION'):
    n = MEL.get_material_property_input_node(m, getattr(unreal.MaterialProperty, 'MP_' + p)); log('TORCH1 %s <- %s' % (p, n.get_class().get_name() if n else None))
log('TORCH1 class %s blend %s two_sided %s textures %s' % (m.get_class().get_name(), m.get_editor_property('blend_mode'), m.get_editor_property('two_sided'), [t.get_name() for t in MEL.get_used_textures(m)]))
