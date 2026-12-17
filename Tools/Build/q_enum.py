# Query: the entries of a user-defined enum. ARGS: enum object path(s)
for p in ARGS:
    e = unreal.load_object(None, p)
    log('%s: %s' % (p.rsplit('.', 1)[-1], [(i, str(unreal.EnumLibrary if False else e.get_display_name_text_by_index(i)) if hasattr(e, 'get_display_name_text_by_index') else '') for i in range(20)] if False else ''))
    try:
        n = unreal.UserDefinedEnumLibrary if False else None
        names = []
        for i in range(16):
            try: names.append('%d:%s' % (i, unreal.EnumLibrary.get_display_name_by_index(e, i) if hasattr(unreal, 'EnumLibrary') else e.get_editor_property('display_name_map')))
            except Exception: break
        log(str(names))
    except Exception as ex: log('err %s' % ex)
    log(str([x for x in dir(e) if 'name' in x.lower() or 'enum' in x.lower()]))
