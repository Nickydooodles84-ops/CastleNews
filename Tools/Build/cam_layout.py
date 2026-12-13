# Rebuilds hide lists, shroud rects and camera framing for every BP_FixedCamera. Re-run after moving kit pieces.
import unreal, traceback
D = '/Game/CastleNews/Camera'; EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
ROOMS = {'Cam_ThroneRoom': (0,-1600,600), 'Cam_Kitchen': (-1600,0,600), 'Cam_Chapel': (1600,0,600), 'Cam_Cellar': (0,1600,600), 'Cam_Courtyard': (0,0,1000)}
ORTHO = 1000.0; PITCH = -40.0; YAW = -45.0   # looking +X/-Y, so near walls are -X and +Y
def log(s): unreal.log('CL7 ' + s)
def on_side(x, y, r, sx, sy):
    rx, ry, h = r; tol = 45
    return (abs(x-(rx+sx*h)) < tol and abs(y-ry) <= h+tol) if sx else (abs(y-(ry+sy*h)) < tol and abs(x-rx) <= h+tol)
def near(x, y, r): return on_side(x,y,r,-1,0) or on_side(x,y,r,0,1)
def far(x, y, r): return on_side(x,y,r,1,0) or on_side(x,y,r,0,-1)
def blocks(x, y, r): return any(abs(x+0.707*t-r[0]) < r[2]-20 and abs(y-0.707*t-r[1]) < r[2]-20 for t in range(0, 520, 20))
try:
    par = unreal.load_asset(D + '/M_RoomShroud'); cls = unreal.load_asset(D + '/BP_FixedCamera').generated_class()
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    kit = []
    for a in acts:
        if not isinstance(a, unreal.StaticMeshActor) or not a.static_mesh_component.static_mesh: continue
        o, e = a.get_actor_bounds(False); kit.append((a, a.static_mesh_component.static_mesh.get_name(), o, o.z-e.z))
    key = unreal.Key(); key.import_text('V')
    for a in acts:
        if a.get_class() != cls: continue
        n = a.get_actor_label(); r = ROOMS[n]; hide = []
        for s, m, o, zb in kit:
            if m.startswith(('SM_Ceiling','SM_Roof','SM_Tower','SM_BellTower','SM_Chimney','SM_Beam','SM_Banner','SM_Cellar_Arch','SM_Prop_PotRack','SM_Rood')): hide.append(s)   # greybox v2 overhead pieces
            elif m.startswith(('SM_Wall','SM_Pillar')):
                if zb > (0 if n == 'Cam_Cellar' else 300): hide.append(s)   # the cellar floor is at -300
                elif not far(o.x,o.y,r) and blocks(o.x,o.y,r): hide.append(s)
                elif m.startswith('SM_Pillar'):
                    if o.x < 0 and o.y > 0: hide.append(s)
                elif near(o.x,o.y,r) or (not far(o.x,o.y,r) and any(near(o.x,o.y,q) for q in ROOMS.values())): hide.append(s)
        mn = 'MI_Shroud_' + n[4:]; mp = D + '/' + mn
        mi = unreal.load_asset(mp) if EAL.does_asset_exist(mp) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(mn, D, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, par)
        MEL.set_material_instance_vector_parameter_value(mi, 'RoomRect', unreal.LinearColor(r[0]-r[2], r[1]-r[2], r[0]+r[2], r[1]+r[2]))
        for k, v in (('RoomFill', 0.0), ('ShroudFill', 0.0), ('ShroudDim', 0.2), ('SceneGain', 2.7)): MEL.set_material_instance_scalar_parameter_value(mi, k, v)
        EAL.save_loaded_asset(mi, False)
        a.modify()
        for k, v in (('HideWhileActive', hide), ('OrthoWidth', ORTHO), ('BlendTime', 0.5), ('PullBack', 1500.0), ('FollowSpeed', 6.0), ('FixedView', False), ('ToggleKey', key)): a.set_editor_property(k, v)
        c = a.get_components_by_class(unreal.CameraComponent)[0]; c.modify()
        c.set_world_rotation(unreal.Rotator(roll=0, pitch=PITCH, yaw=YAW), False, True)
        pp = c.get_editor_property('post_process_settings'); wb = unreal.WeightedBlendables()
        wb.set_editor_property('array', [unreal.WeightedBlendable(1.0, mi)]); pp.set_editor_property('weighted_blendables', wb)
        c.set_editor_property('post_process_settings', pp); c.set_editor_property('post_process_blend_weight', 1.0)
        c = a.get_components_by_class(unreal.CameraComponent)[0]; q = c.get_world_rotation()
        log('%s hide=%d/%d rot=(%.0f,%.0f) ortho=%.0f blendables=%d key=%s' % (n, len(hide), len(kit), q.pitch, q.yaw, c.get_editor_property('ortho_width'), len(c.get_editor_property('post_process_settings').get_editor_property('weighted_blendables').get_editor_property('array')), a.get_editor_property('ToggleKey').export_text()))
    log('save %s %s' % (unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(), EAL.save_asset(D + '/BP_FixedCamera', only_if_is_dirty=False)))
except Exception: log('ERR ' + traceback.format_exc().replace('\n', ' | '))
log('DONE')
