# Read-only: UDW function-library nodes (names end in a "UDW" tag) and their pins.
t = load(G + '/Player/Torch/BPC_TorchController'); g = BT.get_graph(t, 'TorchUpdate')
ids = [x for x in BT.find_node_types(g, 'UltraDynamicWeather|') if '\u00b7' in x]
for x in ids:
    if any(w in x.lower() for w in ('rain', 'lightning', 'wet', 'exposure', 'weather')):
        try: pins = BT.get_node_type_pins(g, x)
        except Exception as e: pins = str(e)[:100]
        log('%s  %s' % (x, str(pins)[:400]))
