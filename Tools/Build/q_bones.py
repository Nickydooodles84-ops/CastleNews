# Read-only: bones of SK_Hero matching words, the torch's attach socket/bone, and anim sequences in /Game/Characters/Hero. ARGS: [words]
W = [w.lower() for w in (ARGS or ['clav', 'spine', 'hand', 'arm', 'neck', 'pelvis'])]
m = load('/Game/Characters/Hero/Meshes/SK_Hero'); s = m.get_editor_property('skeleton')
names = [str(n) for n in unreal.SkeletalMeshEditorSubsystem.get_bone_names(m)] if hasattr(unreal.SkeletalMeshEditorSubsystem, 'get_bone_names') else []
if not names:
    ref = m.get_editor_property('ref_skeleton') if False else None
    names = [str(s.get_bone_name(i)) for i in range(400) if str(s.get_bone_name(i)) != 'None'] if hasattr(s, 'get_bone_name') else []
log('%d bones; skeleton %s' % (len(names), s.get_path_name()))
log('MATCH ' + ' '.join(n for n in names if any(w in n.lower() for w in W)))
hb = load('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'); SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
for hd in SDS.k2_gather_subobject_data_for_blueprint(hb):
    o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(hd))
    if o and o.get_name().startswith('Torch_GEN'): log('TORCH attach socket %s parent %s' % (o.get_editor_property('attach_socket_name'), o.get_attach_parent().get_name() if o.get_attach_parent() else None))
for a in unreal.EditorAssetLibrary.list_assets('/Game/Characters/Hero', True, False):
    if 'Anim' in str(unreal.EditorAssetLibrary.find_asset_data(a).asset_class_path.asset_name) or '/A_' in a or 'BS_' in a: log('ASSET ' + a)
