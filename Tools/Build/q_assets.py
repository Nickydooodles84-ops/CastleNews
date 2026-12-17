# Query: asset paths under a folder whose name contains any of the words. ARGS: folder, words... (no words = all)
for p in EAL.list_assets(ARGS[0], True, False):
    n = p.split('/')[-1].split('.')[0]
    if len(ARGS) < 2 or any(w.lower() in n.lower() for w in ARGS[1:]): log(p.split('.')[0])
