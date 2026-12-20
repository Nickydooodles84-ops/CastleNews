# Real torch in the hand (user, 2026-12-20: "use Torch in props to replace the placeholder torch").
# /Game/Props/Torch/Torch (user's import of E:/BLEM/CastleNews/FBX EXPORTS/Torch.fbx; TORCH1 material, textures in TEX) replaces the
# placeholder SM_Torch on the hero's Torch component. The new mesh is centred on its origin (z -27..27, head = the wider top, z 15..27);
# SM_Torch had the grip at its origin (z -15..48, head at the top). So the component moves OFF cm along its own up axis (bottom ends
# where the old one did, about 15 cm below the hand), and its children are put back on the new head:
#   TorchFlame z 46 -> FLAME (2 cm under the head top, as before), TorchLight z 70 -> FLAME + 24 (same gap above the flame as before).
# The controller reads the light's base location at BeginPlay, so the raise lift and flicker follow on their own.
# M_Torch_Head's Glow (g37_torchout) no longer shows: TORCH1 has no emissive (the Substance emissive map is black), so Out is dark and
# a lit head is lit by its flame and light. ARGS: [off] [flame] (default 12 25). 'old' puts SM_Torch back.
OLD = 'old' in ARGS; NUM = [float(a) for a in ARGS if a.replace('.', '', 1).replace('-', '', 1).isdigit()]
OFF = NUM[0] if NUM else 12.0; FLAME = NUM[1] if len(NUM) > 1 else 25.0
if OLD: OFF, FLAME = 0.0, 46.0
NEW = '/Game/Props/Torch/Torch'; PH = G + '/Player/Torch/SM_Torch'
# save the imported assets (they were only in memory)
for d in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game/Props', recursive=True, include_only_on_disk_assets=False):
    o = unreal.load_asset(str(d.package_name)); log('save %s %s' % (d.package_name, EAL.save_loaded_asset(o, False)))
hb = load('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter')
t = comp(hb, unreal.StaticMeshComponent, 'Torch'); fl = comp(hb, unreal.NiagaraComponent, 'TorchFlame'); li = comp(hb, unreal.PointLightComponent, 'TorchLight')
prev_off = 0.0 if t.get_editor_property('static_mesh').get_path_name().startswith(PH) else None
log('Torch was %s at %s rot %s' % (t.get_editor_property('static_mesh').get_name(), t.get_editor_property('relative_location'), t.get_editor_property('relative_rotation')))
# the grip position the placeholder used; kept in Saved so re-runs do not drift
import json, os; KEEP = 'D:/UnrealProjects/CastleNews/CastleNews/Saved/torch_grip.json'
if prev_off == 0.0 or not os.path.exists(KEEP):
    l = t.get_editor_property('relative_location'); json.dump([l.x, l.y, l.z], open(KEEP, 'w'))
g0 = unreal.Vector(*json.load(open(KEEP))); up = unreal.MathLibrary.get_up_vector(t.get_editor_property('relative_rotation'))
t.set_editor_property('static_mesh', load(PH if OLD else NEW)); t.set_editor_property('override_materials', [])
t.set_editor_property('relative_location', g0 + up * OFF)
fl.set_editor_property('relative_location', unreal.Vector(0, 0, FLAME)); li.set_editor_property('relative_location', unreal.Vector(0, 0, FLAME + 24.0))
log('Torch now %s at %s; flame z %.0f light z %.0f' % (t.get_editor_property('static_mesh').get_name(), t.get_editor_property('relative_location'), FLAME, FLAME + 24.0))
done(hb)
refs = [str(r) for r in unreal.AssetRegistryHelpers.get_asset_registry().get_referencers(PH, unreal.AssetRegistryDependencyOptions())]
log('still using SM_Torch: %s' % refs)
