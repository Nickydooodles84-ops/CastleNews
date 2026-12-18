log('BEL: ' + ' '.join(m for m in dir(BEL) if 'refresh' in m.lower() or 'reconstruct' in m.lower() or 'pin' in m.lower()))
a = load('/Game/Characters/Hero/ABP_Hero'); ev = [n for n in BT.find_nodes(BT.get_graph(a, 'AnimGraph')) if n.get_class().get_name() == 'AnimGraphNode_SequenceEvaluator'][0]
log('node methods: ' + ' '.join(m for m in dir(ev) if not m.startswith('_') and ('pin' in m.lower() or 'recon' in m.lower() or 'refresh' in m.lower() or 'sequence' in m.lower())))
log('AnimSeq in hero folder: ' + ' '.join(x for x in EAL.list_assets('/Game/Characters/Hero', True, False) if '/A_' in x or 'Idle' in x)[:1500])
