# Query (read-only, 20 Dec 2026): survey for the chapel rework - every light with world position and floor height under it,
# the checkpoint Blueprint's components, everything in the chapel box, the delta's named actors, pickup-like classes, fog, nav, capsule.
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
V = unreal.Vector
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts = EA.get_all_level_actors()

def floor_under(p, ignore):
    h = unreal.SystemLibrary.line_trace_single(W, p + V(0, 0, 5), p - V(0, 0, 2000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [ignore], unreal.DrawDebugTrace.NONE, True)
    if h is None: return None
    t = h.to_tuple(); return t[4].z if t[0] else None   # blocking_hit, ..., location

def lt(c):
    s = '%s I=%.2f' % (type(c).__name__, c.get_editor_property('intensity'))
    if hasattr(c, 'attenuation_radius'): s += ' r=%d' % c.get_editor_property('attenuation_radius')
    if isinstance(c, unreal.SpotLightComponent): s += ' cone=%.0f' % c.get_editor_property('outer_cone_angle')
    return s + ' vis=%s sh=%s' % (c.get_editor_property('visible'), c.get_editor_property('cast_shadows'))

for a in acts:
    for c in a.get_components_by_class(unreal.LightComponentBase):
        if isinstance(c, unreal.DirectionalLightComponent) or isinstance(c, unreal.SkyLightComponent):
            log('DIR %s [%s] %s' % (a.get_actor_label(), a.get_class().get_name(), lt(c))); continue
        p = c.get_world_location(); f = floor_under(p, a)
        log('LIGHT %s [%s] fold=%s comp=%s at (%.0f,%.0f,%.0f) floor=%s h=%s %s' % (a.get_actor_label(), a.get_class().get_name(), a.get_folder_path(), c.get_name(),
            p.x, p.y, p.z, 'none' if f is None else '%.0f' % f, '-' if f is None else '%.0f' % (p.z - f), lt(c)))

# chapel box
for a in acts:
    l = a.get_actor_location()
    if 1000 <= l.x <= 2200 and -600 <= l.y <= 600 and -50 <= l.z <= 1200:
        m = ''
        if isinstance(a, unreal.StaticMeshActor):
            sm = a.static_mesh_component.static_mesh; m = sm.get_name() if sm else ''
        log('CHAPEL %s [%s] fold=%s mesh=%s at (%.0f,%.0f,%.0f) yaw=%.0f sc=%s' % (a.get_actor_label(), a.get_class().get_name(), a.get_folder_path(), m, l.x, l.y, l.z,
            a.get_actor_rotation().yaw, a.get_actor_scale3d()))

names = ['SM_Wall_4m_043', 'Chapel_Lancet_18_S', 'Chapel_Wall8_S_2'] + ['Prop_Pew_%d' % i for i in range(10)]
for n in names:
    hit = [a for a in acts if a.get_actor_label() == n]
    for a in hit:
        b = a.get_actor_bounds(False)
        log('NAMED %s [%s] mesh=%s loc=%s yaw=%.1f sc=%s ext=%s' % (n, a.get_class().get_name(), a.static_mesh_component.static_mesh.get_name() if isinstance(a, unreal.StaticMeshActor) else '-',
            a.get_actor_location(), a.get_actor_rotation().yaw, a.get_actor_scale3d(), b[1]))
    if not hit: log('NAMED %s MISSING' % n)

# checkpoint BP components
SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); L = unreal.SubobjectDataBlueprintFunctionLibrary
for p in (G + '/Core/BP_Checkpoint', G + '/Interact/BP_Pickup_Apple', G + '/Interact/BP_Throwable'):
    b = load(p)
    for h in SDS.k2_gather_subobject_data_for_blueprint(b):
        o = L.get_object_for_blueprint(L.get_data(h), b)
        if o: log('BPC %s %s [%s]' % (b.get_name(), o.get_name(), type(o).__name__))

AR = unreal.AssetRegistryHelpers.get_asset_registry()
for d in AR.get_assets_by_path(G, True):
    n = str(d.asset_name)
    if any(k in n.lower() for k in ('pickup', 'throw', 'collect', 'item', 'loot', 'key', 'oil', 'rag')) and str(d.asset_class_path.asset_name) in ('Blueprint',):
        log('CLASS %s %s' % (d.package_name, d.asset_class_path.asset_name))

# pickups placed, grouped by class
from collections import Counter
cnt = Counter(a.get_class().get_name() for a in acts)
for k, v in sorted(cnt.items()):
    if any(s in k.lower() for s in ('pickup', 'throw', 'item', 'checkpoint', 'fog', 'nav', 'weather', 'sky')): log('COUNT %s %d' % (k, v))
for a in acts:
    for c in a.get_components_by_class(unreal.ExponentialHeightFogComponent):
        log('FOG %s %s vol=%s' % (a.get_actor_label(), c.get_name(), c.get_editor_property('volumetric_fog')))
    if 'Throw' in a.get_class().get_name() or 'Pickup' in a.get_class().get_name():
        l = a.get_actor_location(); log('PLACED %s [%s] fold=%s (%.0f,%.0f,%.0f)' % (a.get_actor_label(), a.get_class().get_name(), a.get_folder_path(), l.x, l.y, l.z))
hero = load('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter').generated_class().get_default_object()
cap = hero.get_editor_property('capsule_component')
log('CAPSULE r=%.1f hh=%.1f' % (cap.get_editor_property('capsule_radius'), cap.get_editor_property('capsule_half_height')))
for a in acts:
    if isinstance(a, unreal.RecastNavMesh):
        log('NAV %s agentR=%s step=%s' % (a.get_actor_label(), a.get_editor_property('agent_radius'), a.get_editor_property('agent_max_step_height')))
