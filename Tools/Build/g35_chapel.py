# Chapel rework 20 Dec 2026 (user prompt CLAUDE_CODE_PROMPT_chapel_20261220.md; Blender side castlenews_chapel_20261220_*.py).
# ARGS (run one or more, in this order): lights layout import window moon pickups   (glass = rebuild M_CN_StainedGlass only)
#   lights  - BP_Checkpoint: CandleLight disabled in the Blueprint (invisible, affects world off, 0 cd; the candle mesh, zone and logic stay).
#             Fire_Chapel (BP_Fireplace brazier, 500 lm / 420 cm, the light flooding the chapel) deleted (user's choice 2026-12-20).
#   layout  - layout_delta_20261220.json: remove the 3 south-wall pieces + 2 pews, move/scale the 6 pews.
#   import  - SM_Wall_StainedGlass_4x12m into Greybox/Kit (g33 settings, complex as simple); GB_Lead + M_CN_StainedGlass created;
#             slots GB_Wall -> M_CN_Brick, GB_Lead -> GB_Lead, M_CN_StainedGlass -> M_CN_StainedGlass.
#   window  - places Chapel_StainedGlass_18_S (folder of the wall it replaces).
#   moon    - BP_WindowMoon (Env): a shadowed moon spot outside the window + 3 faint coloured spots, spiked by UDW lightning; placed as
#             WindowMoon_Chapel.
#   pickups - extra BP_Throwable / BP_Pickup_Apple per room, Outliner Pickups/<Room>, snapped to the surface below.
# Saves the level after level stages. Then g2_nav, then q_chapelnav.
import json
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert W.get_name() == 'L_Greybox_Slice', W.get_name()
V = unreal.Vector; R = unreal.Rotator; MEL = unreal.MaterialEditingLibrary
DO = ARGS or []
DELTA = json.load(open('E:/BLEM/CastleNews/EXPORT/Greybox/layout_delta_20261220.json'))
KIT = G + '/Greybox/Kit'; MATS = G + '/Greybox/Materials'; WMESH = 'SM_Wall_StainedGlass_4x12m'
def acts(): return {a.get_actor_label(): a for a in EA.get_all_level_actors()}
def loc(a): l = a.get_actor_location(); return '(%.0f,%.0f,%.0f)' % (l.x, l.y, l.z)
def owner_bp(a): c = a.get_class(); return c.get_name() if c.get_outer() and '/Game/' in c.get_path_name() else '-'
saved = False

if 'lights' in DO:
    b = load(G + '/Core/BP_Checkpoint')
    s = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); L = unreal.SubobjectDataBlueprintFunctionLibrary
    for h in s.k2_gather_subobject_data_for_blueprint(b):
        o = L.get_object_for_blueprint(L.get_data(h), b)
        if isinstance(o, unreal.PointLightComponent) and o.get_name().startswith('CandleLight'):
            setprops(o, visible=False, affects_world=False, intensity=0.0, cast_shadows=False)
            log('BP_Checkpoint %s disabled: vis %s world %s I %s' % (o.get_name(), o.get_editor_property('visible'), o.get_editor_property('affects_world'), o.get_editor_property('intensity')))
    done(b)
    for n, a in acts().items():
        if a.get_class().get_name() == 'BP_Checkpoint_C':
            for c in a.get_components_by_class(unreal.PointLightComponent):
                setprops(c, visible=False, affects_world=False, intensity=0.0)
                log('REMOVED-LIGHT %s [BP_Checkpoint] comp %s at %s (light disabled in BP_Checkpoint)' % (n, c.get_name(), loc(a)))
    fc = acts().get('Fire_Chapel')
    if fc:
        log('DELETED %s [%s] at %s folder %s (500 lm / 420 cm FireLight, flame, crackle, refuel point)' % ('Fire_Chapel', fc.get_class().get_name(), loc(fc), fc.get_folder_path()))
        EA.destroy_actor(fc)
    saved = True

if 'layout' in DO:
    have = acts()
    for n in DELTA['remove']:
        a = have.get(n)
        if not a: log('REMOVE %s not found' % n); continue
        m = a.static_mesh_component.static_mesh.get_name() if isinstance(a, unreal.StaticMeshActor) else '-'
        log('REMOVED %s [%s %s] at %s folder %s' % (n, a.get_class().get_name(), m, loc(a), a.get_folder_path()))
        EA.destroy_actor(a)
    for u in DELTA['update']:
        a = have.get(u['name'])
        if not a: log('UPDATE %s not found' % u['name']); continue
        before = '%s yaw %.0f sc %s' % (loc(a), a.get_actor_rotation().yaw, a.get_actor_scale3d().to_tuple())
        a.set_actor_location_and_rotation(V(*u['location_cm']), R(roll=0, pitch=0, yaw=u['yaw_deg']), False, True); a.set_actor_scale3d(V(*u['scale']))
        o, e = a.get_actor_bounds(False)
        log('PEW %s %s -> %s yaw %.0f sc %s box x%.0f..%.0f y%.0f..%.0f' % (u['name'], before, loc(a), a.get_actor_rotation().yaw, a.get_actor_scale3d().to_tuple(), o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y))
    saved = True

def mat_asset(name, build):
    p = MATS + '/' + name
    if EAL.does_asset_exist(p): m = load(p)
    else: m = AT.create_asset(name, MATS, unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(m); build(m); MEL.recompile_material(m); EAL.save_loaded_asset(m, False); log('material %s built' % p); return m
def X(m, cl, x, y, **k):
    e = MEL.create_material_expression(m, cl, x, y)
    for kk, vv in k.items(): e.set_editor_property(kk, vv)
    return e
def C(a, b, ao='', bi=''): MEL.connect_material_expressions(a, ao, b, bi)
def P(e, prop, out=''): MEL.connect_material_property(e, out, prop)

def build_lead(m):
    c = X(m, unreal.MaterialExpressionConstant3Vector, -300, 0, constant=unreal.LinearColor(0.03, 0.03, 0.03, 1)); P(c, unreal.MaterialProperty.MP_BASE_COLOR)
    P(X(m, unreal.MaterialExpressionConstant, -300, 120, r=0.6), unreal.MaterialProperty.MP_METALLIC)
    P(X(m, unreal.MaterialExpressionConstant, -300, 220, r=0.5), unreal.MaterialProperty.MP_ROUGHNESS)

GLASS_HLSL = r'''
// one colour per lead diamond. The lattice (Blender script) is two families of lines at 60 and 120 degrees, 0.30 m apart,
// offset from the opening's own extremes; UV 0..1 spans the opening x 0.6..3.4 m, z 1.5..10.6 m of the wall piece.
float2 p = float2(0.6 + UV.x * 2.8, 1.5 + UV.y * 9.1);
float a = dot(p, float2(-0.8660, 0.5));
float b = dot(p, float2(-0.8660, -0.5));
float2 id = floor(float2((a + 2.044) / 0.30, (b + 7.257) / 0.30));
float h  = frac(sin(dot(id, float2(12.9898, 78.233))) * 43758.5453);
float h2 = frac(sin(dot(id, float2(39.3460, 11.135))) * 24634.6345);
float3 c = Red;
if (h > 0.30) c = Blue;
if (h > 0.55) c = Green;
if (h > 0.72) c = Amber;
if (h > 0.88) c = float3(0.30, 0.28, 0.22);
return c * (0.05 + 0.55 * h2 * h2 * h2);
'''
def build_glass(m):
    # translucent, two-sided, UV 0..1 = whole opening (280 x 910 cm). One colour per lead diamond (custom HLSL above): deep red,
    # blue, green, amber, a few pale panes; brightness cubed so most panes are dark, a few glow. Translucent: it does not cast shadows,
    # only the lead and stone do.
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('two_sided', True)
    m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_SURFACE)
    tc = X(m, unreal.MaterialExpressionTextureCoordinate, -1100, 0)
    cols = {'Red': (0.45, 0.01, 0.015), 'Blue': (0.015, 0.04, 0.45), 'Green': (0.02, 0.25, 0.05), 'Amber': (0.6, 0.27, 0.015)}
    cu = X(m, unreal.MaterialExpressionCustom, -700, 0, code=GLASS_HLSL, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, description='StainedGlassPanes')
    ins = []
    for n in ['UV'] + list(cols):
        ci = unreal.CustomInput(); ci.set_editor_property('input_name', n); ins.append(ci)
    cu.set_editor_property('inputs', ins)
    C(tc, cu, '', 'UV')
    for i, (n, c) in enumerate(cols.items()):
        C(X(m, unreal.MaterialExpressionVectorParameter, -1100, 150 + i * 110, parameter_name='Glass' + n, default_value=unreal.LinearColor(*c, 1)), cu, '', n)
    P(cu, unreal.MaterialProperty.MP_BASE_COLOR)
    ei = X(m, unreal.MaterialExpressionScalarParameter, -400, 200, parameter_name='GlowStrength', default_value=0.03)
    em = X(m, unreal.MaterialExpressionMultiply, -200, 150); C(cu, em, '', 'A'); C(ei, em, '', 'B'); P(em, unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    P(X(m, unreal.MaterialExpressionScalarParameter, -400, 350, parameter_name='Opacity', default_value=0.6), unreal.MaterialProperty.MP_OPACITY)
    P(X(m, unreal.MaterialExpressionConstant, -400, 450, r=0.15), unreal.MaterialProperty.MP_ROUGHNESS)

if 'glass' in DO: mat_asset('M_CN_StainedGlass', build_glass)

if 'import' in DO:
    unreal.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')
    lead = mat_asset('GB_Lead', build_lead); glass = mat_asset('M_CN_StainedGlass', build_glass)
    ui = unreal.FbxImportUI(); ui.import_mesh = True; ui.import_as_skeletal = False; ui.import_materials = False; ui.import_textures = False; ui.import_animations = False
    ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH; ui.automated_import_should_detect_type = False
    sm = ui.static_mesh_import_data; sm.combine_meshes = True; sm.auto_generate_collision = False; sm.generate_lightmap_u_vs = True; sm.import_uniform_scale = 1.0
    sm.convert_scene = True; sm.convert_scene_unit = True; sm.force_front_x_axis = False; sm.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    t = unreal.AssetImportTask(); t.filename = 'E:/BLEM/CastleNews/EXPORT/Greybox/Kit/%s.fbx' % WMESH; t.destination_path = KIT; t.destination_name = WMESH
    t.replace_existing = True; t.replace_existing_settings = True; t.automated = True; t.save = True; t.options = ui
    AT.import_asset_tasks([t])
    mesh = load('%s/%s' % (KIT, WMESH)); assert mesh, 'import failed'
    pick = {'GB_Wall': load(MATS + '/M_CN_Brick'), 'GB_Lead': lead, 'M_CN_StainedGlass': glass}
    for i, s in enumerate(mesh.get_editor_property('static_materials')):
        slot = str(s.get_editor_property('material_slot_name') or s.get_editor_property('imported_material_slot_name'))
        if slot in pick: mesh.set_material(i, pick[slot])
        else: log('WARN no material for slot %s' % slot)
    unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).remove_collisions(mesh)
    mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    EAL.save_loaded_asset(mesh, False)
    b = mesh.get_bounding_box()
    log('%s tris=%d bounds %s..%s uvch=%d flag %s slots %s' % (WMESH, mesh.get_num_triangles(0), [round(v) for v in b.min.to_tuple()], [round(v) for v in b.max.to_tuple()],
        unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).get_num_uv_channels(mesh, 0), mesh.get_editor_property('body_setup').get_editor_property('collision_trace_flag'),
        [(str(s.material_slot_name), s.material_interface.get_name() if s.material_interface else None) for s in mesh.get_editor_property('static_materials')]))

if 'window' in DO:
    add = DELTA['add'][0]; have = acts(); a = have.get(add['name'])
    if not a: a = EA.spawn_actor_from_object(load('%s/%s' % (KIT, WMESH)), V(*add['location_cm']), R(roll=0, pitch=0, yaw=add['yaw_deg']))
    a.set_actor_label(add['name']); a.set_actor_location_and_rotation(V(*add['location_cm']), R(roll=0, pitch=0, yaw=add['yaw_deg']), False, True); a.set_actor_scale3d(V(*add['scale']))
    a.set_folder_path('Greybox/Chapel'); a.static_mesh_component.set_editor_property('mobility', unreal.ComponentMobility.STATIC)
    o, e = a.get_actor_bounds(False); log('WINDOW %s at %s box x%.0f..%.0f y%.0f..%.0f z%.0f..%.0f' % (add['name'], loc(a), o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z))
    saved = True

# ---------------- moon through the window ----------------
MOONBP = G + '/Env/BP_WindowMoon'; UDW = '/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather'
CL = lambda p: p + '.' + p.rsplit('/', 1)[1] + '_C'
TINTS = [('TintRed', (1.0, 0.12, 0.08), V(-160, 0, 60)), ('TintBlue', (0.15, 0.3, 1.0), V(150, 0, -40)), ('TintAmber', (1.0, 0.55, 0.1), V(20, 0, 170))]
if 'moon' in DO:
    b = bp(MOONBP, '/Script/Engine.Actor')
    comp(b, unreal.SceneComponent, 'Root')
    mo = comp(b, unreal.SpotLightComponent, 'Moon', 'Root')
    setprops(mo, intensity_units=unreal.LightUnits.CANDELAS, intensity=2500.0, attenuation_radius=5000.0, inner_cone_angle=7.0, outer_cone_angle=10.0,
             light_color=unreal.Color(r=150, g=181, b=255, a=255), source_radius=0.0, soft_source_radius=0.0, source_length=0.0, cast_shadows=True,
             volumetric_scattering_intensity=0.5, indirect_lighting_intensity=0.25, mobility=unreal.ComponentMobility.MOVABLE)
    for n, c, off in TINTS:
        t = comp(b, unreal.SpotLightComponent, n, 'Moon')
        setprops(t, relative_location=off, intensity_units=unreal.LightUnits.CANDELAS, intensity=450.0, attenuation_radius=5000.0, inner_cone_angle=6.0, outer_cone_angle=9.0,
                 light_color=unreal.Color(r=int(c[0] * 255), g=int(c[1] * 255), b=int(c[2] * 255), a=255),
                 source_radius=0.0, soft_source_radius=0.0, cast_shadows=True, volumetric_scattering_intensity=0.0, indirect_lighting_intensity=0.0, mobility=unreal.ComponentMobility.MOVABLE)
    vars(b, '''MoonCandela float 2500.0     # moon spot (cd); about 2.5 lux on the altar floor (6000 blew the patch out to white)
TintCandela float 450.0                  # each coloured spot (cd)
FlashBoost float 5.0                     # lightning: lights x this at the flash, fading over FlashSeconds
FlashSeconds float 0.9
FlashUntil float 0.0
Weather /Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather''')
    defaults(b); BT_inv(b)
    NOW = '(Utilities|Time|GetGameTimeinSeconds)'
    errs = funcs(b, '''
=== Apply | M:float |
  (Rendering|Components|Light|SetIntensity :self $Moon :NewIntensity (* $MoonCandela M))
  (Rendering|Components|Light|SetIntensity :self $TintRed :NewIntensity (* $TintCandela M))
  (Rendering|Components|Light|SetIntensity :self $TintBlue :NewIntensity (* $TintCandela M))
  (Rendering|Components|Light|SetIntensity :self $TintAmber :NewIntensity (* $TintCandela M))
=== OnLightningFlash
  (set FlashUntil (+ NOW $FlashSeconds))
=== HookWeather
  (set Weather (Actor|GetActorOfClass :ActorClass "UDWC"))
  (Utilities|IsValid $Weather
    (:"Is Valid"
      (Development|PrintString :InString "WindowMoon hooked" :bPrintToScreen false)))
=== EventGraph
(event EventBeginPlay
  (call Apply :M 1.0)
  (call HookWeather))
(event EventTick (DeltaSeconds)
  (bind k (Math|Float|Clamp(Float) :Value (/ (- $FlashUntil NOW) $FlashSeconds) :Min 0.0 :Max 1.0))
  (call Apply :M (+ 1.0 (* (* k k) (- $FlashBoost 1.0)))))
'''.replace('NOW', NOW).replace('UDWC', CL(UDW)))
    log('moon errors %s' % errs)
    # bind UDW "Lightning Flash Started" -> OnLightningFlash inside HookWeather's Is Valid branch (as g28_torch3 does for the torch)
    g = BT.get_graph(b, 'HookWeather'); nodes = BT.find_nodes(g); inf = {n: BT._get_node_info(n) for n in nodes}
    for n in nodes:
        if inf[n].type_id.endswith(('BindEventtoLightningFlashStarted', 'CreateEvent')): BT.delete_node(n)
    nodes = BT.find_nodes(g); inf = {n: BT._get_node_info(n) for n in nodes}
    pr = [n for n in nodes if 'PrintString' in inf[n].type_id][0]; pi = inf[pr]
    inexec = next(p for p in pi.input_pins if p.type_id == 'Exec'); src = inexec.connected_pins[0]
    bn = BT.create_node(g, 'Lightning|BindEventtoLightningFlashStarted', unreal.IntPoint(pi.position.x, pi.position.y + 250)); bi = BT._get_node_info(bn)
    ce = BT.create_node(g, 'EventDispatchers|CreateEvent', unreal.IntPoint(pi.position.x - 300, pi.position.y + 450)); ci = BT._get_node_info(ce)
    gw = BT.create_node(g, 'Variables|Default|GetWeather', unreal.IntPoint(pi.position.x - 300, pi.position.y + 350)); gi = BT._get_node_info(gw)
    log('bind pins %s' % [(p.name, p.type_id) for p in bi.input_pins])
    BT.connect_pins(src, next(p for p in bi.input_pins if p.type_id == 'Exec').pin_id)
    BT.connect_pins(next(p for p in bi.output_pins if p.type_id == 'Exec').pin_id, inexec.pin_id)
    BT.connect_pins(gi.output_pins[0].pin_id, next(p for p in bi.input_pins if p.name in ('self', 'Target')).pin_id)
    BT.connect_pins(next(p for p in ci.output_pins if p.name == 'OutputDelegate').pin_id, next(p for p in bi.input_pins if p.name in ('Delegate', 'Event')).pin_id)
    BT.set_create_event_function(ce, 'OnLightningFlash'); log('Create Event bound to %s' % BT.get_create_event_function(ce))
    done(b)
    # place it: aimed through the window centre (2000, 600, 600) at the altar front (2030, 60, 40), 2500 cm out
    tgt = V(2030, 60, 40); win = V(2000, 610, 600); d = (win - tgt); d = d * (1.0 / d.length()); pos = win + d * 2500.0
    have = acts(); a = have.get('WindowMoon_Chapel') or EA.spawn_actor_from_class(load(MOONBP).generated_class(), pos, R(0, 0, 0))
    a.set_actor_label('WindowMoon_Chapel'); a.set_folder_path('Lighting/Chapel'); a.set_actor_location(pos, False, True)
    a.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, tgt), True)
    # aim each coloured spot at a different pane band of the window
    for n, c, off in TINTS:
        t = [q for q in a.get_components_by_class(unreal.SpotLightComponent) if q.get_name() == n][0]
        wp = t.get_world_location(); aim = V(2000 + off.x * 0.6, 600, 600 + off.z * 1.5)
        t.set_world_rotation(unreal.MathLibrary.find_look_at_rotation(wp, aim), False, True)
    # clear line from the light to the opening?
    h = unreal.SystemLibrary.line_trace_single(W, pos, win + d * 30.0, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [a], unreal.DrawDebugTrace.NONE, True)
    t = h.to_tuple() if h else None
    log('MOON at (%.0f,%.0f,%.0f) rot %s dir %s; path to window blocked by %s' % (pos.x, pos.y, pos.z, a.get_actor_rotation(), d.to_tuple(), (t[9].get_actor_label() if t and t[0] and t[9] else 'nothing')))
    for a2 in EA.get_all_level_actors():
        for c in a2.get_components_by_class(unreal.ExponentialHeightFogComponent):
            vf = None
            for p in ('volumetric_fog', 'enable_volumetric_fog', 'b_enable_volumetric_fog'):
                try: vf = (p, c.get_editor_property(p)); break
                except Exception: pass
            log('FOG %s %s volumetric %s visible %s' % (a2.get_actor_label(), c.get_name(), vf, c.get_editor_property('visible')))
    saved = True

# ---------------- pickups ----------------
#        label, room, kind, x, y, z_from (trace start), where
PICK = [
 ('Courtyard', 'Apple', -430, 520, 150, 'floor at the east end of the cart'),
 ('Courtyard', 'Rock', 300, 535, 150, 'south foot of the well'),
 ('Courtyard', 'Bone', 870, -620, 150, 'east side of crate 1, by the chapel-side wall'),
 ('Courtyard', 'Bottle', -935, 420, 150, 'west wall between the kitchen door and the SW tower'),
 ('Throne', 'Pot', -540, -1450, 950, 'west wall between the two west braziers'),
 ('Throne', 'Bone', 540, -1450, 950, 'east wall between the two east braziers'),
 ('Throne', 'Bottle', -540, -2120, 950, 'south-west corner behind the dais'),
 ('Gallery', 'Pot', 100, -965, 950, 'against the throne-room wall'),
 ('Gallery', 'Bottle', 420, -965, 950, 'against the throne-room wall, east half'),
 ('Gallery', 'Turnip', -80, -650, 950, 'under the arcade windows'),
 ('Kitchen', 'Apple', -1200, 420, 200, 'on the butcher block'),
 ('Kitchen', 'Bottle', -1660, 70, 200, 'on the kitchen table, west half'),
 ('Kitchen', 'Turnip', -1150, -480, 200, 'beside the sacks'),
 ('Kitchen', 'Pot', -2010, -480, 200, 'floor beside barrel K2'),
 ('Chapel', 'Apple', 2140, -240, 120, 'on the altar step, north end'),
 ('Chapel', 'Bone', 2140, 250, 120, 'on the altar step, south end (in the window light)'),
 ('Chapel', 'Bottle', 2160, 545, 120, 'south-east corner under the stained-glass window'),
 ('Chapel', 'Pot', 1050, -555, 120, 'north-west corner beside the door'),
 ('Cellar', 'Apple', 450, 1200, -120, 'on barrel 4 by the door'),
 ('Cellar', 'Bottle', -450, 2050, -120, 'on barrel 0, north-west'),
 ('Cellar', 'Pot', 370, 2060, -120, 'floor beside barrel 3'),
 ('Cellar', 'Turnip', 420, 1460, -120, 'floor beside the east barrel pair'),
 ('Dungeon', 'Apple', 285, -1400, -650, 'floor at the east pillar'),
 ('Dungeon', 'Bone', -285, -1400, -650, 'floor at the west pillar'),
 ('Dungeon', 'Rock', 520, -1750, -650, 'south-east corner by the cell bars'),
 ('Dungeon', 'Pot', -540, -1090, -650, 'north-west corner'),
]
KIND = {'Pot':    ('SM_PH_Cylinder', 'MI_PH_Pot', (.24, .24, .3), True, 1500.0, 'SFX_PH_Step_Wood1', 'Pick up pot'),
        'Bone':   ('SM_PH_Cylinder', 'MI_PH_Bone', (.09, .09, .42), True, 1500.0, 'SFX_PH_Step_Wood1', 'Pick up bone'),
        'Bottle': ('SM_PH_Cylinder', 'MI_PH_Metal', (.09, .09, .3), True, 1500.0, 'SFX_PH_Step_Wood1', 'Pick up bottle'),
        'Rock':   ('SM_PH_Sphere', 'MI_PH_MenuStone', (.16, .14, .11), False, 1800.0, 'SFX_PH_Step_Stone2', 'Pick up rock'),
        'Turnip': ('SM_PH_Sphere', 'MI_PH_Bone', (.14, .14, .16), False, 900.0, 'SFX_PH_Step_Dirt1', 'Pick up turnip')}
if 'pickups' in DO:
    PH = G + '/Placeholder/'; AU = G + '/Audio/'; have = acts(); cnt = {}
    TH = load(G + '/Interact/BP_Throwable').generated_class(); AP = load(G + '/Interact/BP_Pickup_Apple').generated_class()
    for room, k, x, y, z0, where in PICK:
        cnt[(room, k)] = cnt.get((room, k), 0) + 1; label = 'Pickup_%s_%s_%d' % (room, k, cnt[(room, k)])
        h = unreal.SystemLibrary.line_trace_single(W, V(x, y, z0), V(x, y, z0 - 600), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [v for kk, v in have.items() if kk.startswith('Pickup_')], unreal.DrawDebugTrace.NONE, True)
        t = h.to_tuple() if h else None
        if not (t and t[0]): log('NOFLOOR %s' % label); continue
        top = t[4].z; hitname = t[9].get_actor_label() if t[9] else '?'
        if k == 'Apple':
            a = have.get(label) or EA.spawn_actor_from_class(AP, V(x, y, top), R(0, 0, 0))
            a.set_actor_location(V(x, y, top), False, True); a.set_editor_property('PickupId', label)
        else:
            m, mat, sc, breaks, lure, land, prompt = KIND[k]; z = top + sc[2] * 50 + 1
            a = have.get(label) or EA.spawn_actor_from_class(TH, V(x, y, z)); a.set_actor_location(V(x, y, z), False, True)
            for p, v in (('Breaks', breaks), ('LureRange', lure), ('Lightable', False), ('Prompt', prompt), ('BreakSound', load(AU + 'SFX_PH_Pot_Break')), ('LandSound', load(AU + land))):
                a.set_editor_property(p, v)
            c = [q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Mesh'][0]
            c.set_static_mesh(load(PH + m)); c.set_relative_scale3d(V(*sc)); c.set_relative_location(V(0, 0, 0), False, True); c.set_material(0, load(PH + mat))
            c.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS); c.set_editor_property('can_ever_affect_navigation', False)
            g = [q for q in a.get_components_by_class(unreal.SceneComponent) if q.get_name() == 'Glint'][0]; g.set_relative_location(V(0, 0, sc[2] * 50 + 12), False, True); g.set_relative_scale3d(V(.035, .035, .035))
        a.set_actor_label(label); a.set_folder_path('Pickups/' + room); have[label] = a
        log('PICKUP %s|%s|%s|(%.0f, %.0f, %.0f)|on %s|%s' % (room, k, label, x, y, a.get_actor_location().z, hitname, where))
    saved = True

if saved: log('level saved %s' % LES.save_current_level())
