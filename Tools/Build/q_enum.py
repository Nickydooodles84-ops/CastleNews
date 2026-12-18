# Read-only: E_TorchState location/entries and any editor library that can rename user-defined enum entries.
import unreal as u
for a in unreal.EditorAssetLibrary.list_assets('/Game/CastleNews', True, False):
    if a.split('.')[-1] == 'E_TorchState' or a.endswith('/E_TorchState'): log('ENUM ' + a)
libs = [n for n in dir(u) if 'Enum' in n and ('Library' in n or 'Editor' in n)]
log('LIBS ' + ' '.join(libs))
e = [a for a in unreal.EditorAssetLibrary.list_assets('/Game/CastleNews', True, False) if a.split('/')[-1].split('.')[0] == 'E_TorchState']
if e:
    en = load(e[0]); log('TYPE %s' % en.get_class().get_name())
    for lib in libs:
        L = getattr(u, lib); log('%s: %s' % (lib, [m for m in dir(L) if not m.startswith('_')][:40]))
    try: log('ENTRIES ' + str([u.EnumLibrary.get_display_name_by_index(en, i) for i in range(u.EnumLibrary.get_enum_count(en) if hasattr(u, 'EnumLibrary') else 4)]))
    except Exception as x: log('entries? %s' % x)
