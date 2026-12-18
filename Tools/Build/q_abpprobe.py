# Probe on a temporary copy of ABP_Hero (deleted at the end): create a Layered Blend per Bone and a Sequence Evaluator in the AnimGraph,
# print their pins and editable properties, and pure IsValid / object compare node ids.
P = '/Game/Characters/Hero/ABP_Hero_Probe'
if EAL.does_asset_exist(P): EAL.delete_asset(P)
EAL.duplicate_asset('/Game/Characters/Hero/ABP_Hero', P); b = load(P); g = BT.get_graph(b, 'AnimGraph')
for tid in ('Animation|Blends|Layeredblendperbone', 'Animation|Sequences|SequenceEvaluator'):
    n = BT.create_node(g, tid, unreal.IntPoint(0, 600)); i = BT._get_node_info(n)
    log('%s class %s in %s out %s' % (tid, n.get_class().get_name(), [(p.name, p.type_id) for p in i.input_pins], [(p.name, p.type_id) for p in i.output_pins]))
    try:
        nd = n.get_editor_property('node'); log('  node struct %s: %s' % (type(nd).__name__, [x for x in dir(nd) if not x.startswith('_')][:60]))
    except Exception as e: log('  node? %s' % e)
    for k in ('show_pin_for_properties',):
        try:
            v = n.get_editor_property(k); log('  %s: %s' % (k, [(x.get_editor_property('property_name'), x.get_editor_property('show_pin')) for x in v]))
        except Exception as e: log('  %s? %s' % (k, e))
eg = BT.get_graph(b, 'EventGraph')
for f in ('IsValid', 'NotEqual(Object)', 'EqualEqual', 'FInterpToConstant', 'GetTorchController', 'GetTorchState', 'GetTorchBlendTime'):
    log('[%s] %s' % (f, ' ; '.join(BT.find_node_types(eg, f)[:8])))
EAL.delete_loaded_asset(b) if hasattr(EAL, 'delete_loaded_asset') else EAL.delete_asset(P); log('probe copy deleted: %s' % (not EAL.does_asset_exist(P)))
